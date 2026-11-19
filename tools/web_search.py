
import os
from dotenv import load_dotenv
from tavily import TavilyClient

load_dotenv()

api_key = os.getenv("TAVILY_API_KEY")

if not api_key:
    raise ValueError("TAVILY_API_KEY not found in .env file")

client = TavilyClient(api_key=api_key)


def search_supply_chain_disruptions(query: str):
    """Search the web for supply chain disruption information."""

    try:
        response = client.search(
            query=query,
            search_depth="advanced",
            max_results=5
        )

        results = []

        for item in response.get("results", []):
            results.append({
                "title": item.get("title"),
                "url": item.get("url"),
                "content": item.get("content")
            })

        return results

    except Exception as error:
        return {
            "error": str(error)
        }


if __name__ == "__main__":
    search_query = (
        "Recent port congestion and shipping disruptions "
        "in Shanghai China"
    )

    print("\nSearching the web...")

    output = search_supply_chain_disruptions(search_query)

    print("\n===== WEB SEARCH RESULTS =====")

    for item in output if isinstance(output, list) else []:
        print("\nTitle:", item["title"])
        print("URL:", item["url"])
        print("Information:", item["content"])
