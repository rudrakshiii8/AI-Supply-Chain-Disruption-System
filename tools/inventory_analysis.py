
import pandas as pd

DATA_PATH = "data/inventory_data.csv"


def analyze_inventory():

    print("\n[INVENTORY AGENT] Checking product inventory...")

    df = pd.read_csv(DATA_PATH)

    required_columns = [
        "product_id",
        "product_name",
        "supplier",
        "stock_quantity",
        "reorder_level",
        "daily_demand",
        "expected_restock_days",
        "supplier_location"
    ]

    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing CSV columns: {missing_columns}"
        )

    if df[required_columns].isnull().any().any():
        raise ValueError("Inventory dataset contains missing values.")

    if (
        (df["stock_quantity"] < 0).any()
        or (df["daily_demand"] <= 0).any()
        or (df["expected_restock_days"] < 0).any()
        or (df["reorder_level"] < 0).any()
    ):
        raise ValueError("Invalid inventory values detected.")

    df["days_of_stock_remaining"] = (
        df["stock_quantity"] / df["daily_demand"]
    ).round(2)

    df["stockout_risk"] = df.apply(
        lambda row: (
            "HIGH"
            if row["days_of_stock_remaining"]
            <= row["expected_restock_days"]
            else (
                "MEDIUM"
                if row["stock_quantity"] <= row["reorder_level"]
                else "LOW"
            )
        ),
        axis=1
    )

    df["reorder_status"] = df.apply(
        lambda row: (
            "REORDER REQUIRED"
            if row["stock_quantity"] <= row["reorder_level"]
            else "SUFFICIENT STOCK"
        ),
        axis=1
    )

    low_stock = df[
        df["reorder_status"] == "REORDER REQUIRED"
    ]

    high_risk = df[
        df["stockout_risk"] == "HIGH"
    ]

    result = {
        "total_products": int(len(df)),
        "low_stock_products": int(len(low_stock)),
        "high_risk_products": int(len(high_risk)),
        "inventory_details": df.to_dict(orient="records")
    }

    print("[INVENTORY AGENT] Inventory analysis completed.")

    return result


if __name__ == "__main__":

    result = analyze_inventory()

    print("\n========== INVENTORY REPORT ==========")

    print("Total Products:", result["total_products"])
    print("Low Stock Products:", result["low_stock_products"])
    print("High Risk Products:", result["high_risk_products"])

    print("\nProduct Details:")

    for item in result["inventory_details"]:
        print(
            item["product_name"],
            "| Stock:", item["stock_quantity"],
            "| Days Remaining:", item["days_of_stock_remaining"],
            "| Risk:", item["stockout_risk"],
            "| Status:", item["reorder_status"]
        )
