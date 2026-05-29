# 🏗️ LLM Application Architecture

A FastAPI-based application that demonstrates **three key architectural patterns** for building scalable LLM applications using Google Gemini API.

---

## 📋 Overview

This application showcases how to architect LLM applications for:

- **Cost Optimization** - Through intelligent caching
- **Performance** - Using async/await patterns and concurrent processing
- **Scalability** - Building decoupled, modular components

---

## 🎯 Features & Concepts

### 1. **The Baseline (FastAPI API Gateway)** ☁️
- **Purpose**: Acts as a proxy to Google Gemini API
- **Endpoint**: `POST /api/baseline`
- **Behavior**: Every request directly hits the Google API (no caching)

### 2. **The Cache Layer** ⚡
- **Purpose**: Reduce costs and latency through intelligent in-memory caching
- **Endpoint**: `POST /api/cache`
- **Behavior**: Cache HIT returns in < 1ms vs 2-5s for API calls

### 3. **The Concurrency Engine** 🚀
- **Purpose**: Process multiple logs simultaneously using asyncio
- **Endpoint**: `POST /api/batch`
- **Behavior**: Batch process 10 logs in ~2s instead of 20s

---

## 📁 Project Structure

```
LLMdevelopment/
├── app.py              # Main FastAPI application with Gemini integration
├── requirements.txt    # Python dependencies
├── Dockerfile         # Container configuration
└── README.md          # This file
```

### 📄 File Descriptions

#### **app.py** (8.5 KB)
The core application containing FastAPI server, Gemini API integration, and embedded UI.

**Key Sections:**
- **Lines 1-17**: Imports and Gemini API configuration
- **Lines 19-25**: Pydantic data models for request validation
- **Lines 29-45**: `/api/baseline` endpoint (direct API calls)
- **Lines 50-80**: `/api/cache` endpoint (in-memory caching)
- **Lines 85-108**: `/api/batch` endpoint (concurrent processing)
- **Lines 113-199**: Interactive HTML/CSS/JavaScript UI

#### **requirements.txt** (44 bytes)
Python package dependencies:

```
fastapi          # Web framework
uvicorn          # ASGI server
google-generativeai  # Google Gemini API client
pydantic         # Data validation
```

#### **Dockerfile** (253 bytes)
Production-ready container configuration:

```dockerfile
FROM python:3.10-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
EXPOSE 8000
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
```

---

## 🏗️ Architecture Highlights

```
┌─────────────────────────────────────────┐
│         Frontend UI (HTML/JS)           │
│  [Baseline] [Cache] [Batch] Sections    │
└────────────────────┬────────────────────┘
                     │
                     ▼
        ┌────────────────────────┐
        │   FastAPI Endpoints    │
        ├────────────────────────┤
        │ /api/baseline          │
        │ /api/cache             │
        │ /api/batch             │
        └────────────┬───────────┘
                     │
        ┌────────────┴───────────┐
        │                        │
        ▼                        ▼
   ┌────────────┐        ┌─────────────────┐
   │ Local Cache│        │ Google Gemini   │
   │ (Dict)     │        │ API             │
   └────────────┘        └─────────────────┘
```

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10+
- Google Gemini API Key ([Get one free](https://ai.google.dev/))
- pip (Python package manager)
- Docker (optional)

### Option 1: Local Development 🖥️

**Step 1: Clone the repository**
```bash
git clone https://github.com/lernwithshubham/LLMdevelopment.git
cd LLMdevelopment
```

**Step 2: Create a virtual environment**
```bash
# On Linux/Mac
python3 -m venv venv
source venv/bin/activate

# On Windows
python -m venv venv
venv\Scripts\activate
```

**Step 3: Install dependencies**
```bash
pip install -r requirements.txt
```

**Step 4: Set the API key**
```bash
# On Linux/Mac
export GEMINI_API_KEY="your-api-key-here"

# On Windows
set GEMINI_API_KEY=your-api-key-here
```

**Step 5: Run the application**
```bash
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

**Step 6: Open in browser**
```
http://localhost:8000
```

---

### Option 2: Docker Deployment 🐳

**Step 1: Build the image**
```bash
docker build -t llm-app:latest .
```

**Step 2: Run the container**
```bash
docker run -e GEMINI_API_KEY="your-api-key-here" -p 8000:8000 llm-app:latest
```

**Step 3: Open in browser**
```
http://localhost:8000
```

---

## 📚 API Endpoints

### 1. **GET /** - Interactive Dashboard
Returns the interactive HTML UI with three sections for testing.

### 2. **POST /api/baseline** - Direct API Call
```bash
curl -X POST http://localhost:8000/api/baseline \
  -H "Content-Type: application/json" \
  -d '{"log_text": "Nginx Error: 502 Bad Gateway"}'
```

### 3. **POST /api/cache** - Cached Analysis
```bash
curl -X POST http://localhost:8000/api/cache \
  -H "Content-Type: application/json" \
  -d '{"log_text": "Connection timeout"}'
```

### 4. **POST /api/batch** - Concurrent Batch Processing
```bash
curl -X POST http://localhost:8000/api/batch \
  -H "Content-Type: application/json" \
  -d '{"logs": ["Error 1", "Error 2", "Error 3"]}'
```

---

## 📧 Support

- **Documentation**: See this README
- **Issues**: [GitHub Issues](https://github.com/lernwithshubham/LLMdevelopment/issues)
- **Author**: [@lernwithshubham](https://github.com/lernwithshubham)

---

## 📄 License

This project is licensed under the MIT License.
