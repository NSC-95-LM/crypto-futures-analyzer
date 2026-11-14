from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.api.market import router as market_router
from app.binance.client import binance_client
from app.binance.websocket import ws_manager

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup actions
    await ws_manager.start()
    yield
    # Cleanup actions
    await ws_manager.stop()
    await binance_client.close()

app = FastAPI(
    title="Crypto Futures Market Analyzer API",
    description="Backend engine for Binance USDⓈ-M Futures market data, indicator calculations, and trade analysis.",
    version="1.0.0",
    lifespan=lifespan
)

# Enable CORS for local Vite development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(market_router, prefix="/api")

@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "crypto-futures-analyzer-backend",
        "version": "1.0.0"
    }
