
from langgraph.graph import StateGraph, START, END

from agent.state import SupplyChainState

from tools.delivery_analysis import analyze_delivery_performance
from tools.inventory_analysis import analyze_inventory
from tools.web_search import search_supply_chain_disruptions
from tools.ai_analysis import generate_risk_analysis
from tools.supplier_analysis import compare_suppliers
from tools.recovery_planner import generate_recovery_options


# --------------------------------------------------
# HELPER: Keep metric names consistent
# --------------------------------------------------

def get_metric(data, *possible_names):

    for name in possible_names:
        value = data.get(name)

        if value is not None:
            return value

    return None


# --------------------------------------------------
# 1. SUPERVISOR AGENT
# --------------------------------------------------

def classify_query(state: SupplyChainState):

    query = state.get("user_query", "").lower()

    historical_words = [
        "historical", "history", "dataset",
        "delivery performance", "late delivery",
        "past orders", "shipping performance",
        "historical data", "delivery delays"
    ]

    web_words = [
        "latest", "current", "recent", "news",
        "port", "weather", "congestion",
        "disruption", "supplier", "market",
        "external", "global"
    ]

    needs_historical = any(
        word in query for word in historical_words
    )

    needs_web = any(
        word in query for word in web_words
    )

    if needs_historical and needs_web:
        task_type = "both"
    elif needs_historical:
        task_type = "historical"
    else:
        task_type = "web"

    print(f"\n[SUPERVISOR AGENT] Selected task: {task_type}")

    return {
        "task_type": task_type,
        "execution_log": state.get("execution_log", [])
        + [f"Supervisor selected: {task_type}"]
    }


# --------------------------------------------------
# 2. HISTORICAL DATA ANALYST
# --------------------------------------------------

def run_historical_analysis(state: SupplyChainState):

    print("\n[HISTORICAL ANALYST] Analyzing delivery dataset...")

    try:
        result = analyze_delivery_performance()

        if not isinstance(result, dict):
            raise ValueError(
                "Historical analysis returned invalid data."
            )

        print("[HISTORICAL ANALYST] Analysis completed.")

        return {
            "historical_analysis": result,
            "tools_used": state.get("tools_used", [])
            + ["Historical Delivery Analysis"],
            "execution_log": state.get("execution_log", [])
            + ["Historical delivery analysis completed"]
        }

    except Exception as error:

        print("[ERROR] Historical analysis failed:", error)

        return {
            "historical_analysis": None,
            "errors": state.get("errors", [])
            + [f"Historical analysis failed: {error}"],
            "execution_log": state.get("execution_log", [])
            + ["Historical analysis failed"]
        }


# --------------------------------------------------
# 3. LIVE RESEARCH AGENT
# --------------------------------------------------

def run_web_research(state: SupplyChainState):

    print("\n[LIVE RESEARCH AGENT] Searching external information...")

    try:
        results = search_supply_chain_disruptions(
            state.get("user_query", "")
        )

        if isinstance(results, dict) and "error" in results:
            raise RuntimeError(results["error"])

        if not isinstance(results, list):
            raise ValueError(
                "Web search returned an unexpected result."
            )

        print(f"[LIVE RESEARCH AGENT] Found {len(results)} results.")

        return {
            "web_search_results": results,
            "tools_used": state.get("tools_used", [])
            + ["Tavily Web Search"],
            "execution_log": state.get("execution_log", [])
            + [f"External research completed: {len(results)} results"]
        }

    except Exception as error:

        print("[ERROR] Web research failed:", error)

        return {
            "web_search_results": [],
            "errors": state.get("errors", [])
            + [f"Web search failed: {error}"],
            "execution_log": state.get("execution_log", [])
            + ["External research failed"]
        }


# --------------------------------------------------
# 4. INVENTORY MONITORING AGENT
# --------------------------------------------------

