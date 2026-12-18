from models import Bank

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
