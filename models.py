from datetime import datetime

from flask_login import UserMixin
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(180), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="customer")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Bank(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), unique=True, nullable=False)
    short_name = db.Column(db.String(30), nullable=False)
    category = db.Column(db.String(30), nullable=False)
    official_url = db.Column(db.String(500))
    logo_url = db.Column(db.String(500))
    headquarters = db.Column(db.String(120))
    products = db.relationship("LoanProduct", back_populates="bank", cascade="all, delete-orphan")


class LoanProduct(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    bank_id = db.Column(db.Integer, db.ForeignKey("bank.id"), nullable=False)
    loan_type = db.Column(db.String(60), nullable=False)
    product_name = db.Column(db.String(160), nullable=False)
    min_rate = db.Column(db.Float)
    max_rate = db.Column(db.Float)
    interest_type = db.Column(db.String(30))
    min_amount = db.Column(db.Float)
    max_amount = db.Column(db.Float)
    min_tenure = db.Column(db.Integer)
    max_tenure = db.Column(db.Integer)
    min_monthly_income = db.Column(db.Float)
    min_credit_score = db.Column(db.Integer)
    employment_requirements = db.Column(db.Text)
    min_age = db.Column(db.Integer)
    max_age = db.Column(db.Integer)
    processing_fee = db.Column(db.String(180))
    processing_fee_amount = db.Column(db.Float)
    documentation_charges = db.Column(db.Text)
    foreclosure_charges = db.Column(db.Text)
    prepayment_conditions = db.Column(db.Text)
    collateral = db.Column(db.Text)
    documents_required = db.Column(db.Text)
    special_offers = db.Column(db.Text)
    product_url = db.Column(db.String(500))
    application_url = db.Column(db.String(500))
    source_url = db.Column(db.String(500))
    verification_status = db.Column(db.String(30), nullable=False, default="Rate verification required")
    last_verified = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    bank = db.relationship("Bank", back_populates="products")
    histories = db.relationship("RateHistory", back_populates="product", cascade="all, delete-orphan")


class RateHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey("loan_product.id"), nullable=False)
    min_rate = db.Column(db.Float)
    max_rate = db.Column(db.Float)
    source_url = db.Column(db.String(500))
    verified_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    note = db.Column(db.String(300))

    product = db.relationship("LoanProduct", back_populates="histories")


class CustomerProfile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), unique=True, nullable=False)
    full_name = db.Column(db.String(120))
    age = db.Column(db.Integer)
    city = db.Column(db.String(100))
    state = db.Column(db.String(100))
    employment_type = db.Column(db.String(60))
    monthly_salary = db.Column(db.Float)
    annual_income = db.Column(db.Float)
    additional_income = db.Column(db.Float)
    existing_emi = db.Column(db.Float)
    obligations = db.Column(db.Float)
    credit_score = db.Column(db.Integer)
    experience = db.Column(db.Float)


class SavedComparison(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    loan_type = db.Column(db.String(60), nullable=False)
    product_ids = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
