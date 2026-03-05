import cv2
import time
import sqlite3
import faiss
import asyncio
from ultralytics import YOLO
from sentence_transformers import SentenceTransformer
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
 
# --- 1. SETUP DATABASES & MODELS ---
print("Loading Models & Databases...")
yolo_model = YOLO('yolov8n.pt') 
embedder = SentenceTransformer('all-MiniLM-L6-v2')

# Setup SQLite
conn = sqlite3.connect('realtime_logs.db')
cursor = conn.cursor()
cursor.execute('''CREATE TABLE IF NOT EXISTS logs 
                  (id INTEGER PRIMARY KEY, timestamp REAL, caption TEXT)''')
conn.commit()

# Setup FAISS
dimension = 384 # Output dimension of MiniLM
faiss_index = faiss.IndexFlatL2(dimension)

async def run_live_feed(mcp_session):
    print("\nStarting Live Feed Simulation...")
    cap = cv2.VideoCapture("../test_video.mp4")
    
    cooldown = 0 # Prevents spamming alerts every single frame
    
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            print("Video ended.")
            break
            
        current_time_ms = cap.get(cv2.CAP_PROP_POS_MSEC)
        
        # --- 2. VISION PIPELINE ---
        # Run YOLO on the current frame
        results = yolo_model(frame, verbose=False)
        detected_classes = [yolo_model.names[int(box.cls)] for box in results[0].boxes]
        
        # --- 3. REAL-TIME INDEXING ---
        # Generate a simple caption based on what YOLO sees
        if detected_classes:
            caption = f"Detected: {', '.join(detected_classes)}"
            
            # Add to FAISS and SQLite
            vector = embedder.encode([caption])
            faiss_index.add(vector)
            cursor.execute("INSERT INTO logs (timestamp, caption) VALUES (?, ?)", (current_time_ms, caption))
            conn.commit()
            
            # --- 4. THREAT DETECTION & MCP ALERT ---
            # For this demo, let's pretend detecting a 'person' or 'cell phone' is a threat.
            # (Change these to 'knife', 'scissors', etc., based on your needs)
            threat_keywords = ['person', 'car'] 
            
            if any(threat in detected_classes for threat in threat_keywords) and cooldown <= 0:
                print(f"\n⚠️ THREAT DETECTED AT {current_time_ms/1000:.1f}s: {caption}")
                print("Calling MCP Server to dispatch alert...")
                
                # Automatically call the Server Tool!
                await mcp_session.call_tool(
                    "send_alert", 
                    arguments={
                        "threat_description": f"Suspicious activity spotted at {current_time_ms/1000:.1f}s: {caption}",
                        "confidence": "HIGH"
                    }
                )
                
                cooldown = 150 # Wait ~150 frames before allowing another popup
        
        cooldown -= 1
        
        # --- 5. DISPLAY FEED ---
        # Draw YOLO boxes for visual feedback
        annotated_frame = results[0].plot()
        cv2.imshow("DHRISHTI - Real-Time Sandbox", annotated_frame)
        
        # Allow async events to process and handle OpenCV window
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
            
        await asyncio.sleep(0.01)

    cap.release()
    cv2.destroyAllWindows()
    conn.close()

async def main():
    # Configure the client to boot up the MCP server via the command line
    server_params = StdioServerParameters(
        command="python",
        args=["../MCP_server/server.py"]
    )
    
    print("Connecting to MCP Server...")
    # Establish connection to the server
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            print("MCP Connection Established!")
            
            # Start the video loop, passing the connected session
            await run_live_feed(session)

if __name__ == "__main__":
    asyncio.run(main())