def run_inventory_analysis(state: SupplyChainState):

    print("\n[INVENTORY AGENT] Checking stock availability...")

    try:
        result = analyze_inventory()

        if not isinstance(result, dict):
            raise ValueError(
                "Inventory analysis returned invalid data."
            )

        print("[INVENTORY AGENT] Inventory analysis completed.")

        return {
            "inventory_analysis": result,
            "tools_used": state.get("tools_used", [])
            + ["Inventory Monitoring"],
            "execution_log": state.get("execution_log", [])
            + ["Inventory analysis completed"]
        }

    except Exception as error:

        print("[ERROR] Inventory analysis failed:", error)

        return {
            "inventory_analysis": None,
            "errors": state.get("errors", [])
            + [f"Inventory analysis failed: {error}"],
            "execution_log": state.get("execution_log", [])
            + ["Inventory analysis failed"]
        }


# --------------------------------------------------
# 5. SUPPLIER ANALYSIS AGENT
# --------------------------------------------------

def run_supplier_analysis(state: SupplyChainState):

    print("\n[SUPPLIER AGENT] Finding alternate suppliers...")

    inventory = state.get("inventory_analysis") or {}
    supplier_results = {}
    errors = []

    inventory_details = inventory.get("inventory_details", [])

    for product in inventory_details:

        if product.get("stockout_risk") != "HIGH":
            continue

        try:
            product_id = product["product_id"]

            required_quantity = max(
                1,
                int(
                    product["daily_demand"]
                    * product["expected_restock_days"]
                    - product["stock_quantity"]
                )
            )

            result = compare_suppliers(
                product_id,
                required_quantity
            )

            supplier_results[product_id] = result

        except Exception as error:

            error_message = (
                f"Supplier comparison failed for "
                f"{product.get('product_id', 'unknown product')}: {error}"
            )

            print("[ERROR]", error_message)
            errors.append(error_message)

    print(
        f"[SUPPLIER AGENT] "
        f"Analyzed {len(supplier_results)} high-risk products."
    )

    return {
        "supplier_analysis": supplier_results,
        "tools_used": state.get("tools_used", [])
        + ["Supplier Comparison Tool"],
        "execution_log": state.get("execution_log", [])
        + ["Alternate supplier analysis completed"],
        "errors": state.get("errors", []) + errors
    }


# --------------------------------------------------
# 6. RECOVERY PLANNING AGENT
# --------------------------------------------------

def run_recovery_planning(state: SupplyChainState):

    print("\n[RECOVERY PLANNING AGENT] Creating recovery plans...")

    try:
        supplier_analysis = state.get("supplier_analysis") or {}

        options = generate_recovery_options(supplier_analysis)

        selected_option = options[0] if options else None

        approval_status = (
            "PENDING" if selected_option else "NOT_AVAILABLE"
        )

        print(
            f"[RECOVERY PLANNING AGENT] "
            f"Generated {len(options)} recovery options."
        )

        return {
            "recovery_options": options,
            "selected_recovery_option": selected_option,
            "approval_status": approval_status,
            "tools_used": state.get("tools_used", [])
            + ["Recovery Planning Agent"],
            "execution_log": state.get("execution_log", [])
            + ["Recovery options generated for manager review"]
        }

    except Exception as error:

        print("[ERROR] Recovery planning failed:", error)

        return {
            "recovery_options": [],
            "selected_recovery_option": None,
            "approval_status": "NOT_AVAILABLE",
            "errors": state.get("errors", [])
            + [f"Recovery planning failed: {error}"],
            "execution_log": state.get("execution_log", [])
            + ["Recovery planning failed"]
        }


# --------------------------------------------------
# 7. ROUTING
# --------------------------------------------------

def route_query(state: SupplyChainState):

    if state.get("task_type") in ["historical", "both"]:
        return "historical"

    return "web"


def route_after_historical(state: SupplyChainState):

    if state.get("task_type") == "both":
        return "web"

    return "inventory"


# --------------------------------------------------
# 8. RISK ASSESSMENT AGENT
# --------------------------------------------------

