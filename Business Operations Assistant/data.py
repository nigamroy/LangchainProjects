
from typing import TypedDict


class Product(TypedDict):
    name: str
    stock_packets: int
    unit_price_paise: int


class Order(TypedDict):
    product_id: str
    quantity: int
    status: str


INVENTORY: dict[str, Product] = {
    "tea_masala": {
        "name": "Tea Masala",
        "stock_packets": 120,
        "unit_price_paise": 500,
    },
    "oregano": {
        "name": "Oregano",
        "stock_packets": 45,
        "unit_price_paise": 600,
    },
    "chilli_flakes": {
        "name": "Chilli Flakes",
        "stock_packets": 0,
        "unit_price_paise": 550,
    },
}

ORDERS: dict[str, Order] = {
    "ORD001": {
        "product_id": "tea_masala",
        "quantity": 20,
        "status": "shipped",
    },
    "ORD002": {
        "product_id": "oregano",
        "quantity": 10,
        "status": "processing",
    },
}