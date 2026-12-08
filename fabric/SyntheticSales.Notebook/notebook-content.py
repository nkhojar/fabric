# Fabric notebook source

# METADATA ********************

# META {
# META   "kernel_info": {
# META     "name": "synapse_pyspark"
# META   },
# META   "dependencies": {}
# META }

# MARKDOWN ********************

# # Synthetic sales - Developer B release preview
# All rows are generated in this notebook. No customer data, credentials,
# external connections, lakehouse dependencies, or persistent writes.
# This baseline is suitable for feature branches and staged promotion.

# CELL ********************

from decimal import Decimal

RELEASE = "1.0.0"
STRICT_VALIDATION = False


def summarize_sales(rows, strict=False):
    seen = set()
    totals = {}
    for row in rows:
        order_id = row["order_id"]
        quantity = row["quantity"]
        unit_price = Decimal(str(row["unit_price"]))
        if strict:
            if order_id in seen:
                raise ValueError(f"Duplicate order: {order_id}")
            if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
                raise ValueError(f"Invalid quantity for order: {order_id}")
            if not unit_price.is_finite() or unit_price < 0:
                raise ValueError(f"Invalid unit price for order: {order_id}")
        seen.add(order_id)
        region = row["region"]
        totals[region] = totals.get(region, Decimal("0")) + quantity * unit_price
    return {region: str(total.quantize(Decimal("0.01"))) for region, total in sorted(totals.items())}


def demo_rows():
    return [
        {"order_id": "DEMO-001", "region": "North", "quantity": 2, "unit_price": "100.00"},
        {"order_id": "DEMO-002", "region": "South", "quantity": 3, "unit_price": "50.00"},
        {"order_id": "DEMO-003", "region": "North", "quantity": 1, "unit_price": "25.00"},
    ]


# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

result = summarize_sales(demo_rows(), strict=STRICT_VALIDATION)
expected = {"North": "225.00", "South": "150.00"}
if result != expected:
    raise AssertionError(f"Sales validation failed: {result!r} != {expected!r}")
print({"release": RELEASE, "validation": "PASS", "totals": result, "grand_total": "375.00"})
print("Developer B preview: release banner only; sales logic is unchanged.")

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }
