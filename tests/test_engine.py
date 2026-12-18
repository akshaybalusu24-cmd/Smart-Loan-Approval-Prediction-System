import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from engine import calculate_emi


def test_emi_reducing_balance():
    emi = calculate_emi(100000, 12, 12)
    assert round(emi, 2) == 8884.88


def test_zero_interest_emi():
    assert calculate_emi(120000, 0, 12) == 10000


def test_invalid_emi_inputs():
    try:
        calculate_emi(0, 10, 12)
        assert False
    except ValueError:
        assert True
