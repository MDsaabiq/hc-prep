import math

MAX_ITEM_LENGTH = 120
MAX_ORDER_AMOUNT = 1_000_000.0


def validate_order_input(item: str, amount: float) -> tuple[str, float]:
    """Pure business rules for creating an order. No HTTP, no database."""
    cleaned_item = item.strip()
    if not cleaned_item:
        raise ValueError("Item name must not be blank.")
    if len(cleaned_item) > MAX_ITEM_LENGTH:
        raise ValueError(f"Item name must be at most {MAX_ITEM_LENGTH} characters.")
    if not math.isfinite(amount) or amount <= 0:
        raise ValueError("Amount must be greater than 0.")
    if amount > MAX_ORDER_AMOUNT:
        raise ValueError(f"Amount must be at most {MAX_ORDER_AMOUNT}.")
    return cleaned_item, round(amount, 2)
