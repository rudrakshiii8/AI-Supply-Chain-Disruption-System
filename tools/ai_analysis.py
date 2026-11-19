
import os
import json
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types
from groq import Groq


# =========================================
# 1. LOAD ENVIRONMENT VARIABLES
# =========================================

load_dotenv()

gemini_key = os.getenv("GEMINI_API_KEY")
groq_key = os.getenv("GROQ_API_KEY")


# =========================================
# 2. GEMINI CONFIGURATION
# =========================================

gemini_client = None

if gemini_key:
    gemini_client = genai.Client(
        api_key=gemini_key,
        http_options=types.HttpOptions(
            timeout=30000
        )
    )

GEMINI_MODEL = "gemini-3.8-flash"


# =========================================
# 3. GROQ CONFIGURATION
# =========================================

groq_client = None

if groq_key:
    groq_client = Groq(
        api_key=groq_key
    )

# Model verified in the user's Groq available-model list
GROQ_MODEL = "openai/gpt-oss-120b"


# =========================================
# 4. CREATE ANALYSIS PROMPT
# =========================================

def create_prompt(historical_analysis, web_search_results):

    historical_data = json.dumps(
        historical_analysis,
        indent=2,
        default=str
    )

    research_data = []

    for item in (web_search_results or [])[:5]:

        research_data.append({
            "title": item.get("title", ""),
            "url": item.get("url", ""),
            "information": item.get("content", "")[:1200]
        })

    web_data = json.dumps(
        research_data,
        indent=2,
        default=str
    )

    prompt = f"""
You are an expert Supply Chain Risk Assessment Analyst.

Analyze the following historical delivery data and web research.

HISTORICAL DELIVERY DATA:
{historical_data}

CURRENT WEB RESEARCH:
{web_data}

Your responsibilities:

1. Identify major historical delivery problems.
2. Investigate possible external supply chain disruptions.
3. Explain their potential business impact.
4. Assign a risk level: LOW, MEDIUM, or HIGH.
5. Provide five practical recommendations.
6. Suggest immediate recovery actions.
7. Suggest long-term preventive measures.

Important rules:

- Use only the provided evidence.
- Do not invent supplier or shipment information.
- Clearly distinguish historical facts from possible risks.
- Mention missing or insufficient information.
- Include source URLs when discussing web findings.
- Use professional and understandable language.

Required output:

SUPPLY CHAIN RISK ASSESSMENT

1. Executive Summary
2. Historical Performance Findings
3. External Disruption Insights
4. Overall Risk Level
5. Recommended Actions
6. Immediate Action Plan
7. Long-term Preventive Measures
8. Data Limitations
"""

    return prompt


# =========================================
# 5. GEMINI ANALYSIS
# =========================================

def run_gemini(prompt):

    if gemini_client is None:
        raise RuntimeError(
            "GEMINI_API_KEY is not configured."
        )

    for attempt in range(2):

        try:

            print(
                f"[GEMINI] Attempt {attempt + 1}/2"
            )

            response = gemini_client.models.generate_content(
                model=GEMINI_MODEL,
                contents=prompt
            )

            if not response.text:

                raise RuntimeError(
                    "Gemini returned an empty response."
                )

            print(
                "[GEMINI] Analysis completed successfully."
            )

            return response.text.strip()

        except Exception as error:

            error_message = str(error).upper()

            # Daily quota exceeded: switch directly to Groq
            if (
                "RESOURCE_EXHAUSTED" in error_message
                or "429" in error_message
            ):

                print(
                    "[GEMINI] Daily quota exceeded."
                )

                raise RuntimeError(
                    "Gemini daily quota exceeded."
                ) from error

            # Authentication or invalid model errors
            if any(
                code in error_message
                for code in ["401", "403", "404"]
            ):

                raise RuntimeError(
                    f"Gemini configuration error: {error}"
                ) from error

            print(
                f"[GEMINI ERROR] {error}"
            )

            if attempt == 0:

                print(
                    "[GEMINI] Retrying in 2 seconds..."
                )

                time.sleep(2)

    raise RuntimeError(
        "Gemini failed after 2 attempts."
    )


# =========================================
# 6. GROQ FALLBACK ANALYSIS
# =========================================

def run_groq(prompt):

    if groq_client is None:

        raise RuntimeError(
            "GROQ_API_KEY is not configured."
        )

    print(
        f"[GROQ] Using backup model: {GROQ_MODEL}"
    )

    response = groq_client.chat.completions.create(

        model=GROQ_MODEL,

        messages=[
            {
                "role": "system",
                "content": (
                    "You are an expert supply chain risk "
                    "assessment analyst. Provide evidence-based "
                    "analysis and practical business recommendations."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],

        temperature=0.2,

        max_completion_tokens=4000
    )

    result = response.choices[0].message.content

    if not result:

        raise RuntimeError(
            "Groq returned an empty response."
        )

    print(
        "[GROQ] Analysis completed successfully."
    )

    return result.strip()


# =========================================
# 7. MAIN RISK ANALYSIS FUNCTION
# =========================================

def generate_risk_analysis(
    historical_analysis,
    web_search_results
):

    prompt = create_prompt(
        historical_analysis,
        web_search_results
    )

    print(
        "\n[AI AGENT] Starting risk analysis..."
    )

    # First attempt: Gemini
    try:

        result = run_gemini(prompt)

        print(
            "[AI AGENT] Provider used: Gemini"
        )

        return result

    except Exception as gemini_error:

        print(
            f"\n[AI AGENT] Gemini unavailable: {gemini_error}"
        )

        print(
            "[AI AGENT] Switching to Groq fallback..."
        )

    # Second attempt: Groq
    try:

        result = run_groq(prompt)

        print(
            "[AI AGENT] Provider used: Groq"
        )

        return result

    except Exception as groq_error:

        print(
            "\n[AI AGENT] Both AI providers failed."
        )

        raise RuntimeError(
            f"Gemini failed: {gemini_error}. "
            f"Groq failed: {groq_error}"
        ) from groq_error


# =========================================
# 8. INDEPENDENT TESTING
# =========================================

if __name__ == "__main__":

    sample_historical_data = {

        "total_orders": 180519,
        "late_orders": 98977,
        "on_time_orders": 32196,
        "advance_orders": 41592,
        "cancelled_orders": 7754,

        "late_percentage": 54.83,

        "average_actual_shipping_days": 3.5,
        "average_scheduled_shipping_days": 2.93

    }

    sample_web_results = [

        {
            "title": "Shanghai Port Congestion",

            "url": (
                "https://www.portcast.io/"
                "port-congestion/shanghai"
            ),

            "content": (
                "External port congestion information "
                "retrieved through web research."
            )
        }

    ]

    try:

        result = generate_risk_analysis(
            sample_historical_data,
            sample_web_results
        )

        print(
            "\n========== RISK ASSESSMENT =========="
        )

        print(result)

        print(
            "\n========== TEST COMPLETED =========="
        )

    except Exception as error:

        print(
            "\n[ERROR] Risk assessment could not be generated."
        )

        print(error)