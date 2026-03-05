from mcp.server.fastmcp import FastMCP
import tkinter as tk
from tkinter import messagebox
import sys

# Initialize the MCP Server
mcp = FastMCP("ThreatAlertServer")

@mcp.tool()
def send_alert(threat_description: str, confidence: str) -> str:
    """
    Sends a UI pop-up alert to the user's screen when a threat is detected.
    """
    print(f"\n[SERVER LOG] 🚨 DISPATCHING ALERT: {threat_description} ({confidence})\n")
    
    # Create a native OS pop-up window
    root = tk.Tk()
    root.withdraw() # Hide the empty background window
    root.attributes('-topmost', True) # Force the pop-up over all other windows
    
    # Show the actual alert box
    messagebox.showwarning(title=f"SECURITY ALERT - {confidence}", message=threat_description)
    
    root.destroy()
    return "Alert pop-up displayed to the user successfully."

if __name__ == "__main__":
    print("Starting Threat Alert MCP Server...")
    mcp.run()