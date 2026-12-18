import json
import secrets
from datetime import datetime

from flask import Flask, flash, jsonify, redirect, render_template, request, send_file, url_for
from flask_login import LoginManager, current_user, login_required, login_user, logout_user
from flask_wtf import CSRFProtect
from fpdf import FPDF

from config import Config
from engine import calculate_emi, build_comparison
from models import db, User, Bank, LoanProduct, RateHistory, CustomerProfile, SavedComparison
from seed_data import seed_banks, LOAN_TYPES

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)
CSRFProtect(app)

login_manager = LoginManager(app)
login_manager.login_view = "login"


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


@app.context_processor
def inject_template_values():
    return {"loan_types": LOAN_TYPES, "current_year": datetime.utcnow().year}


with app.app_context():
    db.create_all()
    seed_banks(db)
    admin = User.query.filter_by(email="admin@smartloan.ai").first()
    if not admin:
        admin = User(full_name="Platform Administrator", email="admin@smartloan.ai", role="admin")
        admin.set_password("Admin@12345")
        db.session.add(admin)
        db.session.commit()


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
            amount = float(request.form["amount"])
            rate = float(request.form["rate"])
            tenure = int(request.form["tenure"])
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
    amount = float(request.form.get("amount", request.args.get("amount", 500000) or 500000))
    tenure = int(request.form.get("tenure", request.args.get("tenure", 60) or 60))
    monthly_income = float(request.form.get("monthly_income", request.args.get("monthly_income", 60000) or 60000))
    existing_emi = float(request.form.get("existing_emi", request.args.get("existing_emi", 0) or 0))
    credit_score = int(request.form.get("credit_score", request.args.get("credit_score", 700) or 700))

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
        if not record:
            record = CustomerProfile(user_id=current_user.id)
            db.session.add(record)
        record.full_name = request.form.get("full_name", "")
        record.age = int(request.form.get("age", 0) or 0)
        record.city = request.form.get("city", "")
        record.state = request.form.get("state", "")
        record.employment_type = request.form.get("employment_type", "")
        record.monthly_salary = float(request.form.get("monthly_salary", 0) or 0)
        record.annual_income = float(request.form.get("annual_income", 0) or 0)
        record.additional_income = float(request.form.get("additional_income", 0) or 0)
        record.existing_emi = float(request.form.get("existing_emi", 0) or 0)
        record.obligations = float(request.form.get("obligations", 0) or 0)
        record.credit_score = int(request.form.get("credit_score", 0) or 0)
        record.experience = float(request.form.get("experience", 0) or 0)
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
        bank_id = int(request.form.get("bank_id", 0))
        product = LoanProduct(
            bank_id=bank_id,
            loan_type=request.form.get("loan_type", ""),
            product_name=request.form.get("product_name", ""),
            min_rate=float(request.form.get("min_rate") or 0) or None,
            max_rate=float(request.form.get("max_rate") or 0) or None,
            interest_type=request.form.get("interest_type", ""),
            min_amount=float(request.form.get("min_amount") or 0) or None,
            max_amount=float(request.form.get("max_amount") or 0) or None,
            min_tenure=int(request.form.get("min_tenure") or 0) or None,
            max_tenure=int(request.form.get("max_tenure") or 0) or None,
            min_monthly_income=float(request.form.get("min_monthly_income") or 0) or None,
            min_credit_score=int(request.form.get("min_credit_score") or 0) or None,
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
            last_verified=datetime.utcnow() if request.form.get("verification_status") == "Verified" else None,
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
        amount = float(request.args["amount"])
        rate = float(request.args["rate"])
        tenure = int(request.args["tenure"])
        emi = calculate_emi(amount, rate, tenure)
        repayment = emi * tenure
        return jsonify({"emi": round(emi, 2), "total_interest": round(repayment - amount, 2), "total_repayment": round(repayment, 2)})
    except (ValueError, KeyError) as exc:
        return jsonify({"error": str(exc)}), 400


@app.route("/health")
def health():
    return jsonify({"status": "ok", "banks": Bank.query.count()})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001, debug=False, use_reloader=False)