def run_risk_assessment(state: SupplyChainState):

    print("\n[RISK ASSESSMENT AGENT] Starting risk assessment...")

    historical = state.get("historical_analysis") or {}
    inventory = state.get("inventory_analysis") or {}
    web_results = state.get("web_search_results") or {}
    supplier_analysis = state.get("supplier_analysis") or {}

    has_evidence = bool(
        historical or inventory or web_results or supplier_analysis
    )

    if not has_evidence:

        return {
            "risk_analysis": (
                "Risk assessment unavailable because "
                "no evidence was collected."
            ),
            "errors": state.get("errors", [])
            + ["No evidence available for risk assessment"],
            "execution_log": state.get("execution_log", [])
            + ["Risk assessment skipped"]
        }

    analysis_input = dict(historical)

    analysis_input["inventory_analysis"] = inventory
    analysis_input["supplier_analysis"] = supplier_analysis

    try:
        result = generate_risk_analysis(
            historical_analysis=analysis_input,
            web_search_results=web_results
        )

        if not result:
            raise ValueError("AI returned an empty response.")

        print("[RISK ASSESSMENT AGENT] AI assessment completed.")

        return {
            "risk_analysis": result,
            "tools_used": state.get("tools_used", [])
            + ["AI Risk Assessment"],
            "execution_log": state.get("execution_log", [])
            + ["AI risk assessment completed"]
        }

    except Exception as error:

        print("[WARNING] AI unavailable. Using local fallback.")

        late_percentage = get_metric(
            historical, "late_percentage"
        )

        high_risk = inventory.get("high_risk_products")
        low_stock = inventory.get("low_stock_products")

        fallback = (
            "LOCAL FALLBACK RISK ASSESSMENT\n\n"
            "AI analysis was unavailable. This assessment is "
            "generated using local business rules.\n\n"
            f"Historical late delivery rate: "
            f"{late_percentage if late_percentage is not None else 'Not analyzed'}\n"
            f"Products with high stockout risk: "
            f"{high_risk if high_risk is not None else 'Not analyzed'}\n"
            f"Products requiring reorder: "
            f"{low_stock if low_stock is not None else 'Not analyzed'}\n"
            f"External research results collected: {len(web_results)}\n\n"
            "Limitation: Inventory figures are simulated business data. "
            "Historical delivery figures come from the DataCo dataset. "
            "External research requires source verification."
        )

        return {
            "risk_analysis": fallback,
            "errors": state.get("errors", [])
            + [f"AI unavailable; local fallback used: {error}"],
            "execution_log": state.get("execution_log", [])
            + ["Local fallback risk assessment generated"]
        }


# --------------------------------------------------
# 9. DECISION & RECOMMENDATION AGENT
# --------------------------------------------------

def generate_recommendations(state: SupplyChainState):

    print("\n[DECISION AGENT] Generating business recommendations...")

    recommendations = []

    historical = state.get("historical_analysis") or {}
    inventory = state.get("inventory_analysis") or {}
    recovery_options = state.get("recovery_options") or []

    late_percentage = get_metric(
        historical, "late_percentage"
    )

    avg_actual = get_metric(
        historical,
        "average_actual_shipping_days",
        "average_actual_days"
    )

    avg_scheduled = get_metric(
        historical,
        "average_scheduled_shipping_days",
        "average_scheduled_days"
    )

    if late_percentage is not None and late_percentage > 30:

        recommendations.append(
            f"High delivery delay rate detected ({late_percentage}%). "
            "Investigate delayed shipments and review delivery schedules."
        )

    if (
        avg_actual is not None
        and avg_scheduled is not None
        and avg_actual > avg_scheduled
    ):

        recommendations.append(
            "Average actual shipping time exceeds scheduled shipping time. "
            "Review delivery commitments and logistics performance."
        )

    inventory_details = inventory.get("inventory_details", [])

    for product in inventory_details:

        if product.get("reorder_status") == "REORDER REQUIRED":

            recommendations.append(
                f"Prioritize replenishment of {product.get('product_name')}. "
                f"Current stock: {product.get('stock_quantity')}, "
                f"estimated stock remaining: "
                f"{product.get('days_of_stock_remaining')} days."
            )

    if recovery_options:

        best_option = recovery_options[0]

        recommendations.append(
            f"Suggested recovery option for "
            f"{best_option['product_id']}: "
            f"{best_option['supplier_name']} "
            f"with estimated lead time of "
            f"{best_option['lead_time_days']} days. "
            "Manager approval is required before execution."
        )

    if not recommendations:

        recommendations.append(
            "No immediate rule-based action was identified from the "
            "available data. Continue monitoring delivery and inventory."
        )

    print("[DECISION AGENT] Recommendations generated.")

    return {
        "recommendations": recommendations,
        "execution_log": state.get("execution_log", [])
        + ["Business recommendations generated"]
    }


