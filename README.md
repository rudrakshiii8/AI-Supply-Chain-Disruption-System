# AI-Powered Multi-Agent Supply Chain Disruption Detection and Business Recovery System

## Project Overview

An Agentic AI-based decision-support system designed to identify potential supply chain disruptions, analyze operational risks, and recommend suitable business recovery strategies for e-commerce operations.

The system combines historical delivery analysis, inventory monitoring, external disruption research, supplier comparison, AI-based risk assessment, and human-in-the-loop decision-making through an interactive Streamlit dashboard.

It also includes Gmail-based supplier email automation, allowing a manager to review and approve a supplier communication before the email is sent.

## Key Features

- **Historical Delivery Analysis:** Analyzes historical delivery performance using the DataCo Supply Chain dataset.
- **Inventory Monitoring:** Identifies products with potential stockout risks.
- **External Disruption Research:** Retrieves external supply chain information using the Tavily Search API.
- **Alternative Supplier Comparison:** Compares suppliers based on price, reliability, and lead time using sample supplier data.
- **AI-Based Risk Assessment:** Uses Google Gemini to analyze operational risks and provide insights.
- **Business Recovery Planning:** Generates recovery options and business recommendations.
- **Human-in-the-Loop Approval:** Allows the manager to review and approve proposed recovery actions.
- **Gmail Supplier Email Automation:** Sends supplier emails through Gmail after manager confirmation and approval.
- **Interactive Dashboard:** Provides operational insights, agent activity, approval history, and analysis reports through Streamlit.

## System Workflow

START  
↓  
Supervisor / Query Classification  
↓  
Conditional Routing  
↓  
Historical Data Analysis / External Web Research  
↓  
Inventory Risk Analysis  
↓  
Alternative Supplier Comparison  
↓  
Recovery Planning  
↓  
AI-Based Risk Assessment  
↓  
Business Recommendations  
↓  
Manager Review and Approval  
↓  
Supplier Email Automation (Gmail)  
↓  
Final Report and Dashboard  
↓  
END

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Agent Workflow Orchestration | LangGraph |
| AI / LLM | Google Gemini |
| External Research | Tavily Search API |
| Frontend / Dashboard | Streamlit |
| Data Processing | Pandas |
| Data Visualization | Plotly |
| Email Integration | Gmail API |
| Authentication | Google OAuth 2.0 |

## Project Structure

```text
supply-chain-agent/
│
├── agent/
│   ├── state.py
│   └── workflow.py
│
├── data/
│   ├── DataCoSupplyChainDataset.csv
│   ├── inventory_data.csv
│   └── suppliers.csv
│
├── tools/
│   ├── ai_analysis.py
│   ├── delivery_analysis.py
│   ├── email_agent.py
│   ├── inventory_analysis.py
│   ├── recovery_planner.py
│   ├── supplier_analysis.py
│   └── web_search.py
│
├── app.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Data Sources

1. **DataCo Supply Chain Dataset:** Public Kaggle dataset used for historical delivery performance analysis.
2. **Inventory Dataset:** Simulated inventory data containing product stock, daily demand, and supplier lead-time information.
3. **Supplier Dataset:** Simulated supplier information used for alternative supplier comparison and recovery planning.
4. **External Web Research:** Supply chain disruption information retrieved through the Tavily Search API.

## Gmail Email Automation

The system integrates Gmail API to automate supplier communication.

Working process:

1. The system generates a supplier recovery option.
2. The manager reviews the proposed supplier and purchase details.
3. The manager approves the proposed action.
4. The system prepares a supplier email containing the product ID, required quantity, and expected lead time.
5. After the manager confirms the recipient and clicks the send button, the email is sent through Gmail.
6. The Gmail message ID and email status are displayed in the dashboard.

**Important:** Supplier emails are real Gmail messages, whereas purchase orders are simulated for demonstration purposes.

## Human-in-the-Loop Mechanism

The system does not automatically execute procurement decisions.

A manager reviews the proposed recovery option and explicitly approves the action. Supplier communication is sent only after the manager confirms the recipient and authorizes sending.

This keeps the manager involved in important business decisions.

## Setup Instructions

### 1. Clone the Repository

```bash
git clone https://github.com/rudrakshiii8/AI-Supply-Chain-Disruption-System.git
cd AI-Supply-Chain-Disruption-System
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API Keys

Create a `.env` file in the project root and add the required API keys:

```env
GOOGLE_API_KEY=your_gemini_api_key
TAVILY_API_KEY=your_tavily_api_key
```

Add other provider keys only if they are configured in your application.

### 5. Configure Gmail API

- Enable Gmail API in Google Cloud Console.
- Configure OAuth consent and create OAuth client credentials.
- Download the OAuth credentials file as `credentials.json`.
- Place it in the project root.
- Run the application and complete Google OAuth authorization when prompted.

The generated `token.json` stores the local authentication token.

**Never upload `.env`, `credentials.json`, or `token.json` to GitHub.**

### 6. Add the Historical Dataset

Download the DataCo Supply Chain dataset from Kaggle and place it inside the `data/` directory with this filename:

```text
DataCoSupplyChainDataset.csv
```

### 7. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser.

## Important Notes and Limitations

- The DataCo dataset is public historical data and is not a live company database.
- Inventory and supplier datasets contain simulated sample data.
- Supplier prices, reliability, and lead times are demonstration values.
- Purchase orders are simulated; no real procurement transaction is performed.
- Supplier emails are sent through Gmail only after manager approval and confirmation.
- Approval and purchase-order history are maintained in Streamlit session state and may reset when the application session or server restarts.
- External research is triggered through user queries; continuous real-time monitoring is not currently implemented.
- Gmail integration requires valid OAuth credentials and authorized Gmail access.

## Future Scope

- Company-specific login and authentication with role-based access control.
- Secure company-wise data access using unique company identifiers or access codes.
- Integration with live ERP systems and company inventory databases.
- Real-time shipment tracking through logistics APIs.
- Weather-based disruption monitoring and delivery risk analysis.
- Predictive machine learning models for delivery delays and stockout forecasting.
- Advanced autonomous planning and multi-agent coordination.
- Persistent database integration for approval history and purchase-order records.
- Blockchain-based supply chain traceability and audit transparency.
- Scalable processing for large-scale supply chain operations.

## Project Objective

The main objective of this project is to demonstrate how Agentic AI, workflow orchestration, external research, operational data analysis, and human-in-the-loop automation can work together to support supply chain disruption management and business recovery decisions.