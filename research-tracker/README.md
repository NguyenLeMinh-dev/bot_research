# 🤖 AI Research Trend Tracker

> **Automated system for tracking, discovering, and analyzing scientific research trends (Sensor Perception, AI, Robotics).**

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.10+-blue.svg)
![Next.js](https://img.shields.io/badge/next.js-15-black.svg)
![Status](https://img.shields.io/badge/status-active-success.svg)

## 📖 Introduction

**Research Tracker** empowers researchers and AI engineers to save 90% of their time reading papers. The system automatically crawls arXiv, filters papers by domain (LiDAR, Radar, Camera, VLM...), and leverages LLMs (Llama 3.3) to comprehend, summarize, and evaluate the applicability of each study.

## 🚀 Key Features

### 1. 🌍 Research Discovery
*   **🕷️ Auto-Crawler**: Scan hundreds of new papers from arXiv in seconds.
*   **🎯 Smart Filtering**: Automatically detect sensor types (LiDAR, Radar, Camera) and keywords.
*   **⚡ Real-time Tracking**: Visualize data crawling progress directly on the web interface.

### 2. 🧠 AI Research Agent
*   **🔬 Deep Analysis**: Analyze papers in-depth using Llama 3.3 70B (via Groq API).
*   **📝 Comprehensive Reports**: Automatically generate reports including:
    *   Summary & Keywords
    *   Novelty Assessment
    *   Efficiency/Practicality Analysis
    *   Specific Application Suggestions
*   **🔄 Multi-Input**: Support PDF Uploads, URL inputs, or Text pasting.

### 3. 📊 Trend Dashboard
*   **🔍 Semantic Search**: Search papers by meaning/context rather than just keywords.
*   **🧩 Topic Clustering**: Group papers with similar research topics.
*   **📈 Trend Visualization**: Visualize research trends over time.

---

## 📂 Project Structure

Verified source code organization:

```mermaid
graph TD
    Root[research-tracker]
    
    subgraph Backend ["Backend (FastAPI)"]
        B_Main[main.py]
        B_App[app/]
        B_API[api/ - Endpoints]
        B_Core[core/ - Config/DB]
        B_Models[models/ - Database Models]
        B_Services[services/ - Business Logic]
        
        B_App --> B_API
        B_App --> B_Core
        B_App --> B_Models
        B_App --> B_Services
    end
    
    subgraph Frontend ["Frontend (Next.js)"]
        F_App[app/]
        F_Disc[discovery/ - Crawler UI]
        F_Anlz[analyzer/ - AI Agent UI]
        F_Trnd[trends/ - Dashboard UI]
        
        F_App --> F_Disc
        F_App --> F_Anlz
        F_App --> F_Trnd
    end

    Root --> Backend
    Root --> Frontend
```

### Directory Details
*   `backend/app/api`: API controllers (crawler.py, analyzer.py, papers.py).
*   `backend/app/services`: Core business logic (arXiv integration, Groq API adapter...).
*   `frontend/app/discovery`: UI for discovering new papers.
*   `frontend/app/analyzer`: UI for AI-powered paper analysis.

---

## 🛠️ Installation Guide

### Prerequisites
*   Python 3.10+
*   Node.js 18+
*   PostgreSQL (Local or Docker)

### Step 1: Backend Setup

```bash
cd backend

# 1. Create virtual environment
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
cp .env.example .env
# Open .env and populate:
# - DATABASE_URL (PostgreSQL connection URL)
# - GROQ_API_KEY (Get free key at console.groq.com)

# 4. Start Server
python main.py
```
Backend will start at: `http://localhost:8000`

### Step 2: Frontend Setup

```bash
cd frontend

# 1. Install dependencies
npm install

# 2. Configure environment (optional)
cp .env.example .env

# 3. Start Web App
npm run dev
```
Access Web App at: `http://localhost:3000`

---

## 📖 Usage Guide

### 1. Discover New Papers
1.  Navigate to the **Discovery** tab.
2.  Enter keywords (e.g., `VLM`, `Autonomous Driving`).
3.  Select quantity (50/100 papers) and click **Start Discovery**.
4.  The system runs in the background and displays results in real-time.

### 2. Analyze Papers (AI Agent)
1.  Click **AI Analyze** on any discovered paper.
2.  Or go to the **Analyzer** tab, paste a PDF link or upload a file.
3.  Receive a detailed analysis report (in Vietnamese/English based on prompt settings).

---

## 🤝 Contributing
This project is built for educational and research purposes. Contributions (Pull Requests, Issues) are welcome!

