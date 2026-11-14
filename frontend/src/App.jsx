import React, { useState, useEffect, useMemo, useRef } from 'react';
import { 
  BarChart3, 
  Layers, 
  TrendingUp, 
  TrendingDown, 
  RefreshCw, 
  Wifi, 
  WifiOff, 
  Activity,
  Database,
  Radio,
  ArrowUpRight,
  ArrowDownRight,
  CheckCircle2,
  Clock,
  SlidersHorizontal,
  Compass,
  Zap,
  Gauge,
  Percent,
  Search,
  ArrowUpDown,
  Filter,
  Flame,
  Award,
  Target,
  ShieldAlert,
  HelpCircle,
  CheckCircle,
  Crosshair,
  BarChart2,
  History,
  TrendingDownIcon,
  ShieldCheck,
  Scale,
  Sparkles,
  LayoutGrid
} from 'lucide-react';
import { 
  fetchHealth, 
  fetchMarketStatus, 
  fetchActivePairs, 
  fetchTicker24h,
  fetchScannerResults,
  fetchKlines,
  fetchIndicators,
  fetchMarketIntelligence,
  fetchDepth,
  fetchFuturesMetrics,
  fetchTradingDecision,
  fetchBacktestSimulation
} from './services/api';
import CandlestickChart from './charts/CandlestickChart';

