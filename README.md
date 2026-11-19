
# AI-Powered Multi-Agent Supply Chain Disruption Detection and Business Recovery System

## Project Overview
An Agentic AI-based decision-support prototype designed to identify potential supply chain disruptions, analyse operational risks and suggest recovery solutions for e-commerce businesses.

## Key Features
- Historical delivery performance analysis
- Inventory monitoring and stockout risk detection
- External disruption research using Tavily Search
- Alternative supplier comparison
- Gemini-based AI risk assessment
- Recovery planning and business recommendations
- Human-in-the-Loop approval
- Interactive Streamlit dashboard

## Workflow
START → Supervisor / Query Classification → Conditional Routing → Historical Analysis / Web Research → Inventory Analysis → Supplier Comparison → Recovery Planning → AI Risk Assessment → Business Recommendations → Final Report → END

## Technology Stack
- Python
- LangGraph
- Google Gemini
- Tavily Search API
- Streamlit
- Pandas
- Plotly

## Data Sources
- Public Kaggle DataCo Supply Chain dataset
- Simulated inventory dataset
- Simulated supplier dataset

## Setup Instructions
1. Clone this repository.
2. Create and activate a Python virtual environment.
3. Install dependencies:

   pip install -r requirements.txt

4. Create a local `.env` file and add your API keys:

   GOOGLE_API_KEY=your_gemini_api_key
   TAVILY_API_KEY=your_tavily_api_key

5. Download the DataCo dataset from Kaggle and place it inside the `data/` folder as `DataCoSupplyChainDataset.csv`.

6. Run the application:

   streamlit run app.py

## Important Notes
- The DataCo dataset is not included because of its large file size.
- Inventory and supplier CSVs contain simulated sample data.
- Purchase-order approval is simulated. No real supplier order or email is sent.
- Keep API keys private. Never upload your `.env` file.

## Future Scope
- Email Agent integration with manager approval
- Live ERP and inventory integration
- Supplier API integration
- Predictive delivery-delay analysis
- Continuous disruption monitoring
