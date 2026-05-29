import os
import time
import asyncio
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import google.generativeai as genai

app = FastAPI()

# Configure Gemini
api_key = os.environ.get("GEMINI_API_KEY", "YOUR_API_KEY_HERE_FOR_LOCAL_TESTING")
genai.configure(api_key=api_key)
model = genai.GenerativeModel('gemini-1.5-flash')

# ==========================================
# ARCHITECTURE DEMO: IN-MEMORY CACHE
# ==========================================
# In production, this would be Redis. 
# Here, it's a simple dictionary mapping: Log String -> AI Response
response_cache = {}

class LogPayload(BaseModel):
    log_text: str

@app.post("/api/analyze")
async def analyze_log(payload: LogPayload):
    start_time = time.time()
    
    # 1. CACHE CHECK
    log_hash = payload.log_text.strip()
    if log_hash in response_cache:
        elapsed = time.time() - start_time
        return {
            "status": "CACHE HIT ⚡",
            "time_taken": f"{elapsed:.4f} seconds",
            "analysis": response_cache[log_hash]
        }
    
    # 2. CACHE MISS -> CALL GEMINI
    prompt = f"You are a DevOps assistant. Briefly explain the root cause of this log and how to fix it in 2 sentences: {payload.log_text}"
    response = model.generate_content(prompt)
    
    # 3. SAVE TO CACHE
    response_cache[log_hash] = response.text
    elapsed = time.time() - start_time
    
    return {
        "status": "CACHE MISS (Called Gemini API) ☁️",
        "time_taken": f"{elapsed:.2f} seconds",
        "analysis": response.text
    }

# ==========================================
# ARCHITECTURE DEMO: BATCHING / CONCURRENCY
# ==========================================
@app.post("/api/batch")
async def batch_analyze():
    start_time = time.time()
    
    # Three common infrastructure errors
    batch_logs = [
        "OOMKilled: pod memory limit exceeded",
        "HTTP 502 Bad Gateway nginx upstream",
        "Error: context deadline exceeded (Client.Timeout exceeded while awaiting headers)"
    ]
    
    # Concurrent Batching using Asyncio
    async def fetch_ai(log):
        prompt = f"Give a 1 sentence fix for: {log}"
        # Running the synchronous Gemini call in an async thread pool
        return await asyncio.to_thread(model.generate_content, prompt)

    # Fire all 3 requests to Google simultaneously
    results = await asyncio.gather(*(fetch_ai(log) for log in batch_logs))
    
    elapsed = time.time() - start_time
    
    return {
        "time_taken": f"{elapsed:.2f} seconds",
        "processed_count": len(batch_logs),
        "results": [res.text for res in results]
    }

# ==========================================
# FRONTEND UI (Served directly for the demo)
# ==========================================
@app.get("/", response_class=HTMLResponse)
async def get_ui():
    return """
    <html>
        <head>
            <title>AI DevOps Triage</title>
            <style>
                body { font-family: system-ui; margin: 40px; background: #f4f4f9; }
                .container { max-width: 800px; margin: auto; background: white; padding: 20px; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }
                textarea { width: 100%; height: 100px; margin-bottom: 10px; font-family: monospace; }
                button { background: #007bff; color: white; border: none; padding: 10px 20px; cursor: pointer; border-radius: 5px; margin-right: 10px;}
                button:hover { background: #0056b3; }
                .batch-btn { background: #28a745; }
                .batch-btn:hover { background: #1e7e34; }
                pre { background: #eee; padding: 10px; border-radius: 5px; white-space: pre-wrap; }
            </style>
        </head>
        <body>
            <div class="container">
                <h2>☁️ AI Log Triage & Architecture Demo</h2>
                
                <h3>1. The Caching Demo</h3>
                <p>Paste a log below. The first run will hit the Gemini API. Click it again to see the Cache Hit.</p>
                <textarea id="logInput">nginx: [emerg] bind() to 0.0.0.0:80 failed (98: Address already in use)</textarea>
                <br>
                <button onclick="analyzeLog()">Analyze Log</button>
                <pre id="singleResult">Results will appear here...</pre>

                <hr>

                <h3>2. The Batching / Concurrency Demo</h3>
                <p>Sends 3 different logs to Gemini simultaneously using FastAPI's Async Event Loop.</p>
                <button class="batch-btn" onclick="runBatch()">Run Async Batch</button>
                <pre id="batchResult">Batch results will appear here...</pre>
            </div>

            <script>
                async function analyzeLog() {
                    document.getElementById('singleResult').innerText = "Loading...";
                    const text = document.getElementById('logInput').value;
                    const res = await fetch('/api/analyze', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({log_text: text})
                    });
                    const data = await res.json();
                    document.getElementById('singleResult').innerText = 
                        `Status: ${data.status}\\nTime: ${data.time_taken}\\n\\nAnalysis: ${data.analysis}`;
                }

                async function runBatch() {
                    document.getElementById('batchResult').innerText = "Processing 3 logs concurrently...";
                    const res = await fetch('/api/batch', { method: 'POST' });
                    const data = await res.json();
                    let output = `Total Time for 3 Logs: ${data.time_taken}\\n\\n`;
                    data.results.forEach((r, i) => { output += `Log ${i+1}: ${r}\\n`; });
                    document.getElementById('batchResult').innerText = output;
                }
            </script>
        </body>
    </html>
    """