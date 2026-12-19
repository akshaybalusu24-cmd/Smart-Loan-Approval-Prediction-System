import json
import secrets
from datetime import datetime, timezone

from flask import Flask, flash, jsonify, redirect, render_template, request, send_file, url_for
from flask_login import LoginManager, current_user, login_required, login_user, logout_user
from flask_wtf import CSRFProtect
from fpdf import FPDF
from sqlalchemy import or_

from config import Config
from engine import calculate_emi, build_comparison
from models import db, User, Bank, LoanProduct, RateHistory, CustomerProfile, SavedComparison
from seed_data import seed_banks, seed_home_loans, seed_example_loan_catalog, LOAN_TYPES

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)
CSRFProtect(app)

login_manager = LoginManager(app)
login_manager.login_view = "login"


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


def parse_float(value, field_name, default=None, minimum=None):
    if value in (None, ""):
        return default
    try:
        parsed = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{field_name} must be a valid number.")
    if minimum is not None and parsed < minimum:
        raise ValueError(f"{field_name} cannot be less than {minimum:g}.")
    return parsed


def parse_int(value, field_name, default=None, minimum=None, maximum=None):
    if value in (None, ""):
        return default
    try:
        parsed = int(value)
    except (TypeError, ValueError):
        raise ValueError(f"{field_name} must be a whole number.")
    if minimum is not None and parsed < minimum:
        raise ValueError(f"{field_name} cannot be less than {minimum:g}.")
    if maximum is not None and parsed > maximum:
        raise ValueError(f"{field_name} cannot be greater than {maximum:g}.")
    return parsed


@app.context_processor
def inject_template_values():
    return {"loan_types": LOAN_TYPES, "current_year": datetime.now(timezone.utc).year}


with app.app_context():
    db.create_all()
    seed_banks(db)
    admin = User.query.filter_by(email="admin@smartloan.ai").first()
    if not admin:
        admin = User(full_name="Platform Administrator", email="admin@smartloan.ai", role="admin")
        admin.set_password("Admin@12345")
        db.session.add(admin)
        db.session.commit()
    seed_home_loans(db)
    seed_example_loan_catalog(db)


@app.route("/")
def index():
    return render_template("landing.html", banks_count=Bank.query.count())


@app.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")
        if len(name) < 3:
            flash("Enter your full name.", "danger")
        elif "@" not in email or "." not in email:
            flash("Enter a valid email address.", "danger")
        elif len(password) < 8:
            flash("Password must contain at least 8 characters.", "danger")
        elif password != confirm:
            flash("Passwords do not match.", "danger")
        elif User.query.filter_by(email=email).first():
            flash("An account already exists for this email.", "danger")
        else:
            user = User(full_name=name, email=email)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            login_user(user)
            return redirect(url_for("dashboard"))
    return render_template("auth.html", mode="register")


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("admin_dashboard") if current_user.role == "admin" else url_for("dashboard"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user)
            return redirect(url_for("admin_dashboard") if user.role == "admin" else url_for("dashboard"))
        flash("Invalid email or password.", "danger")
    return render_template("auth.html", mode="login")


@app.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
        flash("Password recovery instructions would be sent if this account exists.", "success")
    return render_template("auth.html", mode="forgot")


@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("index"))


@app.route("/banks")
def banks():
    category = request.args.get("category", "")
    search = request.args.get("search", "").strip()
    query = Bank.query
    if category:
        if category == "Private / Small Finance Bank":
            query = query.filter(or_(Bank.category == "Private Sector Bank", Bank.category == "Small Finance Bank"))
        else:
            query = query.filter_by(category=category)
    if search:
        query = query.filter(Bank.name.ilike("%" + search + "%"))
    return render_template("banks.html", banks=query.order_by(Bank.name).all())


@app.route("/bank/<int:bank_id>")
def bank_detail(bank_id):
    bank = db.session.get(Bank, bank_id)
    if not bank:
        flash("Bank not found.", "danger")
        return redirect(url_for("banks"))
    return render_template("bank_detail.html", bank=bank)


@app.route("/product/<int:product_id>")
def product_detail(product_id):
    product = db.session.get(LoanProduct, product_id)
    if not product:
        flash("Loan product not found.", "danger")
        return redirect(url_for("banks"))
    return render_template("product_detail.html", product=product)


