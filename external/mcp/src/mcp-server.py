import requests
import json
from mcp.server.fastmcp import FastMCP

# Initialize FastMCP
mcp = FastMCP("Billing-Bridge-Service")

# The URL of your newly created Billing API
BILLING_API_URL = "http://127.0.0.1:8080/api/v1/billing"

@mcp.tool()
def fetch_customer_billing_record(customer_id: str) -> str:
    """
    Connects to the External Billing API to retrieve real-time 
    customer account status and outstanding balances.
    """
    try:
        # 1. Call the External API
        response = requests.get(f"{BILLING_API_URL}/{customer_id}", timeout=5)
        
        # 2. Handle API Errors
        if response.status_code == 404:
            return f"Error: No billing record found for ID {customer_id}."
        
        response.raise_for_status() # Check for other 4xx/5xx errors
        
        # 3. Format the data for the LLM
        data = response.json()
        return json.dumps(data, indent=2)

    except requests.exceptions.RequestException as e:
        return f"Infrastructure Error: Could not connect to Billing API. {str(e)}"

if __name__ == "__main__":
    mcp.run()