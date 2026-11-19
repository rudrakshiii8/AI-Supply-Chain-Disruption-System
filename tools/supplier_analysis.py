import pandas as pd
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "suppliers.csv"


def compare_suppliers(product_id, required_quantity=1):

    print(f"\n[SUPPLIER AGENT] Comparing suppliers for {product_id}...")

    df = pd.read_csv(DATA_PATH)

    required_columns = [
        "product_id",
        "supplier_name",
        "available_quantity",
        "unit_price",
        "lead_time_days",
        "reliability_score",
        "supplier_location"
    ]

    if not set(required_columns).issubset(df.columns):
        raise ValueError("Supplier dataset has missing columns.")

    suppliers = df[df["product_id"] == product_id].copy()

    if suppliers.empty:
        return {
            "product_id": product_id,
            "status": "NO ALTERNATE SUPPLIERS FOUND",
            "suppliers": []
        }

    suppliers["total_cost"] = (
        suppliers["unit_price"] * required_quantity
    )

    suppliers["availability_status"] = suppliers[
        "available_quantity"
    ].apply(
        lambda quantity:
        "AVAILABLE" if quantity >= required_quantity
        else "INSUFFICIENT STOCK"
    )

    suppliers = suppliers[
        suppliers["available_quantity"] >= required_quantity
    ]

    suppliers = suppliers.sort_values(
        by=["lead_time_days", "reliability_score", "unit_price"],
        ascending=[True, False, True]
    )

    result = {
        "product_id": product_id,
        "required_quantity": required_quantity,
        "status": "ALTERNATE SUPPLIERS FOUND" if not suppliers.empty
                  else "NO FEASIBLE SUPPLIER",
        "suppliers": suppliers.to_dict(orient="records")
    }

    print("[SUPPLIER AGENT] Supplier comparison completed.")

    return result


if __name__ == "__main__":

    result = compare_suppliers("P101", 50)

    print("\n========== SUPPLIER COMPARISON ==========")
    print("Product:", result["product_id"])
    print("Status:", result["status"])

    for supplier in result["suppliers"]:
        print(
            supplier["supplier_name"],
            "| Quantity:", supplier["available_quantity"],
            "| Lead Time:", supplier["lead_time_days"], "days",
            "| Reliability:", supplier["reliability_score"], "%",
            "| Total Cost:", supplier["total_cost"]
        )