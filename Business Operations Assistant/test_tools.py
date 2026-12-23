from pydantic import ValidationError
from tools import calculate_quote

cases = [
    {"product_id": "tea_masala", "quantity": 80},
    {"product_id": "tea_masala", "quantity": 150},
    {"product_id": "tea_masala", "quantity": 0},
    {"product_id": "unknown", "quantity": 5},
    {"product_id": "tea_masala", "quantity": 2.5},
    {"product_id": "tea_masala", "quantity": True},
]

for case in cases:
    try:
        print(case, "→", calculate_quote.invoke(case))
    except ValidationError:
        print(case, "→ Rejected: quantity must be an integer.")
