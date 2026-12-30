import pytest
from rules import validate_order_input


def test_valid_order_trims_item_and_rounds_amount():
    assert validate_order_input("  Mouse  ", 19.996) == ("Mouse", 20.0)


def test_blank_item_raises_value_error():
    with pytest.raises(ValueError, match="blank"):
        validate_order_input("   ", 10.0)


def test_non_positive_amount_raises_value_error():
    with pytest.raises(ValueError, match="greater than 0"):
        validate_order_input("Monitor", 0)
    with pytest.raises(ValueError, match="greater than 0"):
        validate_order_input("Monitor", -25.0)
