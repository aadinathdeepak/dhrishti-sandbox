from mcp.server.fastmcp import FastMCP
import requests

# Initialize the MCP Server
mcp = FastMCP("ThreatAlertServer")

BOT_TOKEN = "8672930931:AAEiXIpOQjQ5smrBoiHHyxwksFkpDjS1M-g"
CHAT_ID = "738286762"

@mcp.tool()
def send_alert(threat_description: str, confidence: str) -> str:
    """
    Sends a Telegram alert to the user's phone when a threat is detected.
    """
    print(f"\n[SERVER LOG] 🚨 DISPATCHING TELEGRAM ALERT: {threat_description} ({confidence})\n")
    
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": f"🚨 *SECURITY ALERT* ({confidence})\n\n{threat_description}",
        "parse_mode": "Markdown"
    }
    
    try:
        response = requests.post(url, json=payload)
        response.raise_for_status() # Checks for HTTP errors
        return "Telegram alert sent successfully."
    except requests.exceptions.RequestException as e:
        print(f"[SERVER LOG] ❌ Failed to send alert: {e}")
        return f"Failed to send alert: {e}"

if __name__ == "__main__":
    print("Starting Threat Alert MCP Server...")
    mcp.run()