# --------------------------------------------------
# 10. REPORT AGENT
# --------------------------------------------------

def create_summary(state: SupplyChainState):

    print("\n[REPORT AGENT] Preparing final report...")

    historical = state.get("historical_analysis") or {}
    inventory = state.get("inventory_analysis") or {}
    supplier_analysis = state.get("supplier_analysis") or {}
    recovery_options = state.get("recovery_options") or {}

    late_percentage = get_metric(
        historical, "late_percentage"
    )

    avg_actual = get_metric(
        historical,
        "average_actual_shipping_days",
        "average_actual_days"
    )

    avg_scheduled = get_metric(
        historical,
        "average_scheduled_shipping_days",
        "average_scheduled_days"
    )

    def display(value, suffix=""):

        if value is None:
            return "Not analyzed"

        return f"{value}{suffix}"

    recommendations_text = "\n".join(
        f"- {item}"
        for item in state.get("recommendations", [])
    ) or "No recommendations available."

    supplier_lines = []

    for product_id, analysis in supplier_analysis.items():

        supplier_lines.append(
            f"\nProduct: {product_id}\n"
            f"Required Quantity: {analysis.get('required_quantity', 'N/A')}\n"
            f"Status: {analysis.get('status', 'N/A')}"
        )

        for supplier in analysis.get("suppliers", []):

            supplier_lines.append(
                f"  - {supplier['supplier_name']} | "
                f"Lead Time: {supplier['lead_time_days']} days | "
                f"Reliability: {supplier['reliability_score']}% | "
                f"Total Cost: {supplier['total_cost']}"
            )

    supplier_text = "\n".join(supplier_lines) or (
        "No alternate supplier comparison available."
    )

    recovery_lines = []

    for option in recovery_options:

        recovery_lines.append(
            f"- Product: {option['product_id']} | "
            f"Supplier: {option['supplier_name']} | "
            f"Lead Time: {option['lead_time_days']} days | "
            f"Reliability: {option['reliability_score']}% | "
            f"Total Cost: {option['total_cost']} | "
            f"Priority: {option['priority']}"
        )

    recovery_text = "\n".join(recovery_lines) or (
        "No recovery options available."
    )

    execution_text = "\n".join(
        f"- {item}"
        for item in state.get("execution_log", [])
    ) or "No execution trace available."

    errors_text = "\n".join(
        f"- {item}"
        for item in state.get("errors", [])
    ) or "No errors recorded."

    report = f"""
==================================================
SUPPLY CHAIN INTELLIGENCE REPORT
==================================================

TASK:
{state.get('user_query', 'Not specified')}

TASK TYPE:
{state.get('task_type', 'Not classified')}


1. HISTORICAL DELIVERY ANALYSIS
--------------------------------
Total Orders: {display(historical.get('total_orders'))}
Late Orders: {display(historical.get('late_orders'))}
Late Delivery Rate: {display(late_percentage, '%')}
Average Actual Shipping Days: {display(avg_actual)}
Average Scheduled Shipping Days: {display(avg_scheduled)}


2. INVENTORY ANALYSIS
--------------------------------
Total Products: {display(inventory.get('total_products'))}
Low Stock Products: {display(inventory.get('low_stock_products'))}
High Risk Products: {display(inventory.get('high_risk_products'))}


3. RISK ASSESSMENT
--------------------------------
{state.get('risk_analysis') or 'Not available'}


4. ALTERNATE SUPPLIER ANALYSIS
--------------------------------
{supplier_text}


5. RECOVERY PLANNING
--------------------------------
{recovery_text}

Approval Status: {state.get('approval_status', 'Not available')}

Selected Recovery Option:
{state.get('selected_recovery_option') or 'Not selected'}


6. BUSINESS RECOMMENDATIONS
--------------------------------
{recommendations_text}


7. TOOLS EXECUTED
--------------------------------
{', '.join(state.get('tools_used', [])) or 'No tools executed'}


8. EXECUTION TRACE
--------------------------------
{execution_text}


9. ERRORS AND WARNINGS
--------------------------------
{errors_text}


DATA LIMITATIONS:
- Historical delivery information comes from the DataCo dataset.
- Inventory figures are simulated business data.
- Supplier information is simulated demonstration data.
- Recovery costs and lead times are estimates from the simulated dataset.
- External research results require source verification.
- Manager approval is required before any procurement action.
- No real purchase order or supplier email is executed by this workflow.


==================================================
"""

    return {
        "final_response": report,
        "execution_log": state.get("execution_log", [])
        + ["Final report generated"]
    }


