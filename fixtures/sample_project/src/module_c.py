"""Sample source module C — complex order processing."""

class OrderProcessor:
    """Process orders with discount rules and inventory checks."""

    def __init__(self, inventory: dict, pricing_rules: dict):
        self.inventory = inventory
        self.pricing_rules = pricing_rules

    def process_order(self, order: dict) -> dict:
        """Process a single order."""
        result = {"items": [], "total": 0.0, "status": "pending"}

        for item in order.get("items", []):
            sku = item.get("sku", "")
            qty = item.get("quantity", 0)

            # Check inventory
            if sku not in self.inventory:
                result["status"] = "error"
                result["items"].append({"sku": sku, "error": "not_found"})
                continue

            if self.inventory[sku] < qty:
                result["status"] = "partial"
                result["items"].append({"sku": sku, "error": "insufficient_stock"})
                continue

            # Calculate price
            base_price = self.pricing_rules.get(sku, {}).get("price", 0.0)
            discount = self.pricing_rules.get(sku, {}).get("discount", 0.0)

            if qty >= 10 and discount < 0.15:
                discount = 0.15  # bulk discount
            elif qty >= 5 and discount < 0.10:
                discount = 0.10  # volume discount

            item_total = base_price * qty * (1 - discount)
            result["items"].append({
                "sku": sku,
                "quantity": qty,
                "unit_price": base_price,
                "discount": discount,
                "total": item_total,
            })
            result["total"] += item_total

        # Apply coupon
        coupon = order.get("coupon")
        if coupon and coupon in self.pricing_rules.get("coupons", {}):
            result["total"] *= (1 - self.pricing_rules["coupons"][coupon])

        # Tax
        tax_rate = order.get("tax_rate", 0.0)
        if tax_rate > 0:
            result["total"] *= (1 + tax_rate)

        if result["status"] == "pending":
            result["status"] = "confirmed"

        return result

    def check_inventory(self, sku: str, qty: int) -> bool:
        """Check if SKU is available in requested quantity."""
        return self.inventory.get(sku, 0) >= qty

    def get_restock_recommendations(self) -> list:
        """Get items that need restocking."""
        recommendations = []
        for sku, qty in self.inventory.items():
            threshold = self.pricing_rules.get(sku, {}).get("restock_threshold", 10)
            if qty < threshold:
                recommendations.append({
                    "sku": sku,
                    "current": qty,
                    "threshold": threshold,
                })
        return recommendations