@app.route("/emi-calculator", methods=["GET", "POST"])
def emi_calculator():
    result = None
    amount = 500000
    rate = 10.5
    tenure = 60
    if request.method == "POST":
        try:
            amount = parse_float(request.form.get("amount"), "Loan amount", minimum=1)
            rate = parse_float(request.form.get("rate"), "Annual interest rate", minimum=0)
            tenure = parse_int(request.form.get("tenure"), "Loan tenure", minimum=1)
            emi = calculate_emi(amount, rate, tenure)
            repayment = emi * tenure
            result = {
                "emi": round(emi, 2),
                "interest": round(repayment - amount, 2),
                "repayment": round(repayment, 2),
                "principal": amount,
            }
        except (ValueError, KeyError) as exc:
            flash(str(exc), "danger")
    return render_template("emi.html", result=result, amount=amount, rate=rate, tenure=tenure)


@app.route("/compare", methods=["GET", "POST"])
def compare():
    loan_type = request.args.get("loan_type") or request.form.get("loan_type", "Personal Loan")
    try:
        amount = parse_float(request.form.get("amount") or request.args.get("amount", 500000), "Required loan amount", minimum=1000)
        tenure = parse_int(request.form.get("tenure") or request.args.get("tenure", 60), "Loan tenure", minimum=1)
        monthly_income = parse_float(request.form.get("monthly_income") or request.args.get("monthly_income", 60000), "Monthly income", minimum=0)
        existing_emi = parse_float(request.form.get("existing_emi") or request.args.get("existing_emi", 0), "Existing EMI", minimum=0)
        credit_score = parse_int(request.form.get("credit_score") or request.args.get("credit_score", 700), "Credit score", minimum=300, maximum=900)
    except ValueError as exc:
        flash(str(exc), "danger")
        amount = 500000
        tenure = 60
        monthly_income = 60000
        existing_emi = 0
        credit_score = 700

    products = LoanProduct.query.filter_by(loan_type=loan_type).all()
    matches = [build_comparison(p, monthly_income, existing_emi, credit_score, amount, tenure) for p in products]

    sort = request.args.get("sort", "match")
    if sort == "emi":
        matches.sort(key=lambda x: x["emi"] if x["emi"] is not None else float("inf"))
    elif sort == "match":
        matches.sort(key=lambda x: x["match_score"], reverse=True)

    if request.method == "POST" and current_user.is_authenticated:
        selected_ids = ",".join(str(m["product"].id) for m in matches[:5])
        saved = SavedComparison(user_id=current_user.id, loan_type=loan_type, product_ids=selected_ids)
        db.session.add(saved)
        db.session.commit()
        flash("Comparison saved.", "success")

    return render_template(
        "compare.html",
        matches=matches,
        loan_type=loan_type,
        amount=amount,
        tenure=tenure,
        monthly_income=monthly_income,
        existing_emi=existing_emi,
        credit_score=credit_score,
        sort=sort,
    )


@app.route("/dashboard")
@login_required
def dashboard():
    if current_user.role == "admin":
        return redirect(url_for("admin_dashboard"))
    profile = CustomerProfile.query.filter_by(user_id=current_user.id).first()
    saved = SavedComparison.query.filter_by(user_id=current_user.id).order_by(SavedComparison.created_at.desc()).all()
    return render_template("customer_dashboard.html", profile=profile, saved=saved)


@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    record = CustomerProfile.query.filter_by(user_id=current_user.id).first()
    if request.method == "POST":
        try:
            age = parse_int(request.form.get("age"), "Age", minimum=18, maximum=100)
            monthly_salary = parse_float(request.form.get("monthly_salary"), "Monthly salary", minimum=0)
            annual_income = parse_float(request.form.get("annual_income"), "Annual income", minimum=0)
            additional_income = parse_float(request.form.get("additional_income"), "Additional income", minimum=0)
            existing_emi = parse_float(request.form.get("existing_emi"), "Existing EMI", minimum=0)
            obligations = parse_float(request.form.get("obligations"), "Other obligations", minimum=0)
            credit_score = parse_int(request.form.get("credit_score"), "Credit score", minimum=300, maximum=900)
            experience = parse_float(request.form.get("experience"), "Employment experience", minimum=0)
        except ValueError as exc:
            flash(str(exc), "danger")
            return render_template("profile.html", profile=record)

        if not record:
            record = CustomerProfile(user_id=current_user.id)
            db.session.add(record)
        record.full_name = request.form.get("full_name", "")
        record.age = age
        record.city = request.form.get("city", "")
        record.state = request.form.get("state", "")
        record.employment_type = request.form.get("employment_type", "")
        record.monthly_salary = monthly_salary
        record.annual_income = annual_income
        record.additional_income = additional_income
        record.existing_emi = existing_emi
        record.obligations = obligations
        record.credit_score = credit_score
        record.experience = experience
        db.session.commit()
        flash("Financial profile updated.", "success")
    return render_template("profile.html", profile=record)