# --------------------------------------------------
# 11. BUILD LANGGRAPH WORKFLOW
# --------------------------------------------------

def build_workflow():

    builder = StateGraph(SupplyChainState)

    builder.add_node("classify", classify_query)
    builder.add_node("historical", run_historical_analysis)
    builder.add_node("web", run_web_research)
    builder.add_node("inventory", run_inventory_analysis)
    builder.add_node("supplier", run_supplier_analysis)
    builder.add_node("recovery", run_recovery_planning)
    builder.add_node("risk", run_risk_assessment)
    builder.add_node("recommendations", generate_recommendations)
    builder.add_node("summary", create_summary)

    builder.add_edge(START, "classify")

    builder.add_conditional_edges(
        "classify",
        route_query,
        {
            "historical": "historical",
            "web": "web"
        }
    )

    builder.add_conditional_edges(
        "historical",
        route_after_historical,
        {
            "web": "web",
            "inventory": "inventory"
        }
    )

    builder.add_edge("web", "inventory")
    builder.add_edge("inventory", "supplier")
    builder.add_edge("supplier", "recovery")
    builder.add_edge("recovery", "risk")
    builder.add_edge("risk", "recommendations")
    builder.add_edge("recommendations", "summary")
    builder.add_edge("summary", END)

    return builder.compile()


# --------------------------------------------------
# 12. RUN WORKFLOW DIRECTLY FOR TESTING
# --------------------------------------------------

if __name__ == "__main__":

    app = build_workflow()

    initial_state = {

        "user_query": (
            "Investigate recent Shanghai port congestion "
            "and analyze historical delivery performance "
            "and inventory risks."
        ),

        "task_type": None,

        "historical_analysis": None,
        "inventory_analysis": None,
        "web_search_results": None,
        "supplier_analysis": None,

        "risk_analysis": None,
        "recommendations": None,
        "recovery_options": [],
        "selected_recovery_option": None,

        "approval_status": None,
        "execution_result": None,

        "final_response": None,

        "tools_used": [],
        "execution_log": [],
        "errors": []
    }

    result = app.invoke(initial_state)

    print("\n========== AGENT EXECUTION REPORT ==========")

    print("\nTOOLS EXECUTED:")

    for tool in result.get("tools_used", []):
        print("-", tool)

    print("\nEXECUTION LOG:")

    for log in result.get("execution_log", []):
        print("-", log)

    print("\nRISK ASSESSMENT:")
    print(result.get("risk_analysis"))

    print("\nSUPPLIER ANALYSIS:")

    for product_id, analysis in (
        result.get("supplier_analysis") or {}
    ).items():

        print("\nProduct:", product_id)

        for supplier in analysis.get("suppliers", []):

            print(
                supplier["supplier_name"],
                "| Lead Time:", supplier["lead_time_days"],
                "| Reliability:", supplier["reliability_score"],
                "| Cost:", supplier["total_cost"]
            )

    print("\nRECOVERY OPTIONS:")

    for option in result.get("recovery_options") or []:

        print(
            option["product_id"],
            "| Supplier:", option["supplier_name"],
            "| Priority:", option["priority"],
            "| Lead Time:", option["lead_time_days"],
            "| Cost:", option["total_cost"]
        )

    print("\nAPPROVAL STATUS:")
    print(result.get("approval_status"))

    print("\nRECOMMENDATIONS:")

    for item in result.get("recommendations") or []:
        print("-", item)

    print("\nERRORS:")

    for error in result.get("errors", []):
        print("-", error)

    print("\nFINAL REPORT:")
    print(result.get("final_response"))
