
import streamlit as st
import pandas as pd
import plotly.express as px
from agent.workflow import build_workflow
from tools.email_agent import get_supplier_email, send_supplier_email


# --------------------------------------------------
# 1. PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Supply Chain Intelligence",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# 2. CUSTOM DESIGN
# --------------------------------------------------

st.markdown("""
<style>
.stApp {
    background-color: #0B1120;
    color: #E5E7EB;
}

[data-testid="stSidebar"] {
    background-color: #111827;
}

h1, h2, h3 {
    color: #F8FAFC;
}

[data-testid="stMetric"] {
    background-color: #172033;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #263449;
}

.stButton button {
    background-color: #2563EB;
    color: white;
    border-radius: 9px;
    border: none;
    padding: 10px 18px;
    font-weight: 600;
}

.stButton button:hover {
    background-color: #1D4ED8;
    color: white;
}

.stTextArea textarea {
    background-color: #FFFFFF !important;
    color: #172033 !important;
    -webkit-text-fill-color: #172033 !important;
    caret-color: #172033 !important;
    font-size: 16px !important;
    font-weight: 500 !important;
    border: 1px solid #64748B !important;
    border-radius: 10px !important;
}

.stTextArea textarea::placeholder {
    color: #64748B !important;
    -webkit-text-fill-color: #64748B !important;
    opacity: 1 !important;
}

.stTextArea textarea:focus {
    border: 2px solid #3B82F6 !important;
    box-shadow: 0 0 0 2px rgba(59,130,246,0.15) !important;
}

[data-testid="stDataFrame"] {
    border: 1px solid #263449;
    border-radius: 10px;
}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# 3. HELPER FUNCTIONS
# --------------------------------------------------

def get_metric(data, *names, default=None):
    for name in names:
        value = data.get(name)
        if value is not None:
            return value
    return default


def format_metric(value, suffix=""):
    if value is None:
        return "Not analyzed"

    if isinstance(value, (int, float)):
        return f"{value:,.2f}".rstrip("0").rstrip(".") + suffix

    return f"{value}{suffix}"


def apply_chart_theme(fig):
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0B1120",
        plot_bgcolor="#0B1120",
        font=dict(color="#E5E7EB"),
        margin=dict(l=20, r=20, t=55, b=20)
    )
    return fig


def execute_analysis(query):
    """Run the LangGraph supply-chain workflow."""

    initial_state = {
        "user_query": query,
        "task_type": None,
        "historical_analysis": None,
        "inventory_analysis": None,
        "web_search_results": None,
        "supplier_analysis": None,
        "risk_analysis": None,
        "recommendations": None,
        "recovery_options": None,
        "selected_recovery_option": None,
        "approval_status": "PENDING",
        "execution_result": None,
        "final_response": None,
        "tools_used": [],
        "execution_log": [],
        "errors": []
    }

    workflow = build_workflow()
    return workflow.invoke(initial_state)


def option_key(option):
    return (
        str(option.get("product_id", "")),
        str(option.get("supplier_name", ""))
    )


def format_supplier_option(option):
    return (
        f"{option.get('supplier_name', 'Supplier')} | "
        f"{option.get('lead_time_days', 'N/A')} days | "
        f"{option.get('reliability_score', 'N/A')}% reliability | "
        f"₹{float(option.get('total_cost', 0) or 0):,.2f} | "
        f"{option.get('priority', 'N/A')} priority"
    )


# --------------------------------------------------
# 4. SESSION STATE
# --------------------------------------------------

if "workflow_result" not in st.session_state:
    st.session_state.workflow_result = None

if "query" not in st.session_state:
    st.session_state.query = ""

if "approval_decisions" not in st.session_state:
    st.session_state.approval_decisions = {}

if "approval_history" not in st.session_state:
    st.session_state.approval_history = []

if "simulated_purchase_orders" not in st.session_state:
    st.session_state.simulated_purchase_orders = []

if "sent_supplier_emails" not in st.session_state:
    st.session_state.sent_supplier_emails = {}


# --------------------------------------------------
# 5. SIDEBAR NAVIGATION
# --------------------------------------------------

st.sidebar.title("⚙️ Control Center")
st.sidebar.caption("SUPPLY CHAIN OPERATIONS")

page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "AI Assistant",
        "Delivery Analytics",
        "Inventory Management",
        "Recovery & Approval",
        "Agent Activity"
    ]
)

st.sidebar.divider()

st.sidebar.markdown("### System Components")

st.sidebar.success("Historical Data Analysis")
st.sidebar.success("Inventory Monitoring")
st.sidebar.success("Tavily External Research")
st.sidebar.info("Gemini AI with Local Fallback")
st.sidebar.success("Supplier Comparison & Recovery Planning")
st.sidebar.info("Manager Approval Gate (Simulated PO)")

st.sidebar.divider()

st.sidebar.caption(
    "Built with LangGraph • Gemini/Groq • Tavily • Streamlit • Plotly"
)


# --------------------------------------------------
# 6. LOAD LATEST RESULT
# --------------------------------------------------

result = st.session_state.workflow_result

historical = (
    result.get("historical_analysis") or {}
    if result else {}
)

inventory = (
    result.get("inventory_analysis") or {}
    if result else {}
)

inventory_details = inventory.get("inventory_details", [])

web_results = (
    result.get("web_search_results") or []
    if result else []
)

recovery_options = (
    result.get("recovery_options") or []
    if result else []
)


# --------------------------------------------------
# 7. APPLICATION HEADER
# --------------------------------------------------

st.title("📦 Supply Chain Intelligence")

st.caption(
    "AI-Powered Multi-Agent Supply Chain Intelligence "
    "& Risk Management System"
)

st.markdown(
    "Monitor delivery performance, inventory health, "
    "external disruptions and operational risks."
)

st.divider()


# --------------------------------------------------
# 8. OVERVIEW PAGE
# --------------------------------------------------

if page == "Overview":

    st.subheader("📊 Operational Overview")

    if not result:

        st.info(
            "No analysis available yet. "
            "Open AI Assistant and run your first analysis."
        )

    else:

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Total Orders",
            format_metric(historical.get("total_orders"))
        )

        col2.metric(
            "Late Delivery Rate",
            format_metric(historical.get("late_percentage"), "%")
        )

        col3.metric(
            "Low Stock Products",
            format_metric(inventory.get("low_stock_products"))
        )

        col4.metric(
            "High Risk Products",
            format_metric(inventory.get("high_risk_products"))
        )

        st.divider()

        left, right = st.columns(2)

        with left:

            st.subheader("🚚 Delivery Performance")

            delivery_metrics = {
                "Late": historical.get("late_orders"),
                "On Time": historical.get("on_time_orders"),
                "Advance": historical.get("advance_orders"),
                "Cancelled": historical.get("cancelled_orders")
            }

            available_metrics = {
                key: value
                for key, value in delivery_metrics.items()
                if value is not None
            }

            if available_metrics:

                delivery_df = pd.DataFrame({
                    "Category": list(available_metrics.keys()),
                    "Orders": list(available_metrics.values())
                })

                fig = px.pie(
                    delivery_df,
                    names="Category",
                    values="Orders",
                    hole=0.55,
                    title="Order Delivery Distribution"
                )

                st.plotly_chart(
                    apply_chart_theme(fig),
                    use_container_width=True
                )

            else:

                st.info(
                    "Historical delivery data was not requested or unavailable."
                )

        with right:

            st.subheader("📦 Inventory Risk Distribution")

            if inventory_details:

                inventory_df = pd.DataFrame(inventory_details)

                if "stockout_risk" in inventory_df.columns:

                    risk_data = (
                        inventory_df["stockout_risk"]
                        .value_counts()
                        .reset_index()
                    )

                    risk_data.columns = ["Risk Level", "Products"]

                    fig = px.bar(
                        risk_data,
                        x="Risk Level",
                        y="Products",
                        color="Risk Level",
                        title="Products by Stockout Risk"
                    )

                    st.plotly_chart(
                        apply_chart_theme(fig),
                        use_container_width=True
                    )

                else:

                    st.info("Stockout risk information is unavailable.")

            else:

                st.info("Inventory data is not available.")

        st.divider()

        st.subheader("🧠 Latest Risk Assessment")

        st.markdown(
            result.get("risk_analysis") or "Risk assessment unavailable."
        )


# --------------------------------------------------
# 9. AI ASSISTANT PAGE
# --------------------------------------------------

elif page == "AI Assistant":

    st.subheader("🤖 Supply Chain AI Assistant")

    st.write(
        "Ask a business question. The multi-agent system "
        "will select and execute the relevant analysis tools."
    )

    st.markdown("### Try an example query")

    example_queries = [
        "Analyze historical delivery performance and inventory risks.",
        "Investigate recent Shanghai port congestion.",
        "Analyze historical delivery delays and research recent supply chain disruptions.",
        "Analyze inventory risks, compare alternative suppliers and suggest recovery options."
    ]

    for index, example in enumerate(example_queries):

        if st.button(example, key=f"example_{index}"):

            st.session_state.query = example
            st.rerun()

    query = st.text_area(
        "Enter your query",
        value=st.session_state.query,
        height=120,
        placeholder=(
            "Example: Analyze delivery delays, inventory shortages "
            "and recent supplier disruptions."
        ),
        key="assistant_query"
    )

    if st.button("🚀 Run Supply Chain Analysis"):

        if not query.strip():

            st.warning("Please enter a query.")

        else:

            st.session_state.query = query

            try:

                with st.spinner(
                    "Supervisor and specialist agents are working..."
                ):

                    st.session_state.workflow_result = execute_analysis(query)

                # Reset previous manager decisions for the new analysis.
                st.session_state.approval_decisions = {}
                st.session_state.approval_history = []
                st.session_state.simulated_purchase_orders = []

                st.success("Workflow execution finished.")
                st.rerun()

            except Exception as error:

                st.error(f"Workflow failed: {error}")

    result = st.session_state.workflow_result

    if result:

        st.divider()

        st.subheader("📌 Analysis Results")

        st.markdown("### Risk Assessment")

        risk_text = result.get("risk_analysis")

        if risk_text:

            st.markdown(risk_text)

        else:

            st.warning("Risk assessment is not available.")

        st.markdown("### Business Recommendations")

        recommendations = result.get("recommendations") or []

        if recommendations:

            for item in recommendations:
                st.markdown(f"- {item}")

        else:

            st.info("No recommendations available.")

        st.markdown("### External Research Sources")

        research = result.get("web_search_results") or []

        if research:

            for item in research:

                title = item.get("title", "External source")
                url = item.get("url")

                if url:
                    st.markdown(f"- [{title}]({url})")

                if item.get("content"):
                    st.caption(str(item["content"])[:350])

        else:

            st.info("No external research results were collected.")


# --------------------------------------------------
# 10. DELIVERY ANALYTICS PAGE
# --------------------------------------------------

elif page == "Delivery Analytics":

    st.subheader("🚚 Delivery Analytics")

    if not result or not historical:

        st.info(
            "Historical delivery analysis is not available. "
            "Run a query that includes historical delivery performance."
        )

    else:

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Orders",
            format_metric(historical.get("total_orders"))
        )

        col2.metric(
            "Late Orders",
            format_metric(historical.get("late_orders"))
        )

        col3.metric(
            "Late Delivery Rate",
            format_metric(historical.get("late_percentage"), "%")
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

        if avg_actual is not None and avg_scheduled is not None:

            comparison = pd.DataFrame({
                "Shipping Metric": [
                    "Actual Shipping Days",
                    "Scheduled Shipping Days"
                ],
                "Days": [
                    avg_actual,
                    avg_scheduled
                ]
            })

            fig = px.bar(
                comparison,
                x="Shipping Metric",
                y="Days",
                color="Shipping Metric",
                title="Average Shipping Time Comparison"
            )

            st.plotly_chart(
                apply_chart_theme(fig),
                use_container_width=True
            )

        else:

            st.info("Shipping time comparison is unavailable.")


# --------------------------------------------------
# 11. INVENTORY MANAGEMENT PAGE
# --------------------------------------------------

elif page == "Inventory Management":

    st.subheader("📦 Inventory Management")

    if not inventory_details:

        st.info(
            "Inventory data is not available. "
            "Run an analysis to view inventory details."
        )

    else:

        inventory_df = pd.DataFrame(inventory_details)

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Products",
            format_metric(inventory.get("total_products"))
        )

        col2.metric(
            "Low Stock Products",
            format_metric(inventory.get("low_stock_products"))
        )

        col3.metric(
            "High Risk Products",
            format_metric(inventory.get("high_risk_products"))
        )

        st.divider()

        st.subheader("Product Inventory Table")

        display_columns = [
            "product_id",
            "product_name",
            "supplier",
            "stock_quantity",
            "reorder_level",
            "daily_demand",
            "days_of_stock_remaining",
            "stockout_risk",
            "reorder_status"
        ]

        available_columns = [
            column
            for column in display_columns
            if column in inventory_df.columns
        ]

        st.dataframe(
            inventory_df[available_columns],
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            "Note: Inventory figures are simulated business data, "
            "not live company inventory."
        )


# --------------------------------------------------
# 12. RECOVERY OPTIONS & HUMAN APPROVAL
# --------------------------------------------------

elif page == "Recovery & Approval":  

    st.subheader("🧾 Recovery Planning & Manager Approval")

    st.write(
        "Review supplier alternatives generated by the agents. "
        "A manager must approve an option before a simulated purchase "
        "order record is created."
    )

    if not result:

        st.info("Run a supply chain analysis first to generate recovery options.")

    elif not recovery_options:

        st.warning(
            "No recovery options are available. Run an analysis that includes "
            "inventory monitoring and supplier comparison."
        )

    else:

        # Merge generated supplier options with manager decisions.
        display_options = []

        for original_option in recovery_options:

            option = dict(original_option)

            decision = st.session_state.approval_decisions.get(
                option_key(option)
            )

            if decision:
                option["approval_status"] = decision
            else:
                option["approval_status"] = option.get(
                    "approval_status", "PENDING"
                )

            display_options.append(option)

        recovery_df = pd.DataFrame(display_options)

        st.markdown("### Available Supplier Alternatives")

        display_cols = [
            "product_id",
            "supplier_name",
            "quantity",
            "lead_time_days",
            "reliability_score",
            "total_cost",
            "priority",
            "approval_status"
        ]

        visible_cols = [
            column
            for column in display_cols
            if column in recovery_df.columns
        ]

        st.dataframe(
            recovery_df[visible_cols],
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            "Supplier names, prices, quantities and lead times in this demo "
            "are simulated estimates, not live supplier quotations."
        )

        products = sorted({
            str(option.get("product_id"))
            for option in display_options
            if option.get("product_id") is not None
        })

        st.divider()

        st.markdown("### Manager Decision")

        if products:

            selected_product = st.selectbox(
                "Select product",
                products,
                key="approval_product"
            )

            product_options = [
                option
                for option in display_options
                if str(option.get("product_id")) == selected_product
            ]

            labels = [
                format_supplier_option(option)
                for option in product_options
            ]

            selected_index = st.selectbox(
                "Choose supplier option",
                range(len(product_options)),
                format_func=lambda index: labels[index],
                key=f"approval_supplier_index_{selected_product}"
            )

            selected_option = product_options[selected_index]

            selected_key = option_key(selected_option)

            current_status = st.session_state.approval_decisions.get(
                selected_key,
                selected_option.get("approval_status", "PENDING")
            )

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Required Quantity",
                selected_option.get("quantity", "N/A")
            )

            col2.metric(
                "Lead Time",
                f"{selected_option.get('lead_time_days', 'N/A')} days"
            )

            col3.metric(
                "Reliability",
                f"{selected_option.get('reliability_score', 'N/A')}%"
            )

            st.write(
                f"**Estimated total cost:** "
                f"₹{float(selected_option.get('total_cost', 0) or 0):,.2f}"
            )

            st.write(f"**Current decision:** {current_status}")

            if current_status == "PENDING":

                approve_col, reject_col = st.columns(2)

                with approve_col:

                    if st.button(
                        "✅ Approve & Create Simulated PO",
                        use_container_width=True,
                        key="approve_selected_option"
                    ):

                        po_number = (
                            f"SIM-PO-{len(st.session_state.simulated_purchase_orders) + 1:04d}"
                        )

                        po_record = {
                            "po_id": po_number,
                            "product_id": selected_option.get("product_id"),
                            "supplier_name": selected_option.get("supplier_name"),
                            "quantity": selected_option.get("quantity"),
                            "estimated_total_cost": selected_option.get("total_cost"),
                            "lead_time_days": selected_option.get("lead_time_days"),
                            "status": "APPROVED - SIMULATED"
                        }

                        st.session_state.approval_decisions[selected_key] = "APPROVED"

                        st.session_state.simulated_purchase_orders.append(
                            po_record
                        )

                        st.session_state.approval_history.append({
                            **po_record,
                            "decision": "APPROVED"
                        })

                        st.success(
                            f"Approved. Simulated purchase order {po_number} created."
                        )

                        st.rerun()

                with reject_col:

                    if st.button(
                        "❌ Reject Option",
                        use_container_width=True,
                        key="reject_selected_option"
                    ):

                        st.session_state.approval_decisions[selected_key] = "REJECTED"

                        st.session_state.approval_history.append({
                            "product_id": selected_option.get("product_id"),
                            "supplier_name": selected_option.get("supplier_name"),
                            "decision": "REJECTED"
                        })

                        st.warning("Supplier option rejected.")

                        st.rerun()

            else:

                st.info(
                    f"This supplier option has already been marked {current_status}."
                )

            # --------------------------------------------------
            # GMAIL SUPPLIER EMAIL AUTOMATION (MANAGER CONTROLLED)
            # --------------------------------------------------

            if current_status == "APPROVED":

                st.divider()
                st.markdown("### 📧 Supplier Email Automation")

                email_key = option_key(selected_option)

                if email_key in st.session_state.sent_supplier_emails:
                    st.success("Supplier email has already been sent in this session.")
                    st.write(
                        "Gmail message ID:",
                        st.session_state.sent_supplier_emails[email_key]
                    )
                else:
                    try:
                        supplier_email = get_supplier_email(
                            selected_option.get("product_id"),
                            selected_option.get("supplier_name")
                        )

                        if not supplier_email:
                            st.warning(
                                "No valid email address was found for this supplier "
                                "in data/suppliers.csv. Check the email column."
                            )
                        else:
                            email_subject = (
                                f"Supply Request - Product "
                                f"{selected_option.get('product_id')}"
                            )

                            email_body = (
                                f"Dear {selected_option.get('supplier_name')},\n\n"
                                "We are contacting you regarding a supply requirement.\n\n"
                                f"Product ID: {selected_option.get('product_id')}\n"
                                f"Required Quantity: {selected_option.get('quantity')}\n"
                                f"Expected Lead Time: "
                                f"{selected_option.get('lead_time_days')} days\n\n"
                                "Please confirm product availability and delivery details.\n\n"
                                "Regards,\nSupply Chain Management Team"
                            )

                            st.write("**Recipient:**", supplier_email)
                            st.text_input(
                                "Email subject",
                                value=email_subject,
                                disabled=True,
                                key="supplier_email_subject_preview"
                            )
                            st.text_area(
                                "Email preview",
                                value=email_body,
                                height=190,
                                disabled=True,
                                key="supplier_email_body_preview"
                            )

                            confirm_send = st.checkbox(
                                "I have checked the recipient and approve sending this email.",
                                key="confirm_supplier_email_send"
                            )

                            if st.button(
                                "📨 Send Supplier Email",
                                disabled=not confirm_send,
                                key="send_supplier_email_button"
                            ):
                                try:
                                    with st.spinner("Sending supplier email through Gmail..."):
                                        gmail_message_id = send_supplier_email(
                                            supplier_email,
                                            selected_option.get("supplier_name"),
                                            email_subject,
                                            email_body
                                        )

                                    st.session_state.sent_supplier_emails[email_key] = (
                                        gmail_message_id or "Sent (message ID unavailable)"
                                    )
                                    st.success("Supplier email sent successfully through Gmail.")
                                    st.write("Gmail message ID:", gmail_message_id)
                                    st.rerun()

                                except Exception as email_error:
                                    st.error(f"Email sending failed: {email_error}")

                    except Exception as lookup_error:
                        st.error(f"Could not prepare supplier email: {lookup_error}")

        st.divider()

        st.markdown("### Approval History")

        if st.session_state.approval_history:

            st.dataframe(
                pd.DataFrame(st.session_state.approval_history),
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info("No manager decisions have been recorded yet.")

        st.markdown("### Simulated Purchase Orders")

        if st.session_state.simulated_purchase_orders:

            st.dataframe(
                pd.DataFrame(st.session_state.simulated_purchase_orders),
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info("No purchase orders have been approved yet.")

        st.warning(
            "Demo limitation: purchase orders are simulated and approval/email "
            "history is stored in Streamlit session state, so it may reset when "
            "the app session/server restarts. Supplier emails are real Gmail "
            "messages and are sent only after the manager checks the confirmation box "
            "and clicks Send Supplier Email."
        )


# --------------------------------------------------
# 13. AGENT ACTIVITY PAGE
# --------------------------------------------------

elif page == "Agent Activity":

    st.subheader("⚡ Agent Execution Monitor")

    if not result:

        st.info("No agent execution available yet.")

    else:

        st.markdown("### Tools Executed")

        tools = result.get("tools_used", [])

        if tools:

            for tool in tools:
                st.success(f"✓ {tool}")

        else:

            st.info("No tools were successfully executed.")

        st.divider()

        st.markdown("### Execution Trace")

        logs = result.get("execution_log", [])

        if logs:

            for index, log in enumerate(logs, start=1):
                st.markdown(f"**{index}.** {log}")

        else:

            st.info("No execution trace available.")

        st.divider()

        st.markdown("### Errors and Warnings")

        errors = result.get("errors", [])

        if errors:

            for error in errors:
                st.warning(error)

        else:

            st.success("No errors recorded.")


# --------------------------------------------------
# 14. EXPORT REPORT
# --------------------------------------------------

if st.session_state.workflow_result:

    st.divider()

    st.subheader("📄 Export Analysis")

    current_result = st.session_state.workflow_result

    report = current_result.get("final_response", "") or ""

    col1, col2 = st.columns(2)

    with col1:

        st.download_button(
            label="⬇️ Download Supply Chain Report",
            data=report,
            file_name="supply_chain_report.txt",
            mime="text/plain"
        )

    with col2:

        current_inventory = (
            current_result.get("inventory_analysis") or {}
        )

        export_details = current_inventory.get(
            "inventory_details", []
        )

        if export_details:

            inventory_export = pd.DataFrame(export_details)

            csv_data = inventory_export.to_csv(index=False)

            st.download_button(
                label="⬇️ Download Inventory CSV",
                data=csv_data,
                file_name="inventory_analysis.csv",
                mime="text/csv"
            )

        else:

            st.caption("Inventory export is unavailable.")


# --------------------------------------------------
# 15. FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Supply Chain Intelligence System | "
    "LangGraph • Gemini/Groq • Tavily • Streamlit • Plotly"
)
