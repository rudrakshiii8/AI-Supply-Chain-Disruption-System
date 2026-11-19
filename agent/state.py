
from typing import TypedDict, Optional, List, Dict, Any


class SupplyChainState(TypedDict, total=False):

    # User request and task routing
    user_query: str
    task_type: Optional[str]

    # Existing analysis results
    historical_analysis: Optional[Dict[str, Any]]
    inventory_analysis: Optional[Dict[str, Any]]
    web_search_results: Optional[List[Dict[str, Any]]]

    # Supplier analysis
    supplier_analysis: Optional[Dict[str, Any]]

    # Risk and business decisions
    risk_analysis: Optional[str]
    recommendations: Optional[List[str]]
    recovery_options: Optional[List[Dict[str, Any]]]
    selected_recovery_option: Optional[Dict[str, Any]]

    # Human approval and execution
    approval_status: Optional[str]
    execution_result: Optional[Dict[str, Any]]

    # Final output
    final_response: Optional[str]

    # Agent tracking
    tools_used: List[str]
    execution_log: List[str]
    errors: List[str]
