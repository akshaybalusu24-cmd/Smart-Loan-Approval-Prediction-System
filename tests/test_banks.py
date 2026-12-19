import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import app
from models import Bank, LoanProduct
from seed_data import BANKS


def test_seed_has_all_configured_banks():
    assert len(BANKS) == 29


def test_seeded_database_contains_official_urls():
    app.config.update(TESTING=True)
    with app.app_context():
        assert Bank.query.count() == 29
        for bank in Bank.query.all():
            assert bank.category
            assert bank.official_url
            assert bank.headquarters


def test_bank_directory_route():
    app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
    response = app.test_client().get("/banks")
    assert response.status_code == 200
    assert b"State Bank of India" in response.data
    assert b"Ujjivan Small Finance Bank" in response.data


def test_home_loan_products_are_seeded():
    app.config.update(TESTING=True)
    with app.app_context():
        assert LoanProduct.query.filter_by(loan_type="Home Loan").count() == 29


def test_all_example_loan_categories_are_seeded():
    app.config.update(TESTING=True)
    with app.app_context():
        assert LoanProduct.query.filter_by(loan_type="Home Loan").count() == 29
        assert LoanProduct.query.count() >= 406

        personal = LoanProduct.query.filter_by(loan_type="Personal Loan").first()
        assert personal is not None
        assert "Educational example" in personal.verification_status
