from datetime import datetime, timezone

from models import Bank, LoanProduct, RateHistory

BANKS = {
    "State Bank of India": ("Public Sector Bank", "SBI", "Mumbai, Maharashtra", "https://sbi.co.in"),
    "Bank of Baroda": ("Public Sector Bank", "BOB", "Vadodara, Gujarat", "https://www.bankofbaroda.in"),
    "Punjab National Bank": ("Public Sector Bank", "PNB", "New Delhi, Delhi", "https://www.pnbindia.in"),
    "Canara Bank": ("Public Sector Bank", "Canara", "Bengaluru, Karnataka", "https://canarabank.com"),
    "Union Bank of India": ("Public Sector Bank", "Union", "Mumbai, Maharashtra", "https://www.unionbankofindia.co.in"),
    "Bank of India": ("Public Sector Bank", "BOI", "Mumbai, Maharashtra", "https://www.bankofindia.co.in"),
    "Indian Bank": ("Public Sector Bank", "Indian", "Chennai, Tamil Nadu", "https://www.indianbank.in"),
    "Central Bank of India": ("Public Sector Bank", "CBI", "Mumbai, Maharashtra", "https://www.centralbankofindia.co.in"),
    "UCO Bank": ("Public Sector Bank", "UCO", "Kolkata, West Bengal", "https://www.ucobank.com"),
    "Bank of Maharashtra": ("Public Sector Bank", "BOM", "Pune, Maharashtra", "https://bankofmaharashtra.in"),
    "Indian Overseas Bank": ("Public Sector Bank", "IOB", "Chennai, Tamil Nadu", "https://www.iob.in"),
    "Punjab & Sind Bank": ("Public Sector Bank", "PSB", "New Delhi, Delhi", "https://punjabandsindbank.co.in"),
    "HDFC Bank": ("Private Sector Bank", "HDFC", "Mumbai, Maharashtra", "https://www.hdfcbank.com"),
    "ICICI Bank": ("Private Sector Bank", "ICICI", "Mumbai, Maharashtra", "https://www.icicibank.com"),
    "Axis Bank": ("Private Sector Bank", "Axis", "Mumbai, Maharashtra", "https://www.axisbank.com"),
    "Kotak Mahindra Bank": ("Private Sector Bank", "Kotak", "Mumbai, Maharashtra", "https://www.kotak.com"),
    "IDFC FIRST Bank": ("Private Sector Bank", "IDFC", "Mumbai, Maharashtra", "https://www.idfcfirstbank.com"),
    "Federal Bank": ("Private Sector Bank", "Federal", "Aluva, Kerala", "https://www.federalbank.co.in"),
    "IndusInd Bank": ("Private Sector Bank", "IndusInd", "Mumbai, Maharashtra", "https://www.indusind.com"),
    "Yes Bank": ("Private Sector Bank", "YES", "Mumbai, Maharashtra", "https://www.yesbank.in"),
    "South Indian Bank": ("Private Sector Bank", "SIB", "Thrissur, Kerala", "https://www.southindianbank.com"),
    "Karnataka Bank": ("Private Sector Bank", "KBL", "Mangaluru, Karnataka", "https://karnatakabank.com"),
    "RBL Bank": ("Private Sector Bank", "RBL", "Mumbai, Maharashtra", "https://www.rblbank.com"),
    "Bandhan Bank": ("Private Sector Bank", "Bandhan", "Kolkata, West Bengal", "https://bandhanbank.com"),
    "City Union Bank": ("Private Sector Bank", "CUB", "Kumbakonam, Tamil Nadu", "https://www.cityunionbank.com"),
    "DCB Bank": ("Private Sector Bank", "DCB", "Mumbai, Maharashtra", "https://www.dcbbank.com"),
    "AU Small Finance Bank": ("Small Finance Bank", "AU", "Jaipur, Rajasthan", "https://www.aubank.in"),
    "Equitas Small Finance Bank": ("Small Finance Bank", "Equitas", "Chennai, Tamil Nadu", "https://www.equitasbank.com"),
    "Ujjivan Small Finance Bank": ("Small Finance Bank", "Ujjivan", "Bengaluru, Karnataka", "https://www.ujjivansfb.in"),
}

PUBLIC_BANKS = [name for name, data in BANKS.items() if data[0] == "Public Sector Bank"]
PRIVATE_BANKS = [name for name, data in BANKS.items() if data[0] != "Public Sector Bank"]

LOAN_TYPES = [
    "Personal Loan", "Home Loan", "Education Loan", "Vehicle Loan", "Car Loan",
    "Two-Wheeler Loan", "Business Loan", "MSME Loan", "Gold Loan", "Loan Against Property",
    "Loan Against Fixed Deposit", "Agricultural Loan", "Working Capital Loan", "Loan Against Securities",
]