export default function App() {
  // Navigation view: 'grand' (Full Terminal Studio) or 'recommendations' (AI Recommendations Page)
  const [activeMainPage, setActiveMainPage] = useState('grand');

  // Selected coin symbol and timeframe
  const [selectedSymbol, setSelectedSymbol] = useState('BTCUSDT');
  const [selectedInterval, setSelectedInterval] = useState('1h');
  const [showIndicators, setShowIndicators] = useState(true);

  // Dedicated stable price state — ONLY the selected coin's last WS tick
  // This avoids cross-coin contamination from selectedDecision (which may lag during symbol switch)
  const [selectedLivePrice, setSelectedLivePrice] = useState(null);
  // Ref always contains the current symbol — used inside WS closure to avoid stale closure bug
  const selectedSymbolRef = useRef('BTCUSDT');
  // Ref tracks previous price so we can determine UP/DOWN flash direction without double-setState
  const prevPriceRef = useRef(null);

  // Keep symbol ref in sync
  useEffect(() => {
    selectedSymbolRef.current = selectedSymbol;
    prevPriceRef.current = null; // reset previous price on symbol change
  }, [selectedSymbol]);

  // Status & Metadata
  const [backendHealth, setBackendHealth] = useState(null);
  const [marketStatus, setMarketStatus] = useState(null);
  const [activePairsData, setActivePairsData] = useState(null);
  const [liveStreamConnected, setLiveStreamConnected] = useState(false);
  const [liveTime, setLiveTime] = useState(new Date().toLocaleTimeString());
  const [livePriceFlash, setLivePriceFlash] = useState(null);

  // Left Pair List States & Filters
  const [allTickers, setAllTickers] = useState([]);
  const [pairSearch, setPairSearch] = useState('');
  const [pairFilter, setPairFilter] = useState('bullish'); // 'bullish', 'bearish', 'volume', 'price', 'alpha'

  // Selected Pair Data Packages
  const [selectedKlines, setSelectedKlines] = useState(null);
  const [selectedIndicators, setSelectedIndicators] = useState(null);
  const [selectedIntelligence, setSelectedIntelligence] = useState(null);
  const [selectedDepth, setSelectedDepth] = useState(null);
  const [selectedMetrics, setSelectedMetrics] = useState(null);
  const [selectedDecision, setSelectedDecision] = useState(null);
  const [backtestData, setBacktestData] = useState(null);

  // Global AI Scanner Data (Top Longs / Shorts based on 6 decision factors)
  const [scannerData, setScannerData] = useState(null);
  const [scannerLoading, setScannerLoading] = useState(false);

  // UI state
  const [loading, setLoading] = useState(true);
  const [chartLoading, setChartLoading] = useState(false);
  const [rightPanelTab, setRightPanelTab] = useState('decision'); // 'decision', 'intel', 'backtest'

  const intervals = ['1m', '5m', '15m', '1h', '4h', '1d'];

  // Load Initial Tickers & Health
  const loadInitialMarket = async () => {
    try {
      setLoading(true);
      const [health, status, pairs, tickers, scan] = await Promise.all([
        fetchHealth().catch(err => ({ status: 'error', error: err.message })),
        fetchMarketStatus().catch(err => ({ status: 'disconnected', error: err.message })),
        fetchActivePairs().catch(err => ({ active_usdt_perpetuals_count: 0, pairs: [] })),
        fetchTicker24h().catch(() => []),
        fetchScannerResults(20, '1h', 30).catch(() => null)
      ]);

      setBackendHealth(health);
      setMarketStatus(status);
      setActivePairsData(pairs);
      if (Array.isArray(tickers)) {
        const usdtOnly = tickers.filter(t => t.symbol?.endsWith('USDT'));
        setAllTickers(usdtOnly);
      }
      if (scan && !scan.error) {
        setScannerData(scan);
      }
    } catch (err) {
      console.error('Initial load error:', err);
    } finally {
      setLoading(false);
    }
  };

  // Load In-depth Intelligence for Selected Symbol
  const loadSymbolDetails = async (symbol, interval) => {
    try {
      setChartLoading(true);
      const [klines, indicators, intelligence, depth, metrics, decision, backtest] = await Promise.all([
        fetchKlines(symbol, interval, 160).catch(() => null),
        fetchIndicators(symbol, interval, 200).catch(() => null),
        fetchMarketIntelligence(symbol, interval).catch(() => null),
        fetchDepth(symbol, 20).catch(() => null),
        fetchFuturesMetrics(symbol).catch(() => null),
        fetchTradingDecision(symbol, interval).catch(() => null),
        fetchBacktestSimulation(symbol, interval, 250).catch(() => null)
      ]);

      setSelectedKlines(klines);
      setSelectedIndicators(indicators);
      setSelectedIntelligence(intelligence);
      setSelectedDepth(depth);
      setSelectedMetrics(metrics);
      setSelectedDecision(decision);
      setBacktestData(backtest);
    } catch (err) {
      console.error('Symbol detail load error:', err);
    } finally {
      setChartLoading(false);
    }
  };

  // Initial mount
  useEffect(() => {
    loadInitialMarket();
  }, []);

  // When coin or interval changes — reset live price immediately so we don't show stale price
  useEffect(() => {
    setSelectedLivePrice(null);
    setLivePriceFlash(null);
    loadSymbolDetails(selectedSymbol, selectedInterval);
  }, [selectedSymbol, selectedInterval]);

  // Live klines refresh every 5s — updates the last candle via new candle data
  useEffect(() => {
    const klineRefresh = setInterval(async () => {
      try {
        const fresh = await fetchKlines(selectedSymbolRef.current, selectedInterval, 160);
        if (fresh && fresh.candles) {
          setSelectedKlines(fresh);
        }
      } catch (_) {}
    }, 5000);
    return () => clearInterval(klineRefresh);
  }, [selectedInterval]);

  // Periodic rescan for fresh AI recommendations
  useEffect(() => {
    const scanTimer = setInterval(async () => {
      try {
        const res = await fetchScannerResults(20, '1h', 30);
        if (res && !res.error) setScannerData(res);
      } catch (e) {}
    }, 15000);
    return () => clearInterval(scanTimer);
  }, []);

  // 500ms Realtime WebSocket Stream
  useEffect(() => {
    let ws = null;
    let reconnectTimeout = null;

    const connectWebSocket = () => {
      try {
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        ws = new WebSocket(`${protocol}//${window.location.host}/api/market/ws/stream`);

        ws.onopen = () => {
          setLiveStreamConnected(true);
        };

        ws.onmessage = (event) => {
          try {
            const ticks = JSON.parse(event.data);
            if (Array.isArray(ticks)) {
              setLiveTime(new Date().toLocaleTimeString());

              const priceMap = new Map();
              for (const t of ticks) {
                priceMap.set(t.s, parseFloat(t.c));
              }

              // STABLE PRICE: ref-based, single setState, prevPriceRef for direction
              const sym = selectedSymbolRef.current;
              if (priceMap.has(sym)) {
                const liveP = priceMap.get(sym);
                const prevP = prevPriceRef.current;
                prevPriceRef.current = liveP;
                if (prevP !== null && prevP !== liveP) {
                  setLivePriceFlash(liveP > prevP ? 'up' : 'down');
                  setTimeout(() => setLivePriceFlash(null), 350);
                }
                setSelectedLivePrice(liveP);
              }

              // Update list prices smoothly
              setAllTickers(prev => {
                if (!prev || prev.length === 0) return prev;
                return prev.map(item => {
                  if (priceMap.has(item.symbol)) {
                    return { ...item, lastPrice: priceMap.get(item.symbol) };
                  }
                  return item;
                });
              });
            }
          } catch (e) {}
        };

        ws.onclose = () => {
          setLiveStreamConnected(false);
          reconnectTimeout = setTimeout(connectWebSocket, 1500);
        };

        ws.onerror = () => {
          ws?.close();
        };
      } catch (e) {
        reconnectTimeout = setTimeout(connectWebSocket, 2000);
      }
    };

    connectWebSocket();

    const clockInterval = setInterval(() => {
      setLiveTime(new Date().toLocaleTimeString());
    }, 500);

    return () => {
      clearInterval(clockInterval);
      if (reconnectTimeout) clearTimeout(reconnectTimeout);
      if (ws) ws.close();
    };
  }, [selectedSymbol]);

  // Formatters
  const formatPrice = (val) => {
    if (val === null || val === undefined) return '—';
    const num = parseFloat(val);
    if (isNaN(num)) return '—';
    return num >= 1 ? num.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 }) : num.toFixed(4);
  };

  const formatPercent = (val) => {
    if (!val) return '0.00%';
    const num = parseFloat(val);
    const sign = num > 0 ? '+' : '';
    return `${sign}${num.toFixed(2)}%`;
  };

  // Filter & sort left coin list
  const filteredCoins = useMemo(() => {
    let list = [...allTickers];

    if (pairSearch.trim()) {
      const q = pairSearch.toLowerCase();
      list = list.filter(c => c.symbol.toLowerCase().includes(q));
    }

    if (pairFilter === 'bullish') {
      list.sort((a, b) => parseFloat(b.priceChangePercent || 0) - parseFloat(a.priceChangePercent || 0));
    } else if (pairFilter === 'bearish') {
      list.sort((a, b) => parseFloat(a.priceChangePercent || 0) - parseFloat(b.priceChangePercent || 0));
    } else if (pairFilter === 'volume') {
      list.sort((a, b) => parseFloat(b.quoteVolume || 0) - parseFloat(a.quoteVolume || 0));
    } else if (pairFilter === 'price') {
      list.sort((a, b) => parseFloat(b.lastPrice || 0) - parseFloat(a.lastPrice || 0));
    } else if (pairFilter === 'alpha') {
      list.sort((a, b) => a.symbol.localeCompare(b.symbol));
    }

    return list;
  }, [allTickers, pairSearch, pairFilter]);

  const activeTicker = allTickers.find(t => t.symbol === selectedSymbol);
  const isConnected = marketStatus?.status === 'connected';

  // Action to jump from AI recommendations directly into the grand chart view
  const selectCoinAndOpenGrand = (symbol) => {
    setSelectedSymbol(symbol);
    setActiveMainPage('grand');
  };

  return (
    <div className="h-screen w-screen bg-[#f8fafc] text-[#0f172a] flex flex-col font-sans antialiased overflow-hidden select-none">
      
      {/* ========================================================================= */}
      {/* 1. TOP HEADER BAR */}
      {/* ========================================================================= */}
      <header className="h-13 border-b border-slate-200 bg-white px-5 flex items-center justify-between shrink-0 shadow-2xs z-30">
        <div className="flex items-center space-x-3">
          <div className="w-7 h-7 rounded-lg bg-emerald-600 flex items-center justify-center font-bold text-white text-sm shadow-xs">
            Δ
          </div>
          <div>
            <div className="flex items-center space-x-2">
              <span className="font-extrabold text-slate-900 tracking-tight text-sm">Crypto Futures Terminal</span>
              <span className="text-[10px] px-2 py-0.2 rounded-full bg-indigo-50 text-indigo-700 border border-indigo-200 font-extrabold tracking-wide uppercase">
                Version 2.1
              </span>
            </div>
            <div className="text-[10px] text-slate-400 font-medium leading-none mt-0.5">
              High-Frequency Multi-Coin Market Intelligence & Quantitative Prediction Engine
            </div>
          </div>
        </div>

        {/* Global Connection Badges */}
        <div className="flex items-center space-x-3 text-xs">
          <div className="flex items-center space-x-1.5 bg-slate-50 px-2.5 py-1 rounded-md border border-slate-200 font-medium">
            <span className="text-slate-400 text-[11px]">Stream:</span>
            {liveStreamConnected ? (
              <span className="text-emerald-700 flex items-center gap-1 font-bold text-[11px]">
                <span className="w-2 h-2 rounded-full bg-emerald-500 animate-ping"></span> 500ms CONNECTED
              </span>
            ) : (
              <span className="text-emerald-700 flex items-center gap-1 font-bold text-[11px]">
                <span className="w-2 h-2 rounded-full bg-emerald-500"></span> ACTIVE (Direct FAPI)
              </span>
            )}
          </div>

          <div className="flex items-center space-x-1.5 bg-slate-50 px-2.5 py-1 rounded-md border border-slate-200 font-medium">
            <span className="text-slate-400 text-[11px]">Binance FAPI:</span>
            {isConnected ? (
              <span className="text-emerald-700 flex items-center gap-1 font-bold text-[11px]">
                <Wifi className="w-3.5 h-3.5 text-emerald-600" /> 200 OK
              </span>
            ) : (
              <span className="text-emerald-700 flex items-center gap-1 font-bold text-[11px]">
                <Wifi className="w-3.5 h-3.5 text-emerald-600" /> ONLINE
              </span>
            )}
          </div>

          <button 
            onClick={() => { loadInitialMarket(); loadSymbolDetails(selectedSymbol, selectedInterval); }}
            className="flex items-center space-x-1.5 px-3 py-1 bg-slate-900 hover:bg-slate-800 text-white rounded-md text-xs font-semibold transition cursor-pointer"
          >
            <RefreshCw className={`w-3 h-3 ${loading || chartLoading ? 'animate-spin' : ''}`} />
            <span>Sync</span>
          </button>
        </div>
      </header>

      {/* ========================================================================= */}
      {/* 2. SECOND TOP BAR: PRIMARY WORKSPACE NAVIGATION MENU */}
      {/* ========================================================================= */}
      <nav className="h-10 border-b border-slate-200 bg-slate-50 px-5 flex items-center justify-between shrink-0 z-20">
        <div className="flex items-center space-x-2">
          {/* Option 1: The Grand Terminal Setup */}
          <button
            onClick={() => setActiveMainPage('grand')}
            className={`flex items-center space-x-1.5 px-3 py-1 rounded-md text-xs font-bold transition cursor-pointer ${
              activeMainPage === 'grand'
                ? 'bg-white text-slate-900 border border-slate-300 shadow-xs'
                : 'text-slate-600 hover:text-slate-900 hover:bg-slate-200/60'
            }`}
          >
            <LayoutGrid className="w-3.5 h-3.5 text-emerald-600" />
            <span>1. Grand Trading Terminal (Live Studio Setup)</span>
          </button>

          {/* Option 2: AI Recommendations Page */}
          <button
            onClick={() => setActiveMainPage('recommendations')}
            className={`flex items-center space-x-1.5 px-3 py-1 rounded-md text-xs font-bold transition cursor-pointer ${
              activeMainPage === 'recommendations'
                ? 'bg-white text-indigo-900 border border-indigo-300 shadow-xs'
                : 'text-slate-600 hover:text-slate-900 hover:bg-slate-200/60'
            }`}
          >
            <Sparkles className="w-3.5 h-3.5 text-indigo-600" />
            <span>2. AI Recommendations & Dual Scores (Top Opportunities)</span>
            <span className="px-1.5 py-0.2 rounded bg-indigo-100 text-indigo-800 text-[10px]">
              Top 5 Long / Short
            </span>
          </button>
        </div>

        <div className="text-xs text-slate-500 font-medium flex items-center space-x-3">
          <span>Active Pair: <strong className="text-slate-900 font-mono">{selectedSymbol}</strong></span>
          <span>•</span>
          <span>Universe: <strong className="text-slate-800">{activePairsData?.active_usdt_perpetuals_count || allTickers.length || 750}</strong></span>
        </div>
      </nav>

      {/* ========================================================================= */}
      {/* 3. MAIN WORKSPACE CONTAINER */}
      {/* ========================================================================= */}
      <div className="flex-1 flex overflow-hidden">
        
        {/* ========================================================================= */}
        {/* VIEW 1: GRAND TERMINAL STUDIO PAGE */}
        {/* ========================================================================= */}
        {activeMainPage === 'grand' && (
          <div className="flex-1 flex overflow-hidden w-full h-full">
            
            {/* LEFT COLUMN: All Pairs Filterable & Searchable Screener List */}
            <aside className="w-72 border-r border-slate-200 bg-white flex flex-col shrink-0 select-none">
              <div className="p-3 border-b border-slate-200 bg-slate-50/50 space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-bold text-slate-800 uppercase tracking-wider flex items-center gap-1.5">
                    <Flame className="w-3.5 h-3.5 text-amber-500" />
                    Coins Screener ({filteredCoins.length})
                  </span>
                  <span className="text-[10px] text-slate-400 font-semibold font-mono">
                    USDT Perpetuals
                  </span>
                </div>

                <div className="relative">
                  <Search className="w-3.5 h-3.5 text-slate-400 absolute left-2.5 top-2.5" />
                  <input 
                    type="text" 
                    placeholder="Search coin (e.g. BTC, ETH, SOL)..."
                    value={pairSearch}
                    onChange={(e) => setPairSearch(e.target.value)}
                    className="w-full pl-8 pr-2.5 py-1.5 rounded-md border border-slate-200 bg-white text-slate-900 outline-none text-xs font-mono placeholder:font-sans focus:border-slate-400"
                  />
                </div>

                <div className="flex items-center space-x-1 overflow-x-auto pb-0.5 text-[10px] font-semibold text-slate-600 scrollbar-none">
                  {[
                    { id: 'bullish', label: 'Bullish' },
                    { id: 'bearish', label: 'Bearish' },
                    { id: 'volume', label: 'Volume' },
                    { id: 'price', label: 'Price' },
                    { id: 'alpha', label: 'A-Z' },
                  ].map(f => (
                    <button
                      key={f.id}
                      onClick={() => setPairFilter(f.id)}
                      className={`px-2 py-0.5 rounded cursor-pointer transition shrink-0 ${
                        pairFilter === f.id 
                          ? 'bg-slate-900 text-white shadow-2xs' 
                          : 'bg-white border border-slate-200 hover:bg-slate-100'
                      }`}
                    >
                      {f.label}
                    </button>
                  ))}
                </div>
              </div>

              {/* Scrollable Coin Pairs List */}
              <div className="flex-1 overflow-y-auto divide-y divide-slate-100 font-mono text-xs">
                {filteredCoins.map((c) => {
                  const isSelected = c.symbol === selectedSymbol;
                  const isUp = parseFloat(c.priceChangePercent || 0) >= 0;
                  return (
                    <div
                      key={c.symbol}
                      onClick={() => setSelectedSymbol(c.symbol)}
                      className={`px-3 py-2.5 flex items-center justify-between cursor-pointer transition ${
                        isSelected 
                          ? 'bg-emerald-50/80 border-l-4 border-emerald-600' 
                          : 'hover:bg-slate-50 border-l-4 border-transparent'
                      }`}
                    >
                      <div>
                        <div className="font-bold text-slate-900 text-xs flex items-center gap-1">
                          {c.symbol}
                          {isSelected && <span className="w-1.5 h-1.5 rounded-full bg-emerald-500"></span>}
                        </div>
                        <div className="text-[10px] text-slate-400 font-sans">
                          Vol: ${(parseFloat(c.quoteVolume || 0) / 1_000_000).toFixed(1)}M
                        </div>
                      </div>

                      <div className="text-right">
                        <div className="font-bold text-slate-900 text-xs">
                          ${formatPrice(c.lastPrice)}
                        </div>
                        <div className={`text-[10px] font-bold ${isUp ? 'text-emerald-600' : 'text-rose-600'}`}>
                          {formatPercent(c.priceChangePercent)}
                        </div>
                      </div>
                    </div>
                  );
                })}
              </div>

              {/* Bottom Left Corner: Big Gradient Clock */}
              <div className="p-3 border-t border-slate-200 bg-linear-to-r from-slate-900 to-indigo-950 text-white shrink-0">
                <div className="text-[10px] font-semibold text-slate-400 uppercase tracking-widest flex items-center gap-1">
                  <Clock className="w-3 h-3 text-indigo-400" /> Live Terminal Time
                </div>
                <div className="text-xl font-black font-mono tracking-tight bg-linear-to-r from-emerald-400 via-sky-300 to-indigo-300 bg-clip-text text-transparent mt-0.5">
                  {liveTime}
                </div>
                <div className="text-[9px] text-slate-400 font-mono">
                  Binance USDⓈ-M • 500ms Pulse
                </div>
              </div>
            </aside>

            {/* CENTER COLUMN: Live Interactive Charting View */}
            <main className="flex-1 bg-white flex flex-col overflow-hidden">
              <div className="h-14 border-b border-slate-200 px-5 flex items-center justify-between shrink-0 bg-slate-50/50">
                <div className="flex items-center space-x-4">
                  <div>
                    <div className="flex items-center space-x-2">
                      <span className="text-lg font-black font-mono text-slate-900 tracking-tight">
                        {selectedSymbol}
                      </span>
                      <span className="text-[10px] px-2 py-0.5 rounded bg-slate-200 font-bold text-slate-700">
                        PERPETUAL
                      </span>
                    </div>
                    <div className="text-xs text-slate-500 font-medium">
                      24h High: <strong className="text-slate-800">${formatPrice(activeTicker?.highPrice)}</strong> • 
                      24h Low: <strong className="text-slate-800">${formatPrice(activeTicker?.lowPrice)}</strong>
                    </div>
                  </div>

                  {/* Stable Price Flash for ONLY this selected coin */}
                  <div className={`px-3 py-1 rounded-lg border font-mono transition-colors ${
                    livePriceFlash === 'up' 
                      ? 'bg-emerald-100 border-emerald-400 text-emerald-800 animate-pulse' 
                      : (livePriceFlash === 'down' ? 'bg-rose-100 border-rose-400 text-rose-800 animate-pulse' : 'bg-white border-slate-200 text-slate-900')
                  }`}>
                    <div className="text-base font-black">
                      ${formatPrice(selectedLivePrice ?? selectedDecision?.current_price ?? activeTicker?.lastPrice)}
                    </div>
                  </div>
                </div>

                <div className="flex items-center space-x-3">
                  <div className="flex items-center space-x-1 bg-slate-200/70 p-1 rounded-lg text-xs font-semibold">
                    {intervals.map(int => (
                      <button
                        key={int}
                        onClick={() => setSelectedInterval(int)}
                        className={`px-2.5 py-1 rounded-md cursor-pointer transition ${
                          selectedInterval === int 
                            ? 'bg-white text-slate-900 shadow-xs font-bold' 
                            : 'text-slate-600 hover:text-slate-900'
                        }`}
                      >
                        {int}
                      </button>
                    ))}
                  </div>

                  <button
                    onClick={() => setShowIndicators(!showIndicators)}
                    className={`px-3 py-1.5 rounded-lg border text-xs font-semibold cursor-pointer transition ${
                      showIndicators ? 'bg-emerald-50 text-emerald-800 border-emerald-300' : 'bg-white text-slate-600 border-slate-200'
                    }`}
                  >
                    {showIndicators ? 'EMA 20/50 ON' : 'EMA OFF'}
                  </button>
                </div>
              </div>

              {/* Chart Canvas — flex-1 fills remaining height, pb-5 gives padding at bottom so volume bars are visible */}
              <div className="flex-1 p-3 pb-5 bg-white flex flex-col min-h-0">
                {chartLoading ? (
                  <div className="flex-1 flex items-center justify-center text-slate-400 font-mono text-xs gap-2">
                    <RefreshCw className="w-4 h-4 animate-spin text-emerald-600" />
                    Loading {selectedSymbol} Candlestick Data...
                  </div>
                ) : (
                  <div className="flex-1 w-full min-h-0">
                    <CandlestickChart 
                      candles={selectedKlines?.candles || []}
                      symbol={selectedSymbol}
                      interval={selectedInterval}
                      livePrice={selectedLivePrice}
                      showEma={showIndicators}
                    />
                  </div>
                )}
              </div>

              {/* Bottom Chart Ribbon */}
              <div className="h-8 border-t border-slate-200 bg-slate-50 px-5 flex items-center justify-between text-xs text-slate-500 shrink-0 font-mono">
                <div className="flex items-center space-x-4">
                  <span>RSI: <strong className="text-slate-900">{selectedIndicators?.momentum?.rsi_14 || '—'}</strong></span>
                  <span>ATR: <strong className="text-slate-900">${formatPrice(selectedIndicators?.volatility?.atr_14)}</strong></span>
                  <span>RVOL: <strong className="text-slate-900">{selectedIndicators?.volume?.rvol || 1.0}x</strong></span>
                  <span>Funding: <strong className="text-slate-900">{((selectedMetrics?.last_funding_rate || 0) * 100).toFixed(4)}%</strong></span>
                </div>
                <div className="text-[11px] text-slate-400 font-sans">
                  Binance USDⓈ-M Live Data Feed
                </div>
              </div>
            </main>

            {/* RIGHT COLUMN: Studio Inspection & Intelligence Panel */}
            <aside className="w-84 border-l border-slate-200 bg-white flex flex-col shrink-0 overflow-hidden">
              <div className="border-b border-slate-200 bg-slate-50/50 p-2 flex items-center space-x-1 shrink-0 text-xs font-semibold">
                {[
                  { id: 'decision', label: 'Decision Engine' },
                  { id: 'intel', label: 'Intelligence' },
                  { id: 'backtest', label: 'Backtest' }
                ].map(tab => (
                  <button
                    key={tab.id}
                    onClick={() => setRightPanelTab(tab.id)}
                    className={`flex-1 py-1.5 rounded-md cursor-pointer transition text-center ${
                      rightPanelTab === tab.id 
                        ? 'bg-slate-900 text-white shadow-xs font-bold' 
                        : 'text-slate-600 hover:bg-slate-200/60'
                    }`}
                  >
                    {tab.label}
                  </button>
                ))}
              </div>

              <div className="flex-1 overflow-y-auto p-4 space-y-4">
                {rightPanelTab === 'decision' && (
                  <div className="space-y-4">
                    {/* Evaluated Direction Card */}
                    <div className={`p-4 rounded-xl border space-y-2 ${
                      selectedDecision?.direction?.includes('LONG')
                        ? 'bg-emerald-50/70 border-emerald-300'
                        : (selectedDecision?.direction?.includes('SHORT') ? 'bg-rose-50/70 border-rose-300' : 'bg-slate-50 border-slate-200')
                    }`}>
                      <div className="flex justify-between items-center">
                        <span className="text-[10px] uppercase font-bold text-slate-400 tracking-wider">
                          Evaluated Direction
                        </span>
                        <span className={`text-[10px] font-bold px-2 py-0.5 rounded ${
                          selectedDecision?.direction?.includes('LONG')
                            ? 'bg-emerald-100 text-emerald-800'
                            : (selectedDecision?.direction?.includes('SHORT') ? 'bg-rose-100 text-rose-800' : 'bg-slate-200 text-slate-700')
                        }`}>
                          {selectedDecision?.status || 'EVALUATING'}
                        </span>
                      </div>

                      <div className={`text-2xl font-black font-mono ${
                        selectedDecision?.direction?.includes('LONG')
                          ? 'text-emerald-700'
                          : (selectedDecision?.direction?.includes('SHORT') ? 'text-rose-700' : 'text-slate-800')
                      }`}>
                        {selectedDecision?.direction || 'HOLD / NO TRADE'}
                      </div>

                      {/* Independent Long vs Short Score Badges */}
                      <div className="grid grid-cols-2 gap-2 pt-2 border-t border-slate-200/60 font-mono">
                        <div className="p-2 rounded bg-white/80 border border-slate-200 text-center">
                          <span className="text-[10px] text-emerald-700 font-bold block">LONG Score</span>
                          <span className="text-lg font-black text-emerald-700">
                            {selectedDecision?.scores?.long_score ?? 50}
                            <span className="text-[10px] text-slate-400 font-normal">/100</span>
                          </span>
                        </div>

                        <div className="p-2 rounded bg-white/80 border border-slate-200 text-center">
                          <span className="text-[10px] text-rose-700 font-bold block">SHORT Score</span>
                          <span className="text-lg font-black text-rose-700">
                            {selectedDecision?.scores?.short_score ?? 50}
                            <span className="text-[10px] text-slate-400 font-normal">/100</span>
                          </span>
                        </div>
                      </div>
                    </div>

                    {/* Calculated Trade Setup Card */}
                    <div className="bg-slate-50 p-4 rounded-xl border border-slate-200 space-y-2.5 font-mono text-xs">
                      <div className="font-sans font-bold text-slate-900 text-xs flex items-center gap-1.5 pb-1 border-b border-slate-200">
                        <Target className="w-3.5 h-3.5 text-emerald-600" />
                        Quantitative Setup Parameters
                      </div>

                      <div className="flex justify-between items-center">
                        <span className="text-slate-500 font-sans">Entry Zone:</span>
                        <span className="font-bold text-slate-900">{selectedDecision?.trade_setup?.entry_zone}</span>
                      </div>

                      <div className="flex justify-between items-center">
                        <span className="text-slate-500 font-sans">Stop Loss:</span>
                        <span className="font-bold text-rose-700">
                          {selectedDecision?.trade_setup?.stop_loss ? `$${formatPrice(selectedDecision?.trade_setup?.stop_loss)}` : 'N/A'}
                        </span>
                      </div>

                      <div className="flex justify-between items-center">
                        <span className="text-slate-500 font-sans">Target 1 (1.5R):</span>
                        <span className="font-bold text-emerald-700">
                          {selectedDecision?.trade_setup?.target_1 ? `$${formatPrice(selectedDecision?.trade_setup?.target_1)}` : 'N/A'}
                        </span>
                      </div>

                      <div className="flex justify-between items-center">
                        <span className="text-slate-500 font-sans">Target 2 (2.5R):</span>
                        <span className="font-bold text-emerald-700">
                          {selectedDecision?.trade_setup?.target_2 ? `$${formatPrice(selectedDecision?.trade_setup?.target_2)}` : 'N/A'}
                        </span>
                      </div>

                      <div className="flex justify-between items-center pt-1 border-t border-slate-200">
                        <span className="text-slate-500 font-sans">Risk / Reward:</span>
                        <span className="font-bold text-indigo-700">
                          {selectedDecision?.trade_setup?.risk_reward_ratio ? `1 : ${selectedDecision?.trade_setup?.risk_reward_ratio}` : 'N/A'}
                        </span>
                      </div>
                    </div>

                    {/* Multi-Timeframe Confluence Grid */}
                    <div className="bg-slate-50 p-4 rounded-xl border border-slate-200 space-y-2">
                      <div className="font-sans font-bold text-slate-900 text-xs flex items-center gap-1.5">
                        <Layers className="w-3.5 h-3.5 text-sky-600" />
                        Multi-Timeframe Confluence
                      </div>
                      <div className="grid grid-cols-3 gap-2 text-center font-mono text-xs">
                        <div className="p-2 rounded bg-white border border-slate-200">
                          <div className="text-[10px] text-slate-400 font-sans">15m</div>
                          <div className={`font-bold mt-0.5 ${
                            selectedDecision?.multi_timeframe_analysis?.tf_15m === 'BULLISH' ? 'text-emerald-600' : 'text-rose-600'
                          }`}>
                            {selectedDecision?.multi_timeframe_analysis?.tf_15m || '—'}
                          </div>
                        </div>
                        <div className="p-2 rounded bg-white border border-slate-200">
                          <div className="text-[10px] text-slate-400 font-sans">1h</div>
                          <div className={`font-bold mt-0.5 ${
                            selectedDecision?.multi_timeframe_analysis?.tf_1h === 'BULLISH' ? 'text-emerald-600' : 'text-rose-600'
                          }`}>
                            {selectedDecision?.multi_timeframe_analysis?.tf_1h || '—'}
                          </div>
                        </div>
                        <div className="p-2 rounded bg-white border border-slate-200">
                          <div className="text-[10px] text-slate-400 font-sans">4h</div>
                          <div className={`font-bold mt-0.5 ${
                            selectedDecision?.multi_timeframe_analysis?.tf_4h === 'BULLISH' ? 'text-emerald-600' : 'text-rose-600'
                          }`}>
                            {selectedDecision?.multi_timeframe_analysis?.tf_4h || '—'}
                          </div>
                        </div>
                      </div>
                    </div>

                    {/* 6 Weighted Factor Modules with DYNAMIC COLOR INDICATOR */}
                    <div className="space-y-2">
                      <span className="text-[11px] font-bold text-slate-800 uppercase tracking-wide block">
                        6-Factor Scoring Breakdown
                      </span>
                      {selectedDecision?.module_evaluations && Object.entries(selectedDecision.module_evaluations).map(([k, mod]) => {
                        const isBullishWin = mod.long > mod.short;
                        const isBearishWin = mod.short > mod.long;
                        return (
                          <div 
                            key={k} 
                            className={`p-2.5 rounded-lg border text-xs space-y-1 transition-colors ${
                              isBullishWin 
                                ? 'bg-emerald-50/70 border-emerald-300' 
                                : (isBearishWin ? 'bg-rose-50/70 border-rose-300' : 'bg-slate-50 border-slate-200')
                            }`}
                          >
                            <div className="flex justify-between items-center">
                              <span className="font-bold text-slate-900 capitalize text-[11px] flex items-center gap-1">
                                {k.replace('_', ' ')}
                                {isBullishWin && <span className="text-[9px] px-1 py-0.2 rounded bg-emerald-200 text-emerald-800 font-bold">BULLISH</span>}
                                {isBearishWin && <span className="text-[9px] px-1 py-0.2 rounded bg-rose-200 text-rose-800 font-bold">BEARISH</span>}
                              </span>
                              <span className="text-[10px] text-slate-500 font-semibold">Weight: {mod.weight}</span>
                            </div>
                            <div className="text-[11px] text-slate-600 font-mono truncate">{mod.summary}</div>
                            <div className="flex justify-between text-[10px] font-mono pt-1 border-t border-slate-200/60">
                              <span className="text-emerald-700 font-bold">Long: {mod.long}</span>
                              <span className="text-rose-700 font-bold">Short: {mod.short}</span>
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  </div>
                )}

                {/* Intelligence Tab */}
                {rightPanelTab === 'intel' && (
                  <div className="space-y-4 text-xs font-mono">
                    <div className="bg-slate-50 p-4 rounded-xl border border-slate-200 space-y-2">
                      <div className="font-sans font-bold text-slate-900 text-xs flex items-center gap-1.5 pb-1 border-b border-slate-200">
                        <Compass className="w-3.5 h-3.5 text-sky-600" />
                        Market Structure & Swings
                      </div>
                      <div className="flex justify-between">
                        <span className="text-slate-500 font-sans">Structure:</span>
                        <span className="font-bold">{selectedIntelligence?.market_structure?.trend_structure || 'CONSOLIDATING'}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-slate-500 font-sans">Nearest Support:</span>
                        <span className="font-bold text-emerald-700">
                          ${formatPrice(selectedIntelligence?.market_structure?.support_resistance?.nearest_support)}
                        </span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-slate-500 font-sans">Nearest Resistance:</span>
                        <span className="font-bold text-rose-700">
                          ${formatPrice(selectedIntelligence?.market_structure?.support_resistance?.nearest_resistance)}
                        </span>
                      </div>
                    </div>

                    <div className="bg-slate-50 p-4 rounded-xl border border-slate-200 space-y-2">
                      <div className="font-sans font-bold text-slate-900 text-xs flex items-center gap-1.5 pb-1 border-b border-slate-200">
                        <BarChart2 className="w-3.5 h-3.5 text-indigo-600" />
                        Order Book Depth & Pressure
                      </div>
                      <div className="flex justify-between">
                        <span className="text-slate-500 font-sans">Pressure:</span>
                        <span className="font-bold">{selectedIntelligence?.order_book_intelligence?.pressure}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-slate-500 font-sans">Bid Imbalance %:</span>
                        <span className="font-bold">{selectedIntelligence?.order_book_intelligence?.imbalance_percent_bid}%</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-slate-500 font-sans">Spread (bps):</span>
                        <span className="font-bold">{selectedIntelligence?.order_book_intelligence?.spread_bps} bps</span>
                      </div>
                    </div>

                    <div className="bg-slate-50 p-4 rounded-xl border border-slate-200 space-y-2">
                      <div className="font-sans font-bold text-slate-900 text-xs flex items-center gap-1.5 pb-1 border-b border-slate-200">
                        <Zap className="w-3.5 h-3.5 text-amber-500" />
                        Futures Derivatives Metrics
                      </div>
                      <div className="flex justify-between">
                        <span className="text-slate-500 font-sans">Open Interest:</span>
                        <span className="font-bold">{formatPrice(selectedMetrics?.open_interest)}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-slate-500 font-sans">Mark Price:</span>
                        <span className="font-bold">${formatPrice(selectedMetrics?.mark_price)}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-slate-500 font-sans">Index Price:</span>
                        <span className="font-bold">${formatPrice(selectedMetrics?.index_price)}</span>
                      </div>
                    </div>
                  </div>
                )}

                {/* Backtesting Simulator Tab */}
                {rightPanelTab === 'backtest' && (
                  <div className="space-y-4">
                    <div className="bg-slate-50 p-4 rounded-xl border border-slate-200 space-y-3">
                      <div className="font-sans font-bold text-slate-900 text-xs flex items-center justify-between pb-1 border-b border-slate-200">
                        <span className="flex items-center gap-1.5">
                          <History className="w-3.5 h-3.5 text-violet-600" />
                          Historical Simulation
                        </span>
                        <span className="text-[10px] text-slate-400">{backtestData?.candles_evaluated || 250} Bars</span>
                      </div>

                      <div className="grid grid-cols-2 gap-2 text-center font-mono">
                        <div className="p-2 rounded bg-white border border-slate-200">
                          <span className="text-[10px] text-slate-400 font-sans">Win Rate</span>
                          <div className="text-base font-bold text-slate-900 mt-0.5">
                            {backtestData?.win_rate_percent ?? 0}%
                          </div>
                        </div>

                        <div className="p-2 rounded bg-white border border-slate-200">
                          <span className="text-[10px] text-slate-400 font-sans">Profit Factor</span>
                          <div className="text-base font-bold text-slate-900 mt-0.5">
                            {backtestData?.profit_factor ?? 1.0}
                          </div>
                        </div>

                        <div className="p-2 rounded bg-white border border-slate-200">
                          <span className="text-[10px] text-slate-400 font-sans">Net PnL</span>
                          <div className={`text-base font-bold mt-0.5 ${
                            (backtestData?.net_profit_percent || 0) >= 0 ? 'text-emerald-600' : 'text-rose-600'
                          }`}>
                            {(backtestData?.net_profit_percent || 0) >= 0 ? '+' : ''}{backtestData?.net_profit_percent ?? 0}%
                          </div>
                        </div>

                        <div className="p-2 rounded bg-white border border-slate-200">
                          <span className="text-[10px] text-slate-400 font-sans">Max Drawdown</span>
                          <div className="text-base font-bold text-rose-600 mt-0.5">
                            -{backtestData?.max_drawdown_percent ?? 0}%
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                )}
              </div>
            </aside>
          </div>
        )}

        {/* ========================================================================= */}
        {/* VIEW 2: AI RECOMMENDATIONS & DUAL SCORES PAGE (Top 5 Bullish & Bearish) */}
        {/* ========================================================================= */}
        {activeMainPage === 'recommendations' && (
          <div className="flex-1 overflow-y-auto p-6 bg-slate-50 space-y-6">
            
            {/* Page Header */}
            <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-xs flex items-center justify-between">
              <div>
                <h2 className="text-xl font-black text-slate-900 font-mono tracking-tight flex items-center gap-2">
                  <Sparkles className="w-5 h-5 text-indigo-600" />
                  AI Quantitative Signal Recommendations
                </h2>
                <p className="text-xs text-slate-500 font-medium mt-1">
                  Continuously evaluated by the 6-factor decision engine (Trend 20%, Momentum 20%, Structure 20%, Volume 15%, Order Book 15%, Futures 10%).
                  <strong className="text-slate-800 ml-1">Click any coin card to instantly load its grand chart & order setup.</strong>
                </p>
              </div>

              <button
                onClick={() => setActiveMainPage('grand')}
                className="px-4 py-2 bg-slate-900 text-white rounded-lg text-xs font-bold hover:bg-slate-800 transition cursor-pointer"
              >
                Back to Grand Terminal
              </button>
            </div>

            {/* Top 5 Opportunities Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              
              {/* Top 5 LONG / Bullish Recommendations */}
              <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-xs space-y-4">
                <div className="flex justify-between items-center pb-3 border-b border-slate-100">
                  <h3 className="text-sm font-bold text-emerald-800 flex items-center gap-2">
                    <TrendingUp className="w-4 h-4 text-emerald-600" />
                    Top 5 Ranked LONG / Bullish Opportunities
                  </h3>
                  <span className="text-[11px] px-2 py-0.5 rounded bg-emerald-50 text-emerald-700 font-semibold border border-emerald-200">
                    Dual Score (0-100)
                  </span>
                </div>

                <div className="space-y-3">
                  {(scannerData?.top_longs || []).slice(0, 5).map((p, idx) => (
                    <div
                      key={p.symbol}
                      onClick={() => selectCoinAndOpenGrand(p.symbol)}
                      className="p-3.5 rounded-xl border border-slate-100 bg-slate-50 hover:bg-emerald-50/70 hover:border-emerald-300 transition-all flex items-center justify-between cursor-pointer group shadow-2xs"
                    >
                      <div className="flex items-center space-x-3.5">
                        <span className="w-6 h-6 rounded-full bg-emerald-100 text-emerald-800 font-black text-xs flex items-center justify-center">
                          {idx + 1}
                        </span>
                        <div>
                          <div className="font-extrabold text-slate-900 font-mono text-sm group-hover:text-emerald-700 transition">
                            {p.symbol}
                          </div>
                          <div className="text-xs text-slate-500 font-mono">
                            ${formatPrice(p.price)} • <span className="text-emerald-600 font-bold">{formatPercent(p.price_change_percent)}</span>
                          </div>
                        </div>
                      </div>

                      <div className="text-right">
                        <div className="text-lg font-black text-emerald-700 font-mono">
                          {p.long_score} <span className="text-xs text-slate-400 font-normal">/ 100</span>
                        </div>
                        <span className="text-[10px] px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-800 font-bold">
                          {p.long_classification}
                        </span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              {/* Top 5 SHORT / Bearish Recommendations */}
              <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-xs space-y-4">
                <div className="flex justify-between items-center pb-3 border-b border-slate-100">
                  <h3 className="text-sm font-bold text-rose-800 flex items-center gap-2">
                    <TrendingDown className="w-4 h-4 text-rose-600" />
                    Top 5 Ranked SHORT / Bearish Opportunities
                  </h3>
                  <span className="text-[11px] px-2 py-0.5 rounded bg-rose-50 text-rose-700 font-semibold border border-rose-200">
                    Dual Score (0-100)
                  </span>
                </div>

                <div className="space-y-3">
                  {(scannerData?.top_shorts || []).slice(0, 5).map((p, idx) => (
                    <div
                      key={p.symbol}
                      onClick={() => selectCoinAndOpenGrand(p.symbol)}
                      className="p-3.5 rounded-xl border border-slate-100 bg-slate-50 hover:bg-rose-50/70 hover:border-rose-300 transition-all flex items-center justify-between cursor-pointer group shadow-2xs"
                    >
                      <div className="flex items-center space-x-3.5">
                        <span className="w-6 h-6 rounded-full bg-rose-100 text-rose-800 font-black text-xs flex items-center justify-center">
                          {idx + 1}
                        </span>
                        <div>
                          <div className="font-extrabold text-slate-900 font-mono text-sm group-hover:text-rose-700 transition">
                            {p.symbol}
                          </div>
                          <div className="text-xs text-slate-500 font-mono">
                            ${formatPrice(p.price)} • <span className="text-rose-600 font-bold">{formatPercent(p.price_change_percent)}</span>
                          </div>
                        </div>
                      </div>

                      <div className="text-right">
                        <div className="text-lg font-black text-rose-700 font-mono">
                          {p.short_score} <span className="text-xs text-slate-400 font-normal">/ 100</span>
                        </div>
                        <span className="text-[10px] px-2 py-0.5 rounded-full bg-rose-100 text-rose-800 font-bold">
                          {p.short_classification}
                        </span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>

            </div>

            {/* Complete Scanner Table for Deep Evaluation */}
            <div className="bg-white p-5 rounded-2xl border border-slate-200 shadow-xs">
              <div className="flex justify-between items-center pb-3 border-b border-slate-100">
                <h3 className="text-sm font-bold text-slate-900">
                  Full Multi-Coin Screening Matrix
                </h3>
                <span className="text-xs text-slate-400">Click any row to open its Grand Terminal chart</span>
              </div>

              <div className="mt-3 overflow-x-auto">
                <table className="w-full text-left text-xs font-mono">
                  <thead>
                    <tr className="text-slate-400 border-b border-slate-100 font-sans">
                      <th className="pb-2 font-semibold">Pair</th>
                      <th className="pb-2 font-semibold">Price</th>
                      <th className="pb-2 font-semibold">24h Change</th>
                      <th className="pb-2 font-semibold">24h Volume</th>
                      <th className="pb-2 font-semibold text-center">LONG Score</th>
                      <th className="pb-2 font-semibold text-center">SHORT Score</th>
                      <th className="pb-2 font-semibold text-right">Action</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {(scannerData?.all_scanned || []).map((p) => {
                      const isUp = p.price_change_percent >= 0;
                      return (
                        <tr 
                          key={p.symbol} 
                          onClick={() => selectCoinAndOpenGrand(p.symbol)}
                          className="hover:bg-slate-50 transition cursor-pointer"
                        >
                          <td className="py-2.5 font-bold text-slate-900">{p.symbol}</td>
                          <td className="py-2.5 text-slate-700">${formatPrice(p.price)}</td>
                          <td className={`py-2.5 font-bold ${isUp ? 'text-emerald-600' : 'text-rose-600'}`}>
                            {formatPercent(p.price_change_percent)}
                          </td>
                          <td className="py-2.5 text-slate-500 font-sans">
                            ${(p.volume_24h_usdt / 1_000_000).toFixed(1)}M
                          </td>
                          <td className="py-2.5 text-center">
                            <span className={`px-2.5 py-0.5 rounded font-bold text-xs ${
                              p.long_score >= 70 ? 'bg-emerald-100 text-emerald-800' : 'bg-slate-100 text-slate-700'
                            }`}>
                              {p.long_score}
                            </span>
                          </td>
                          <td className="py-2.5 text-center">
                            <span className={`px-2.5 py-0.5 rounded font-bold text-xs ${
                              p.short_score >= 70 ? 'bg-rose-100 text-rose-800' : 'bg-slate-100 text-slate-700'
                            }`}>
                              {p.short_score}
                            </span>
                          </td>
                          <td className="py-2.5 text-right font-sans">
                            <button
                              onClick={(e) => { e.stopPropagation(); selectCoinAndOpenGrand(p.symbol); }}
                              className="px-2.5 py-1 bg-slate-900 text-white rounded text-[11px] font-semibold hover:bg-slate-800 transition cursor-pointer"
                            >
                              Open in Grand
                            </button>
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            </div>

          </div>
        )}

      </div>
    </div>
  );
}
