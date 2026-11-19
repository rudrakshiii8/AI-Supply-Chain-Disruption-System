
import pandas as pd

DATA_PATH = "data/DataCoSupplyChainDataset.csv"


def analyze_delivery_performance():
    """Analyze historical supply chain delivery performance."""

    df = pd.read_csv(
        DATA_PATH,
        encoding="latin1",
        low_memory=False
    )

    total_orders = len(df)

    late_orders = (
        df["Delivery Status"] == "Late delivery"
    ).sum()

    on_time_orders = (
        df["Delivery Status"] == "Shipping on time"
    ).sum()

    advance_orders = (
        df["Delivery Status"] == "Advance shipping"
    ).sum()

    cancelled_orders = (
        df["Delivery Status"] == "Shipping canceled"
    ).sum()

    late_percentage = round(
        (late_orders / total_orders) * 100, 2
    )

    avg_actual_days = round(
        df["Days for shipping (real)"].mean(), 2
    )

    avg_scheduled_days = round(
        df["Days for shipment (scheduled)"].mean(), 2
    )

    return {
        "total_orders": total_orders,
        "late_orders": int(late_orders),
        "on_time_orders": int(on_time_orders),
        "advance_orders": int(advance_orders),
        "cancelled_orders": int(cancelled_orders),
        "late_percentage": late_percentage,
        "average_actual_shipping_days": avg_actual_days,
        "average_scheduled_shipping_days": avg_scheduled_days
    }


if __name__ == "__main__":
    result = analyze_delivery_performance()

    print("\n===== DELIVERY PERFORMANCE REPORT =====")

    for key, value in result.items():
        print(f"{key}: {value}")
