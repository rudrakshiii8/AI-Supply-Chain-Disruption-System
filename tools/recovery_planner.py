
def generate_recovery_options(supplier_analysis):

    print("\n[RECOVERY PLANNING AGENT] Evaluating recovery options...")

    recovery_options = []

    for product_id, analysis in supplier_analysis.items():

        suppliers = analysis.get("suppliers", [])

        for supplier in suppliers:

            lead_time = supplier["lead_time_days"]
            reliability = supplier["reliability_score"]
            total_cost = supplier["total_cost"]

            if lead_time <= 3 and reliability >= 90:
                priority = "HIGH"
            elif lead_time <= 5 and reliability >= 85:
                priority = "MEDIUM"
            else:
                priority = "LOW"

            recovery_options.append({
                "product_id": product_id,
                "supplier_name": supplier["supplier_name"],
                "quantity": analysis["required_quantity"],
                "lead_time_days": lead_time,
                "reliability_score": reliability,
                "total_cost": total_cost,
                "priority": priority,
                "approval_status": "PENDING"
            })

    recovery_options.sort(
        key=lambda option: (
            {"HIGH": 1, "MEDIUM": 2, "LOW": 3}[option["priority"]],
            option["lead_time_days"],
            -option["reliability_score"],
            option["total_cost"]
        )
    )

    print("[RECOVERY PLANNING AGENT] Recovery options generated.")

    return recovery_options
