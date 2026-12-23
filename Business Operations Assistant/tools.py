from langchain.tools import tool
from data import INVENTORY, ORDERS
from pydantic import BaseModel, Field


class QuoteInput(BaseModel):
    product_id: str = Field(description="Product ID to quote.")
    quantity: int = Field(
        strict=True,
        description="Whole number of packets requested."
    )

@tool
def get_inventory(product_id: str)-> dict:
    """Look up stock in packets and unit price in paise for a product.
        Use for availability and pricing questions.
        Product IDs include tea_masala, oregano, and chilli_flakes.
        Returns status 'not_found' for unknown products.
    """
    product_id = product_id.strip().lower().replace(" ","_")

    product = INVENTORY.get(product_id)

    if product is None:
        return {
            "status": "not_found",
            "product_id": product_id,
            "message": "Product not found."
        }

    return {
        "status": "found",
        "product_id": product_id,
        **product
    }
    
@tool
def get_order(order_id: str) -> dict:
    """Look up order details and shipping status by order ID.
        Accepts IDs such as ORD001, ignoring case and surrounding spaces.
        Returns lookup_status 'not_found' for unknown orders.
    """
    order_id = order_id.strip().upper()
    order = ORDERS.get(order_id)
    if order is None:
        return {
            "lookup_status": "not_found",
            "order_id": order_id,
            "message": "Order not found."
        }

    return {
        "lookup_status": "found",
        "order_id": order_id,
        **order
    }

@tool(args_schema=QuoteInput)
def calculate_quote(product_id: str, quantity: int) -> dict:
    """Calculate a price quote for a product and quantity.
        Use for order cost, subtotal, and availability questions.
        Product IDs include tea_masala, oregano, and chilli_flakes.
        Returns status 'invalid_quantity' if quantity <= 0 and 'not_found' for unknown products.
    """
    product_id = product_id.strip().lower().replace(" ", "_")

    if quantity <= 0:
        return {
            "status": "invalid_quantity",
            "product_id": product_id,
            "quantity": quantity,
            "message": "Quantity must be greater than zero."
        }

    product = INVENTORY.get(product_id)

    if product is None:
        return {
            "status": "not_found",
            "product_id": product_id,
            "message": "Product not found."
        }

    unit_price_paise = product["unit_price_paise"]
    total_price_paise = unit_price_paise * quantity
    total_price_rupees = (
    f"{total_price_paise // 100}.{total_price_paise % 100:02d}"
)

    return {
        "status": "found",
        "product_id": product_id,
        "name": product["name"],
        "quantity": quantity,
        "unit_price_paise": unit_price_paise,
        "total_price_paise": total_price_paise,
        "total_price_rupees": total_price_rupees,
        "can_fulfill": quantity <= product["stock_packets"],
        "stock_packets": product["stock_packets"],
    }