@app.route("/admin")
@login_required
def admin_dashboard():
    if current_user.role != "admin":
        return redirect(url_for("dashboard"))
    products = LoanProduct.query.all()
    verified = sum(p.verification_status == "Verified" for p in products)
    return render_template(
        "admin.html",
        banks_count=Bank.query.count(),
        products_count=len(products),
        users_count=User.query.filter_by(role="customer").count(),
        verified_count=verified,
        recent=LoanProduct.query.order_by(LoanProduct.created_at.desc()).limit(10).all(),
    )


@app.route("/admin/banks", methods=["GET", "POST"])
@login_required
def admin_banks():
    if current_user.role != "admin":
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        if name and not Bank.query.filter_by(name=name).first():
            db.session.add(Bank(name=name, short_name=request.form.get("short_name", name[:12]), category=request.form.get("category", ""), official_url=request.form.get("official_url", ""), headquarters=request.form.get("headquarters", "")))
            db.session.commit()
            flash("Bank added.", "success")
    return render_template("admin_banks.html", banks=Bank.query.order_by(Bank.name).all())


@app.route("/admin/products", methods=["GET", "POST"])
@login_required
def admin_products():
    if current_user.role != "admin":
        return redirect(url_for("dashboard"))
    if request.method == "POST":
        try:
            bank_id = parse_int(request.form.get("bank_id"), "Bank", minimum=1)
            product_name = request.form.get("product_name", "").strip()
            if not product_name:
                raise ValueError("Product name is required.")
            if not db.session.get(Bank, bank_id):
                raise ValueError("Select a valid bank.")

            min_rate = parse_float(request.form.get("min_rate"), "Minimum interest rate", minimum=0)
            max_rate = parse_float(request.form.get("max_rate"), "Maximum interest rate", minimum=0)
            min_amount = parse_float(request.form.get("min_amount"), "Minimum loan amount", minimum=0)
            max_amount = parse_float(request.form.get("max_amount"), "Maximum loan amount", minimum=0)
            min_tenure = parse_int(request.form.get("min_tenure"), "Minimum tenure", minimum=0)
            max_tenure = parse_int(request.form.get("max_tenure"), "Maximum tenure", minimum=0)
            min_monthly_income = parse_float(request.form.get("min_monthly_income"), "Minimum monthly income", minimum=0)
            min_credit_score = parse_int(request.form.get("min_credit_score"), "Minimum credit score", minimum=300, maximum=900)
            min_age = parse_int(request.form.get("min_age"), "Minimum age", minimum=18, maximum=100)
            max_age = parse_int(request.form.get("max_age"), "Maximum age", minimum=18, maximum=100)

            if min_rate is not None and max_rate is not None and max_rate < min_rate:
                raise ValueError("Maximum interest rate cannot be below minimum interest rate.")
            if min_amount is not None and max_amount is not None and max_amount < min_amount:
                raise ValueError("Maximum loan amount cannot be below minimum loan amount.")
            if min_tenure is not None and max_tenure is not None and max_tenure < min_tenure:
                raise ValueError("Maximum tenure cannot be below minimum tenure.")
        except ValueError as exc:
            flash(str(exc), "danger")
            return render_template("admin_products.html", banks=Bank.query.order_by(Bank.name).all(), products=LoanProduct.query.order_by(LoanProduct.created_at.desc()).all())

        product = LoanProduct(
            bank_id=bank_id,
            loan_type=request.form.get("loan_type", ""),
            product_name=product_name,
            min_rate=min_rate,
            max_rate=max_rate,
            interest_type=request.form.get("interest_type", ""),
            min_amount=min_amount,
            max_amount=max_amount,
            min_tenure=min_tenure,
            max_tenure=max_tenure,
            min_monthly_income=min_monthly_income,
            min_credit_score=min_credit_score,
            employment_requirements=request.form.get("employment_requirements", ""),
            min_age=int(request.form.get("min_age") or 0) or None,
            max_age=int(request.form.get("max_age") or 0) or None,
            processing_fee=request.form.get("processing_fee", ""),
            documentation_charges=request.form.get("documentation_charges", ""),
            foreclosure_charges=request.form.get("foreclosure_charges", ""),
            prepayment_conditions=request.form.get("prepayment_conditions", ""),
            collateral=request.form.get("collateral", ""),
            documents_required=request.form.get("documents_required", ""),
            special_offers=request.form.get("special_offers", ""),
            product_url=request.form.get("product_url", ""),
            application_url=request.form.get("application_url", ""),
            source_url=request.form.get("source_url", ""),
            verification_status=request.form.get("verification_status", "Rate verification required"),
            last_verified=datetime.now(timezone.utc) if request.form.get("verification_status") == "Verified" else None,
        )
        db.session.add(product)
        db.session.flush()
        if product.min_rate is not None:
            db.session.add(RateHistory(product_id=product.id, min_rate=product.min_rate, max_rate=product.max_rate, source_url=product.source_url, note="Admin-entered verified product data"))
        db.session.commit()
        flash("Loan product saved.", "success")
    return render_template("admin_products.html", banks=Bank.query.order_by(Bank.name).all(), products=LoanProduct.query.order_by(LoanProduct.created_at.desc()).all())


