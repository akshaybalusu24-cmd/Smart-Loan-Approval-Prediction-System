from models import Bank

PUBLIC_BANKS = [
    "State Bank of India", "Bank of Baroda", "Punjab National Bank", "Canara Bank",
    "Union Bank of India", "Bank of India", "Indian Bank", "Central Bank of India",
    "UCO Bank", "Bank of Maharashtra", "Indian Overseas Bank", "Punjab & Sind Bank",
]

PRIVATE_BANKS = [
    "HDFC Bank", "ICICI Bank", "Axis Bank", "Kotak Mahindra Bank", "IDFC FIRST Bank",
    "Federal Bank", "IndusInd Bank", "Yes Bank", "South Indian Bank", "Karnataka Bank",
    "RBL Bank", "Bandhan Bank", "City Union Bank", "DCB Bank", "AU Small Finance Bank",
    "Equitas Small Finance Bank", "Ujjivan Small Finance Bank",
]

LOAN_TYPES = [
    "Personal Loan", "Home Loan", "Education Loan", "Vehicle Loan", "Car Loan",
    "Two-Wheeler Loan", "Business Loan", "MSME Loan", "Gold Loan", "Loan Against Property",
    "Loan Against Fixed Deposit", "Agricultural Loan", "Working Capital Loan", "Loan Against Securities",
]


def seed_banks(db):
    if Bank.query.count():
        return

    for name in PUBLIC_BANKS:
        db.session.add(Bank(name=name, short_name=name, category="Public Sector Bank"))
    for name in PRIVATE_BANKS:
        db.session.add(Bank(name=name, short_name=name, category="Private / Small Finance Bank"))
    db.session.commit()
