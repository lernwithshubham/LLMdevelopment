import os
import time
import asyncio
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import google.generativeai as genai

app = FastAPI()

# Configure Gemini
api_key = os.environ.get("GEMINI_API_KEY", "YOUR_API_KEY_HERE")
genai.configure(api_key=api_key)
model = genai.GenerativeModel('gemini-2.5-flash')

# In-memory dictionary for caching
response_cache = {}

# --- Pydantic Data Models ---
class SingleLog(BaseModel):
    log_text: str

class BatchLogs(BaseModel):
    logs: list[str]

# ==========================================
# CONCEPT 1: THE BASELINE (FastAPI Proxy)
# ==========================================
@app.post("/api/baseline")
async def analyze_baseline(payload: SingleLog):
    """Always hits Google. No caching. No batching."""
    start_time = time.time()
    try:
        prompt = f"Fix this error in 1 sentence: {payload.log_text}"
        # Native async call to Gemini
        response = await model.generate_content_async(prompt)
        elapsed = time.time() - start_time
        
        return {
            "status": "API CALL ☁️",
            "time_taken": f"{elapsed:.2f} seconds",
            "analysis": response.text
        }
    except Exception as e:
        return {"status": "ERROR ❌", "time_taken": "0s", "analysis": str(e)}

# ==========================================
# CONCEPT 2: THE CACHE LAYER
# ==========================================
@app.post("/api/cache")
async def analyze_with_cache(payload: SingleLog):
    """Checks memory first. Only hits Google if it's a Cache Miss."""
    start_time = time.time()
    log_hash = payload.log_text.strip()
    
    # 1. CACHE CHECK
    if log_hash in response_cache:
        elapsed = time.time() - start_time
        return {
            "status": "CACHE HIT ⚡",
            "time_taken": f"{elapsed:.4f} seconds",
            "analysis": response_cache[log_hash]
        }
    
    # 2. CACHE MISS
    try:
        prompt = f"Fix this error in 1 sentence: {payload.log_text}"
        response = await model.generate_content_async(prompt)
        
        # 3. SAVE TO CACHE
        response_cache[log_hash] = response.text
        elapsed = time.time() - start_time
        
        return {
            "status": "CACHE MISS (API Called) ☁️",
            "time_taken": f"{elapsed:.2f} seconds",
            "analysis": response.text
        }
    except Exception as e:
        return {"status": "ERROR ❌", "time_taken": "0s", "analysis": str(e)}

# ==========================================
# CONCEPT 3: ASYNC CONCURRENCY (Batching)
# ==========================================
@app.post("/api/batch")
async def analyze_batch(payload: BatchLogs):
    """Takes multiple logs from the user and fires them simultaneously."""
    start_time = time.time()
    
    async def fetch_ai(log_text):
        if not log_text.strip():
            return "No log provided."
        try:
            prompt = f"Fix this error in 1 sentence: {log_text}"
            response = await model.generate_content_async(prompt)
            return response.text
        except Exception as e:
            return f"Error: {str(e)}"

    # asyncio.gather fires all requests at the exact same time
    results = await asyncio.gather(*(fetch_ai(log) for log in payload.logs))
    elapsed = time.time() - start_time
    
    return {
        "time_taken": f"{elapsed:.2f} seconds",
        "processed_count": len(payload.logs),
        "results": results
    }

# ==========================================
# FRONTEND UI (Decoupled Interface)
# ==========================================
@app.get("/", response_class=HTMLResponse)
async def get_ui():
    return """
    <html>
        <head>
            <title>AI Architecture Decoupled</title>
            <style>
                body { font-family: system-ui; margin: 40px; background: #f4f4f9; color: #333; }
                .container { max-width: 900px; margin: auto; background: white; padding: 30px; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }
                .section { margin-bottom: 40px; padding-bottom: 20px; border-bottom: 2px solid #eee; }
                textarea { width: 100%; height: 60px; margin-bottom: 10px; font-family: monospace; padding: 8px; box-sizing: border-box; }
                button { background: #007bff; color: white; border: none; padding: 10px 20px; cursor: pointer; border-radius: 5px; margin-bottom: 15px;}
                button:hover { background: #0056b3; }
                .btn-cache { background: #fd7e14; } .btn-cache:hover { background: #e8590c; }
                .btn-batch { background: #28a745; } .btn-batch:hover { background: #1e7e34; }
                pre { background: #2d2d2d; color: #a9b7c6; padding: 15px; border-radius: 5px; white-space: pre-wrap; font-size: 14px; }
                h2 { color: #2c3e50; } h3 { color: #34495e; margin-top: 0; }
            </style>
        </head>
        <body>
            <div class="container">
                <h2>🏗️ LLM Application Architecture</h2>
                
                <div class="section">
                    <h3>1. The Baseline (FastAPI API Gateway)</h3>
                    <p>Acts as a secure proxy. No caching. Every click sends a payload to Google.</p>
                    <textarea id="logBaseline">Nginx Error: 502 Bad Gateway</textarea>
                    <button onclick="runBaseline()">Run Baseline API Call</button>
                    <pre id="resBaseline">...</pre>
                </div>

                <div class="section">
                    <h3>2. The Cache Layer (Cost & Latency Control)</h3>
                    <p>Click once for a Cache Miss (API call). Click the same log again for a sub-millisecond Cache Hit.</p>
                    <textarea id="logCache">Kubernetes Warning: CrashLoopBackOff on CoreDNS pod</textarea>
                    <button class="btn-cache" onclick="runCache()">Run with Cache</button>
                    <pre id="resCache">...</pre>
                </div>

                <div class="section">
                    <h3>3. The Concurrency Engine (Asyncio Batching)</h3>
                    <p>FastAPI is non-blocking. Paste 3 distinct logs. We will open 3 parallel connections to Google simultaneously.</p>
                    <textarea id="batch1">Postgres FATAL: remaining connection slots are reserved</textarea>
                    <textarea id="batch2">Terraform Error: 403 Forbidden - Service account missing permissions</textarea>
                    <textarea id="batch3">Docker: Error response from daemon: No space left on device</textarea>
                    <button class="btn-batch" onclick="runBatch()">Run Concurrent Batch</button>
                    <pre id="resBatch">...</pre>
                </div>
            </div>

            <script>
                async function fetchApi(endpoint, payload, resultDivId) {
                    const resDiv = document.getElementById(resultDivId);
                    resDiv.innerText = "Executing Request...";
                    try {
                        const res = await fetch(endpoint, {
                            method: 'POST',
                            headers: {'Content-Type': 'application/json'},
                            body: JSON.stringify(payload)
                        });
                        const data = await res.json();
                        resDiv.innerText = JSON.stringify(data, null, 2);
                    } catch (e) {
                        resDiv.innerText = "Network Error: " + e;
                    }
                }

                function runBaseline() {
                    const text = document.getElementById('logBaseline').value;
                    fetchApi('/api/baseline', {log_text: text}, 'resBaseline');
                }

                function runCache() {
                    const text = document.getElementById('logCache').value;
                    fetchApi('/api/cache', {log_text: text}, 'resCache');
                }

                function runBatch() {
                    const text1 = document.getElementById('batch1').value;
                    const text2 = document.getElementById('batch2').value;
                    const text3 = document.getElementById('batch3').value;
                    fetchApi('/api/batch', {logs: [text1, text2, text3]}, 'resBatch');
                }
            </script>
        </body>
    </html>
    """
    