@app.route("/api/emi")
def api_emi():
    try:
        amount = parse_float(request.args.get("amount"), "Loan amount", minimum=1)
        rate = parse_float(request.args.get("rate"), "Annual interest rate", minimum=0)
        tenure = parse_int(request.args.get("tenure"), "Loan tenure", minimum=1)
        emi = calculate_emi(amount, rate, tenure)
        repayment = emi * tenure
        return jsonify({"emi": round(emi, 2), "total_interest": round(repayment - amount, 2), "total_repayment": round(repayment, 2)})
    except (ValueError, KeyError) as exc:
        return jsonify({"error": str(exc)}), 400


@app.route("/health")
def health():
    return jsonify({"status": "ok", "banks": Bank.query.count()})


@app.route("/compare/report")
def comparison_report():
    loan_type = request.args.get("loan_type", "Personal Loan")
    try:
        amount = parse_float(request.args.get("amount", 500000), "Required loan amount", minimum=1000)
        tenure = parse_int(request.args.get("tenure", 60), "Loan tenure", minimum=1)
        monthly_income = parse_float(request.args.get("monthly_income", 60000), "Monthly income", minimum=0)
        existing_emi = parse_float(request.args.get("existing_emi", 0), "Existing EMI", minimum=0)
        credit_score = parse_int(request.args.get("credit_score", 700), "Credit score", minimum=300, maximum=900)
    except ValueError as exc:
        flash(str(exc), "danger")
        return redirect(url_for("compare"))

    products = LoanProduct.query.filter_by(loan_type=loan_type).all()
    matches = [build_comparison(p, monthly_income, existing_emi, credit_score, amount, tenure) for p in products]

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 12, "SMART LOAN AI - Loan Comparison Report", ln=True, align="C")
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 7, f"Loan type: {loan_type}", ln=True)
    pdf.cell(0, 7, f"Requested amount: INR {amount:,.0f}", ln=True)
    pdf.cell(0, 7, f"Tenure: {tenure} months", ln=True)
    pdf.cell(0, 7, f"Monthly income: INR {monthly_income:,.0f}", ln=True)
    pdf.ln(4)

    if not matches:
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(0, 8, "No verified or entered loan products are currently available.", ln=True)
    else:
        for match in matches[:10]:
            product = match["product"]
            pdf.set_font("Helvetica", "B", 11)
            pdf.cell(0, 8, f"{product.bank.name} - {product.product_name}", ln=True)
            pdf.set_font("Helvetica", "", 9)
            emi_text = f"INR {match['emi']:,.0f}" if match["emi"] is not None else "Verification required"
            pdf.cell(0, 6, f"Estimated EMI: {emi_text}", ln=True)
            pdf.cell(0, 6, f"Eligibility rule match: {'Yes' if match['eligibility_match'] else 'No'}", ln=True)
            pdf.cell(0, 6, f"Affordability: {'Budget fit' if match['affordable'] else 'Review budget'}", ln=True)

    pdf.ln(5)
    pdf.set_font("Helvetica", "", 8)
    pdf.multi_cell(0, 5, "Educational estimate only. No bank approval probability or guarantee is provided. The customer must verify current terms and apply directly through official bank sources.")

    output = "instance/comparison_report.pdf"
    pdf.output(output)
    return send_file(output, as_attachment=True, download_name="smart-loan-ai-comparison.pdf")


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001, debug=False, use_reloader=False)
