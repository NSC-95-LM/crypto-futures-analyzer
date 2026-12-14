# Crypto Futures Analyzer

A real-time cryptocurrency futures market analyzer and trading terminal built with **FastAPI** (Python) and **React + Vite**. It streams live Binance USDⓈ-M Futures data, computes technical indicators, analyzes market structure and orderbook depth, and surfaces trade setups.

---

## Tech Stack

- **Frontend:** React, Vite, Tailwind CSS
- **Backend:** FastAPI, Uvicorn, WebSockets, `httpx`, `pandas`, `numpy`, Pydantic
- **Data Source:** Binance USDⓈ-M Futures REST & WebSocket APIs

---

## Project Structure

```text
crypto-futures-analyzer/
├── backend/
│   ├── app/
│   │   ├── api/              # FastAPI routes
│   │   ├── backtest/         # Backtesting engine
│   │   ├── binance/          # REST client & WebSocket manager
│   │   ├── coindcx/          # CoinDCX client
│   │   ├── decision/         # Trade decision engine
│   │   ├── indicators/       # Technical analysis engine
│   │   ├── market_structure/ # Market structure analysis
│   │   ├── orderbook/        # Orderbook intelligence
│   │   ├── risk/             # Risk management
│   │   └── scanner/          # Market scanner
│   ├── main.py               # FastAPI entry point
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── charts/           # Candlestick & chart components
│   │   ├── services/         # API client (api.js)
│   │   └── App.jsx
│   ├── .env.production       # Production backend URL for Vercel
│   ├── package.json
│   └── vite.config.js
└── start.bat                 # Windows one-click local launcher
```

---

## Running Locally

### Quick Start (Windows)
Double-click `start.bat` or run it from the terminal to launch both the FastAPI backend (`http://127.0.0.1:8001`) and the Vite frontend (`http://localhost:5173`).

### Manual Setup

**1. Backend**
```bash
cd backend
python -m venv ../venv
# Windows: ..\venv\Scripts\activate
# macOS/Linux: source ../venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8001
```

**2. Frontend**
```bash
cd frontend
npm install
npm run dev
```

---

## Deployment

- **Backend (Render):**
  - Root Directory: `backend`
  - Build Command: `pip install -r requirements.txt`
  - Start Command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
- **Frontend (Vercel):**
  - Root Directory: `frontend`
  - Framework Preset: `Vite`
  - Production API URL is configured in `frontend/.env.production` via `VITE_API_URL`.
