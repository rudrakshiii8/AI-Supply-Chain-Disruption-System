
import pandas as pd

file_path = "data/DataCoSupplyChainDataset.csv"

df = pd.read_csv(file_path, encoding="latin1", low_memory=False)

print("\n--- DELIVERY STATUS DISTRIBUTION ---")
print(df["Delivery Status"].value_counts())

print("\n--- LATE DELIVERY RISK DISTRIBUTION ---")
print(df["Late_delivery_risk"].value_counts())

print("\n--- SHIPPING MODE ANALYSIS ---")
print(
    df.groupby("Shipping Mode")[
        "Days for shipping (real)"
    ].mean().round(2)
)

print("\n--- ACTUAL VS SCHEDULED SHIPPING DAYS ---")
print(
    df[
        [
            "Days for shipping (real)",
            "Days for shipment (scheduled)"
        ]
    ].describe().round(2)
)

print("\n--- TOP 10 PRODUCTS BY ORDER QUANTITY ---")
print(
    df.groupby("Product Name")["Order Item Quantity"]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)