def seed_banks(db):
    for name, (category, short_name, headquarters, official_url) in BANKS.items():
        bank = Bank.query.filter_by(name=name).first()
        if bank:
            bank.category = category
            bank.short_name = short_name
            bank.headquarters = headquarters
            bank.official_url = official_url
        else:
            db.session.add(Bank(
                name=name,
                short_name=short_name,
                category=category,
                headquarters=headquarters,
                official_url=official_url,
            ))
    db.session.commit()


def seed_home_loans(db):
    """Seed one source-linked Home Loan record per bank.

    Interest ranges and limits are populated only when published by the official
    bank page. Unknown values remain null and are shown as verification required.
    """
    now = datetime.now(timezone.utc)

    axis = Bank.query.filter_by(name="Axis Bank").first()
    icici = Bank.query.filter_by(name="ICICI Bank").first()

    detailed = {
        "Axis Bank": {
            "product_name": "Axis Bank Home Loan",
            "min_rate": 8.35,
            "max_rate": None,
            "interest_type": "Floating / Adjustable-Rate",
            "min_amount": 300000,
            "max_amount": 100000000,
            "min_tenure": 12,
            "max_tenure": 360,
            "min_credit_score": 751,
            "min_age": 21,
            "max_age": 65,
            "processing_fee": "Processing fee disclosed during application",
            "collateral": "Residential property is mortgaged as security",
            "documents_required": "Identity proof, address proof, income proof, property documents",
            "special_offers": "Official page showed 8.35% p.a. for an illustrative 20-year loan for CIBIL 751+; final rate varies by profile.",
            "product_url": "https://www.axis.bank.in/loans/home-loan",
            "application_url": "https://application.axis.bank.in/webforms/onlineform/home-loan/web/homeLoan.aspx?cta=listingpage-axisbankhomeloan",
            "source_url": "https://www.axis.bank.in/loans/home-loan/interest-rates-charges",
            "status": "Verified",
        },
        "ICICI Bank": {
            "product_name": "ICICI Bank Home Loan",
            "min_rate": None,
            "max_rate": None,
            "interest_type": "Floating / Profile-dependent",
            "min_amount": None,
            "max_amount": 100000000,
            "min_tenure": 12,
            "max_tenure": 360,
            "min_credit_score": None,
            "min_age": None,
            "max_age": None,
            "processing_fee": "Up to 2% of the loan amount, plus applicable taxes",
            "collateral": "Residential property acts as collateral until repayment",
            "documents_required": "Identity proof, address proof and income proof",
            "special_offers": "Nil prepayment charges are shown for floating-rate Home Loans; final terms vary.",
            "product_url": "https://www.icici.bank.in/personal-banking/loans/home-loan",
            "application_url": "https://buy.icici.bank.in/ucj/HomeLoan/personal",
            "source_url": "https://www.icici.bank.in/personal-banking/loans/home-loan/interest-rates",
            "status": "Verified",
        },
    }

    for bank in Bank.query.order_by(Bank.name).all():
        existing = LoanProduct.query.filter_by(bank_id=bank.id, loan_type="Home Loan").first()
        details = detailed.get(bank.name)

        if details:
            values = details
            values.update({
                "bank_id": bank.id,
                "loan_type": "Home Loan",
                "employment_requirements": "Salaried or self-employed applicants; profile-specific eligibility",
                "documentation_charges": "Applicable taxes and property/legal charges may apply",
                "foreclosure_charges": "See the official bank terms",
                "prepayment_conditions": "See the official bank terms for fixed/floating-rate prepayment rules",
                "verification_status": values["status"],
                "last_verified": now,
            })
        else:
            values = {
                "bank_id": bank.id,
                "loan_type": "Home Loan",
                "product_name": f"{bank.name} Home Loan",
                "interest_type": "Profile-dependent",
                "processing_fee": "Verification required",
                "collateral": "Typically secured by residential property; verify product terms",
                "documents_required": "Bank may require identity, address, income and property documents",
                "special_offers": "None verified",
                "product_url": bank.official_url,
                "application_url": bank.official_url,
                "source_url": bank.official_url,
                "verification_status": "Rate verification required",
                "last_verified": None,
            }

        if existing:
            for field, value in values.items():
                if field not in ("status",) and hasattr(existing, field):
                    setattr(existing, field, value)
            if "status" in values:
                existing.verification_status = values["status"]
            existing.last_verified = values.get("last_verified")
        else:
            cleaned = {key: value for key, value in values.items() if key not in ("status",)}
            db.session.add(LoanProduct(**cleaned))

    db.session.commit()
