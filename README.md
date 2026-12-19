# SMART LOAN AI – India

> An educational Indian multi-bank loan discovery and comparison platform for exploring loan products, calculating EMI, comparing repayment costs, managing financial profiles, and maintaining verified bank information.

## Description

SMART LOAN AI is a premium, full-stack educational fintech platform for Indian financial institutions. It allows users to explore public sector, private sector, and small-finance banks; view loan products and published terms; calculate EMI using the reducing-balance method; compare eligibility and affordability; save financial profiles and comparisons; and view responsible, source-based loan information.

The platform is designed as a B.Tech CSE (AI/ML) final-year project and does **not** approve real loans or predict actual bank decisions. A real bank must independently assess all applications.

## Project Highlights

- Directory of 29 public, private, and small-finance Indian banks
- Loan categories across personal, home, education, vehicle, business, MSME, gold, property, agriculture, and securities
- Verified-rate and source-link management through the administrator interface
- Clear `Rate verification required`, `Verified`, and `Outdated` statuses
- Reducing-balance EMI calculator
- Principal, interest, and total repayment estimates
- Bank and loan-product detail pages
- Customer financial profile management
- Rule-based eligibility and affordability matching
- Saved loan comparisons
- Password hashing and role-based authentication
- CSRF protection and server-side form handling
- SQLite database suitable for development and a PostgreSQL migration path

## Technology Stack

- Python 3.10 or later
- Flask
- Flask-Login
- Flask-SQLAlchemy
- Flask-WTF
- SQLite
- Pandas and NumPy
- Scikit-learn
- Chart.js
- HTML5, CSS3, and JavaScript

## Requirements

### Software requirements

- Windows 10 or Windows 11
- Python 3.10 or later
- pip package manager
- VS Code with the Python extension
- Git and a GitHub account
- Modern browser such as Chrome, Edge, or Firefox

### Python packages

Installed from `requirements.txt`:

- Flask
- Flask-SQLAlchemy
- Flask-Login
- Flask-WTF
- Werkzeug
- Pandas
- NumPy
- Scikit-learn
- FPDF2

### Hardware requirements

- Minimum 4 GB RAM recommended
- Approximately 500 MB of free disk space for Python, packages, and the project environment
- Internet access for package installation and optional chart/font resources

## Folder Structure

```text
smart-loan-india/
├── app.py                  # Flask routes and application setup
├── config.py               # Application configuration
├── engine.py               # EMI and bank matching calculations
├── models.py               # Database models
├── seed_data.py            # Indian bank directory seed data
├── requirements.txt        # Python dependencies
├── instance/               # SQLite database directory
├── static/
│   ├── css/style.css
│   └── js/app.js
├── templates/              # HTML templates
└── tests/
    └── test_engine.py      # EMI engine tests
```

## Windows Installation

Open PowerShell or VS Code Terminal in the project folder.

```powershell
cd smart-loan-india
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python app.py
```

Open:

<http://127.0.0.1:5001>

If port 5001 is not available, update the final `app.run(...)` line in `app.py` to another free port.

## Default Administrator

```text
Email: admin@smartloan.ai
Password: Admin@12345
```

Change this password and the `SECRET_KEY` before deploying the application.

The administrator can:

- Add banks
- Add bank loan products
- Enter published interest-rate ranges
- Update processing fees and eligibility information
- Add official product and application links
- Add source URLs
- Mark information as verified or outdated
- Review platform activity

## Main Features

### Bank Directory

Users can search and filter public sector banks, private sector banks, and small-finance banks.

### Loan Comparison

Users enter:

- Loan type
- Required loan amount
- Preferred tenure
- Monthly income
- Existing EMI
- Credit score

The comparison engine evaluates published limits, income and credit criteria, affordability, estimated EMI, and total repayment.

A current bank interest rate is never invented. If the rate is not verified, the platform displays `Rate verification required`.

### EMI Calculator

The EMI calculator uses the standard reducing-balance formula:

```text
EMI = P × r × (1 + r)^n / ((1 + r)^n - 1)
```

Where:

- `P` is the principal loan amount
- `r` is the monthly interest rate
- `n` is the repayment tenure in months

### Financial Profile

Registered customers can save:

- Personal and location information
- Employment details
- Monthly salary
- Annual income
- Additional income
- Existing EMI
- Other obligations
- Credit score
- Employment experience

### Product Management

Administrators can maintain:

- Interest-rate ranges
- Interest type
- Loan limits
- Tenure limits
- Minimum income
- Minimum credit score
- Processing and documentation charges
- Foreclosure and prepayment conditions
- Collateral
- Required documents
- Special offers
- Verification date
- Official source and application links

### Seeded Home Loan catalog

The startup database includes 29 source-linked Home Loan records:

- Axis Bank includes published loan limits, maximum tenure, age eligibility and an illustrative CIBIL 751+ floating-rate reference.
- ICICI Bank includes a ₹10 crore published upper loan limit, 30-year maximum tenure and processing-fee information.
- Other banks receive a Home Loan record with official-bank source links and clearly marked verification-required fields.

The platform must not treat published ranges or illustrative rates as guaranteed offers. Actual rates depend on the applicant profile and bank policy.

### Complete educational loan catalog

The database includes an educational example record for all 14 supported loan categories across all 29 banks. These example records contain:

- Illustrative interest ranges
- Illustrative loan limits
- Illustrative repayment tenure
- Example monthly-income and credit-score rules
- Example processing, collateral and document information
- A visible `Educational example — verification required` status

Axis and ICICI Home Loan records include limited source-linked public information. All remaining ranges and offers are demonstrations and must not be presented as guaranteed bank terms.

## Database

SQLite is used for local development and is stored in:

```text
instance/smart_loan_india.db
```

Main database models:

- `User`
- `Bank`
- `LoanProduct`
- `RateHistory`
- `CustomerProfile`
- `SavedComparison`

## Indian Bank Database

The seeded database currently includes 29 Indian banks:

- 12 public sector banks
- 14 private sector banks
- 3 small-finance banks

Each bank record stores:

- Bank name and abbreviation
- Bank category
- Registered headquarters location
- Official bank website
- Any administrator-added loan products

The application does not invent interest rates or assume that every bank offers every loan product. Loan products and published rates appear only after an administrator adds and verifies them with a source URL.

## Running Tests

```powershell
python -m pytest tests -q
```

The included tests validate standard EMI calculations and invalid EMI inputs.

## Production Notes

Before public deployment:

1. Replace the development secret key with a secure environment variable.
2. Change the default administrator password.
3. Enable secure HTTPS session cookies.
4. Use PostgreSQL instead of SQLite.
5. Run the application through Waitress or Gunicorn behind a production web server.
6. Verify bank rates directly from official RBI-listed banks and official bank websites.
7. Add backups, audit logs, CSRF monitoring, rate limiting, and privacy controls.

## Data Verification Policy

The platform does not generate fake current interest rates or claim to know the customer's actual approval outcome.

Administrators should enter only published information from official bank sources and record:

- The source URL
- The verification date
- The verified or outdated status
- Historical rate changes

Actual interest rates and approval decisions always depend on the individual bank's profile assessment.

## License

This project is intended for educational and final-year academic use. Confirm applicable terms before using bank names, logos, data, or official application links in a public deployment.

## Requirements

- A modern web browser
- Internet access for initial setup and bank data verification
- Basic knowledge of Python and Flask for development customization
- Familiarity with HTML, CSS, and JavaScript for front-end modifications
- Understanding of SQL for database management and queries
- Access to a PostgreSQL server for production deployment
