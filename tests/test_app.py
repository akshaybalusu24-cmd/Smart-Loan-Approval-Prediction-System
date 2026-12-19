import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import app


def test_main_routes():
    app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
    client = app.test_client()

    assert client.get("/").status_code == 200
    assert client.get("/banks").status_code == 200
    assert client.get("/emi-calculator").status_code == 200
    assert client.get("/compare").status_code == 200


def test_emi_post():
    app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
    response = app.test_client().post("/emi-calculator", data={
        "amount": "500000",
        "rate": "10.5",
        "tenure": "60",
    })
    assert response.status_code == 200
    assert b"Monthly EMI" in response.data


def test_invalid_emi_post_is_handled():
    app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
    response = app.test_client().post("/emi-calculator", data={
        "amount": "0",
        "rate": "10",
        "tenure": "60",
    })
    assert response.status_code == 200
    assert b"cannot be less than" in response.data or b"greater than zero" in response.data


def test_comparison_with_invalid_numbers_is_handled():
    app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
    response = app.test_client().get("/compare?amount=bad&tenure=bad")
    assert response.status_code == 200


def test_home_loan_comparison_has_seeded_products():
    app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
    response = app.test_client().get("/compare?loan_type=Home%20Loan")
    assert response.status_code == 200
    assert b"Comparison results" in response.data
    assert b"Axis Bank" in response.data
    assert b"ICICI Bank" in response.data
