const API_BASE = import.meta.env.VITE_API_URL
  ? `${import.meta.env.VITE_API_URL}/api`
  : '/api';

export async function fetchHealth() {
  const res = await fetch(`${API_BASE}/health`);
  if (!res.ok) throw new Error(`Health check failed: ${res.status}`);
  return res.json();
}

export async function fetchMarketStatus() {
  const res = await fetch(`${API_BASE}/market/status`);
  if (!res.ok) throw new Error(`Failed to fetch market status: ${res.status}`);
  return res.json();
}

export async function fetchActivePairs() {
  const res = await fetch(`${API_BASE}/market/active-pairs`);
  if (!res.ok) throw new Error(`Failed to fetch active pairs: ${res.status}`);
  return res.json();
}

export async function fetchTicker24h(symbol) {
  const url = symbol ? `${API_BASE}/market/ticker-24h?symbol=${symbol}` : `${API_BASE}/market/ticker-24h`;
  const res = await fetch(url);
  if (!res.ok) throw new Error(`Failed to fetch 24h ticker: ${res.status}`);
  return res.json();
}

export async function fetchScannerResults(minVolumeM = 25, interval = '1h', limit = 25) {
  const res = await fetch(`${API_BASE}/market/scanner?min_volume_m=${minVolumeM}&interval=${interval}&limit=${limit}`);
  if (!res.ok) throw new Error(`Failed to fetch scanner results: ${res.status}`);
  return res.json();
}

export async function fetchKlines(symbol = 'BTCUSDT', interval = '1h', limit = 500) {
  const res = await fetch(`${API_BASE}/market/klines?symbol=${symbol}&interval=${interval}&limit=${limit}`);
  if (!res.ok) throw new Error(`Failed to fetch klines: ${res.status}`);
  return res.json();
}

export async function fetchIndicators(symbol = 'BTCUSDT', interval = '1h', limit = 250) {
  const res = await fetch(`${API_BASE}/market/indicators?symbol=${symbol}&interval=${interval}&limit=${limit}`);
  if (!res.ok) throw new Error(`Failed to fetch indicators: ${res.status}`);
  return res.json();
}

export async function fetchMarketIntelligence(symbol = 'BTCUSDT', interval = '1h') {
  const res = await fetch(`${API_BASE}/market/market-intelligence?symbol=${symbol}&interval=${interval}`);
  if (!res.ok) throw new Error(`Failed to fetch market intelligence: ${res.status}`);
  return res.json();
}

export async function fetchDepth(symbol = 'BTCUSDT', limit = 50) {
  const res = await fetch(`${API_BASE}/market/depth?symbol=${symbol}&limit=${limit}`);
  if (!res.ok) throw new Error(`Failed to fetch depth: ${res.status}`);
  return res.json();
}

export async function fetchFuturesMetrics(symbol = 'BTCUSDT') {
  const res = await fetch(`${API_BASE}/market/futures-metrics?symbol=${symbol}`);
  if (!res.ok) throw new Error(`Failed to fetch futures metrics: ${res.status}`);
  return res.json();
}

export async function fetchTradingDecision(symbol = 'BTCUSDT', interval = '1h') {
  const res = await fetch(`${API_BASE}/market/decision?symbol=${symbol}&interval=${interval}`);
  if (!res.ok) throw new Error(`Failed to fetch trading decision: ${res.status}`);
  return res.json();
}

export async function fetchRiskCalculator(params) {
  const query = new URLSearchParams(params).toString();
  const res = await fetch(`${API_BASE}/market/risk-calculator?${query}`);
  if (!res.ok) throw new Error(`Failed to fetch risk calculator: ${res.status}`);
  return res.json();
}

export async function fetchCoinDCXInstruments() {
  const res = await fetch(`${API_BASE}/market/coindcx/instruments`);
  if (!res.ok) throw new Error(`Failed to fetch CoinDCX instruments: ${res.status}`);
  return res.json();
}

export async function fetchDualScanner(minVolumeM = 20, limit = 25) {
  const res = await fetch(`${API_BASE}/market/dual-scanner?min_volume_m=${minVolumeM}&limit=${limit}`);
  if (!res.ok) throw new Error(`Failed to fetch dual scanner: ${res.status}`);
  return res.json();
}

export async function fetchBacktestSimulation(symbol = 'BTCUSDT', interval = '1h', limit = 300) {
  const res = await fetch(`${API_BASE}/market/backtest?symbol=${symbol}&interval=${interval}&limit=${limit}`);
  if (!res.ok) throw new Error(`Failed to fetch backtest simulation: ${res.status}`);
  return res.json();
}
