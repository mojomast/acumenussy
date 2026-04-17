"""Sample source module A — simple business logic."""

def calculate_price(quantity: int, unit_price: float) -> float:
    """Calculate total price."""
    return quantity * unit_price


def apply_discount(total: float, discount_pct: float) -> float:
    """Apply percentage discount."""
    if discount_pct < 0:
        return total
    if discount_pct > 100:
        return 0.0
    return total * (1 - discount_pct / 100)


def format_currency(amount: float) -> str:
    """Format amount as currency string."""
    return f"${amount:.2f}"
