# Intelligent Network Analysis & Optimization System

This project consists of a FastAPI Python backend serving a Deep Learning network analysis model + Ollama LLM integration, and a React + Vite frontend dashboard.

## Prerequisites

1. Python 3.8+
2. Node.js (v16+)
3. [Ollama](https://ollama.com/) installed locally with the `llama3.1:8b` model pulled (`ollama run llama3.1:8b`).

## How to Run

To start the system next time, you will need to open **two** separate terminal windows inside this `project` directory.

### 1. Start the Backend Server (Terminal 1)

Navigate to the `backend` folder, activate the virtual environment, and run the FastAPI server:

```powershell
cd backend
.\venv\Scripts\activate
$env:PYTHONPATH=".."
uvicorn backend.main:app --host 0.0.0.0 --port 8000
```
*The backend API will be running at `http://localhost:8000`*

### 2. Start the Frontend Dashboard (Terminal 2)

Navigate to the `frontend` folder and run the Vite development server:

```powershell
cd frontend
npm run dev
```
*The frontend dashboard will be accessible in your browser at `http://localhost:5173`*

---

**Note on Real-time Network Data:** The system fetches real ping, packet loss, and throughput data from your Windows PC using Python `psutil` and `subprocess` commands. Make sure you are connected to a network for this feature to work!
