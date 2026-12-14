import React, { useEffect, useRef, useState } from 'react';
import { createChart, ColorType, CandlestickSeries, HistogramSeries, LineSeries } from 'lightweight-charts';

export default function CandlestickChart({
  candles = [],
  symbol = 'BTCUSDT',
  interval = '1h',
  livePrice = null,
  showEma = true
}) {
  const chartContainerRef = useRef(null);
  const chartInstanceRef = useRef(null);
  const candleSeriesRef = useRef(null);
  const volumeSeriesRef = useRef(null);

  // Indicator Series Refs
  const ema7SeriesRef = useRef(null);
  const ema21SeriesRef = useRef(null);
  const ema50SeriesRef = useRef(null);
  const ema200SeriesRef = useRef(null);
  const vwapSeriesRef = useRef(null);
  const stSeriesRef = useRef(null);
  const ichiConvSeriesRef = useRef(null);
  const ichiBaseSeriesRef = useRef(null);
  const ichiSpanASeriesRef = useRef(null);
  const ichiSpanBSeriesRef = useRef(null);

  // Independent toggle states for each indicator (toggle without page reload!)
  const [visibleIndicators, setVisibleIndicators] = useState({
    ema7: true,
    ema21: true,
    ema50: true,
    ema200: true,
    vwap: true,
    supertrend: true,
    ichimoku: false, // default off to prevent initial clutter, user can toggle on
  });

  const toggleIndicator = (key) => {
    setVisibleIndicators(prev => ({ ...prev, [key]: !prev[key] }));
  };

  // 1. Math Helpers
  const calculateEMA = (data, period) => {
    if (!data || data.length < period) return [];
    const k = 2 / (period + 1);
    let emaArray = [];
    let initialSum = 0;
    for (let i = 0; i < period; i++) {
      initialSum += data[i].close;
    }
    let prevEma = initialSum / period;
    emaArray.push({ time: Math.floor(data[period - 1].open_time / 1000), value: prevEma });

    for (let i = period; i < data.length; i++) {
      const currentEma = data[i].close * k + prevEma * (1 - k);
      emaArray.push({ time: Math.floor(data[i].open_time / 1000), value: currentEma });
      prevEma = currentEma;
    }
    return emaArray;
  };

  const calculateSessionVWAP = (data) => {
    if (!data || data.length === 0) return [];
    let vwapArray = [];
    let cumPv = 0;
    let cumVol = 0;
    let currentDay = null;

    for (let i = 0; i < data.length; i++) {
      const c = data[i];
      const d = new Date(c.open_time);
      const dayStr = `${d.getUTCFullYear()}-${d.getUTCMonth()}-${d.getUTCDate()}`;

      if (dayStr !== currentDay) {
        currentDay = dayStr;
        cumPv = 0;
        cumVol = 0;
      }

      const typical = (c.high + c.low + c.close) / 3.0;
      cumPv += typical * c.volume;
      cumVol += c.volume;

      const vwapVal = cumVol > 0 ? cumPv / cumVol : typical;
      vwapArray.push({ time: Math.floor(c.open_time / 1000), value: vwapVal });
    }
    return vwapArray;
  };

  const calculateSuperTrend = (data, period = 14, multiplier = 3.0) => {
    if (!data || data.length < period) return [];
    let trs = [];
    for (let i = 0; i < data.length; i++) {
      const c = data[i];
      if (i === 0) {
        trs.push(c.high - c.low);
      } else {
        const prevClose = data[i - 1].close;
        const tr = Math.max(c.high - c.low, Math.abs(c.high - prevClose), Math.abs(c.low - prevClose));
        trs.push(tr);
      }
    }

    // Wilder's ATR
    let atrs = [];
    let sumTr = 0;
    for (let i = 0; i < period; i++) sumTr += trs[i];
    let prevAtr = sumTr / period;
    for (let i = 0; i < period - 1; i++) atrs.push(null);
    atrs.push(prevAtr);

    for (let i = period; i < data.length; i++) {
      const currAtr = (prevAtr * (period - 1) + trs[i]) / period;
      atrs.push(currAtr);
      prevAtr = currAtr;
    }

    let stArray = [];
    let upperBand = 0;
    let lowerBand = 0;
    let direction = 1;

    for (let i = period - 1; i < data.length; i++) {
      const c = data[i];
      const atr = atrs[i];
      const hl2 = (c.high + c.low) / 2.0;
      const upperBasic = hl2 + (multiplier * atr);
      const lowerBasic = hl2 - (multiplier * atr);

      if (i === period - 1) {
        upperBand = upperBasic;
        lowerBand = lowerBasic;
        direction = 1;
      } else {
        const prevClose = data[i - 1].close;
        if (upperBasic < upperBand || prevClose > upperBand) upperBand = upperBasic;
        if (lowerBasic > lowerBand || prevClose < lowerBand) lowerBand = lowerBasic;

        if (direction === 1) {
          if (c.close < lowerBand) {
            direction = -1;
          }
        } else {
          if (c.close > upperBand) {
            direction = 1;
          }
        }
      }

      const stVal = direction === 1 ? lowerBand : upperBand;
      const t = Math.floor(c.open_time / 1000);
      stArray.push({ time: t, value: stVal, color: direction === 1 ? '#10b981' : '#ef4444' });
    }
    return stArray;
  };

  const calculateIchimoku = (data) => {
    if (!data || data.length < 52) return { conv: [], base: [], spanA: [], spanB: [] };
    const getMid = (sub) => {
      let mx = -Infinity, mn = Infinity;
      for (let s of sub) {
        if (s.high > mx) mx = s.high;
        if (s.low < mn) mn = s.low;
      }
      return (mx + mn) / 2;
    };

    let conv = [], base = [], spanA = [], spanB = [];
    for (let i = 26; i < data.length; i++) {
      const t = Math.floor(data[i].open_time / 1000);
      if (i >= 8) {
        const cVal = getMid(data.slice(i - 8, i + 1));
        conv.push({ time: t, value: cVal });
      }
      if (i >= 25) {
        const bVal = getMid(data.slice(i - 25, i + 1));
        base.push({ time: t, value: bVal });
        if (conv.length > 0) {
          const lastC = conv[conv.length - 1].value;
          spanA.push({ time: t, value: (lastC + bVal) / 2 });
        }
      }
      if (i >= 51) {
        const sBVal = getMid(data.slice(i - 51, i + 1));
        spanB.push({ time: t, value: sBVal });
      }
    }
    return { conv, base, spanA, spanB };
  };

  // Chart initialization — runs once on mount
  useEffect(() => {
    if (!chartContainerRef.current) return;

    const getH = () => Math.max(300, chartContainerRef.current?.parentElement?.clientHeight ?? 480);

    const chart = createChart(chartContainerRef.current, {
      height: getH(),
      layout: {
        background: { type: ColorType.Solid, color: '#ffffff' },
        textColor: '#64748b',
        fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif',
      },
      grid: {
        vertLines: { color: '#f8fafc' },
        horzLines: { color: '#f8fafc' },
      },
      crosshair: {
        mode: 0,
        vertLine: { color: '#94a3b8', width: 1, style: 3, labelBackgroundColor: '#0f172a' },
        horzLine: { color: '#94a3b8', width: 1, style: 3, labelBackgroundColor: '#0f172a' },
      },
      rightPriceScale: {
        borderColor: '#e2e8f0',
        scaleMargins: { top: 0.08, bottom: 0.20 },
      },
      timeScale: {
        borderColor: '#e2e8f0',
        timeVisible: true,
        secondsVisible: false,
      },
    });

    // Candlestick Series
    const candleSeries = chart.addSeries(CandlestickSeries, {
      upColor: '#10b981',
      downColor: '#ef4444',
      borderVisible: false,
      wickUpColor: '#10b981',
      wickDownColor: '#ef4444',
    });

    // Volume Histogram
    const volumeSeries = chart.addSeries(HistogramSeries, {
      priceFormat: { type: 'volume' },
      priceScaleId: '',
    });
    volumeSeries.priceScale().applyOptions({ scaleMargins: { top: 0.80, bottom: 0 } });

    // EMA 7 (Yellow, width 3)
    const ema7Series = chart.addSeries(LineSeries, { color: '#eab308', lineWidth: 3, title: 'EMA 7' });

    // EMA 21 (Black, width 3)
    const ema21Series = chart.addSeries(LineSeries, { color: '#000000', lineWidth: 3, title: 'EMA 21' });

    // EMA 50 (Orange, width 4)
    const ema50Series = chart.addSeries(LineSeries, { color: '#f97316', lineWidth: 4, title: 'EMA 50' });

    // EMA 200 (Purple, width 4)
    const ema200Series = chart.addSeries(LineSeries, { color: '#a855f7', lineWidth: 4, title: 'EMA 200' });

    // VWAP (Dark Blue, width 3)
    const vwapSeries = chart.addSeries(LineSeries, { color: '#1d4ed8', lineWidth: 3, title: 'VWAP' });

    // SuperTrend (ATR 14, Multiplier 3.0)
    const stSeries = chart.addSeries(LineSeries, { color: '#10b981', lineWidth: 2, title: 'SuperTrend' });

    // Ichimoku Cloud Lines
    const ichiConv = chart.addSeries(LineSeries, { color: '#2563eb', lineWidth: 1, title: 'Tenkan (9)' });
    const ichiBase = chart.addSeries(LineSeries, { color: '#f97316', lineWidth: 1, title: 'Kijun (26)' });
    const ichiSpanA = chart.addSeries(LineSeries, { color: '#16a34a', lineWidth: 2, title: 'Span A' });
    const ichiSpanB = chart.addSeries(LineSeries, { color: '#dc2626', lineWidth: 2, title: 'Span B' });

    chartInstanceRef.current = chart;
    candleSeriesRef.current = candleSeries;
    volumeSeriesRef.current = volumeSeries;
    ema7SeriesRef.current = ema7Series;
    ema21SeriesRef.current = ema21Series;
    ema50SeriesRef.current = ema50Series;
    ema200SeriesRef.current = ema200Series;
    vwapSeriesRef.current = vwapSeries;
    stSeriesRef.current = stSeries;
    ichiConvSeriesRef.current = ichiConv;
    ichiBaseSeriesRef.current = ichiBase;
    ichiSpanASeriesRef.current = ichiSpanA;
    ichiSpanBSeriesRef.current = ichiSpanB;

    const handleResize = () => {
      if (chartContainerRef.current) {
        chart.applyOptions({
          width: chartContainerRef.current.clientWidth,
          height: getH(),
        });
      }
    };

    let ro = null;
    if (chartContainerRef.current?.parentElement) {
      ro = new ResizeObserver(() => {
        if (chartContainerRef.current) {
          chart.applyOptions({
            width: chartContainerRef.current.clientWidth,
            height: getH(),
          });
        }
      });
      ro.observe(chartContainerRef.current.parentElement);
    }

    window.addEventListener('resize', handleResize);
    handleResize();

    return () => {
      window.removeEventListener('resize', handleResize);
      ro?.disconnect();
      chart.remove();
    };
  }, []);

  // Update full dataset when candles or toggles change
  useEffect(() => {
    if (!candleSeriesRef.current || !candles || candles.length === 0) return;

    try {
      const sortedCandles = [...candles].sort((a, b) => a.open_time - b.open_time);

      const formattedCandleData = sortedCandles.map((c) => ({
        time: Math.floor(c.open_time / 1000),
        open: c.open,
        high: c.high,
        low: c.low,
        close: c.close,
      }));

      candleSeriesRef.current.setData(formattedCandleData);

      if (volumeSeriesRef.current) {
        const formattedVolumeData = sortedCandles.map((c) => ({
          time: Math.floor(c.open_time / 1000),
          value: c.volume,
          color: c.close >= c.open ? 'rgba(16, 185, 129, 0.4)' : 'rgba(239, 68, 68, 0.4)',
        }));
        volumeSeriesRef.current.setData(formattedVolumeData);
      }

      // Populate Indicators according to visibility toggles
      if (ema7SeriesRef.current) {
        ema7SeriesRef.current.setData(visibleIndicators.ema7 ? calculateEMA(sortedCandles, 7) : []);
      }
      if (ema21SeriesRef.current) {
        ema21SeriesRef.current.setData(visibleIndicators.ema21 ? calculateEMA(sortedCandles, 21) : []);
      }
      if (ema50SeriesRef.current) {
        ema50SeriesRef.current.setData(visibleIndicators.ema50 ? calculateEMA(sortedCandles, 50) : []);
      }
      if (ema200SeriesRef.current) {
        ema200SeriesRef.current.setData(visibleIndicators.ema200 ? calculateEMA(sortedCandles, 200) : []);
      }
      if (vwapSeriesRef.current) {
        vwapSeriesRef.current.setData(visibleIndicators.vwap ? calculateSessionVWAP(sortedCandles) : []);
      }
      if (stSeriesRef.current) {
        stSeriesRef.current.setData(visibleIndicators.supertrend ? calculateSuperTrend(sortedCandles) : []);
      }
      if (ichiConvSeriesRef.current && ichiBaseSeriesRef.current) {
        const ichi = calculateIchimoku(sortedCandles);
        ichiConvSeriesRef.current.setData(visibleIndicators.ichimoku ? ichi.conv : []);
        ichiBaseSeriesRef.current.setData(visibleIndicators.ichimoku ? ichi.base : []);
        ichiSpanASeriesRef.current.setData(visibleIndicators.ichimoku ? ichi.spanA : []);
        ichiSpanBSeriesRef.current.setData(visibleIndicators.ichimoku ? ichi.spanB : []);
      }

      chartInstanceRef.current?.timeScale().fitContent();
    } catch (err) {
      console.error('Error feeding Lightweight Charts series:', err);
    }
  }, [candles, visibleIndicators]);

  // Live price tick: update the last candle in real-time
  useEffect(() => {
    if (!candleSeriesRef.current || livePrice == null || !candles || candles.length === 0) return;
    try {
      const sorted = [...candles].sort((a, b) => a.open_time - b.open_time);
      const last = sorted[sorted.length - 1];
      if (!last) return;
      const lp = parseFloat(livePrice);
      if (isNaN(lp)) return;
      candleSeriesRef.current.update({
        time: Math.floor(last.open_time / 1000),
        open: last.open,
        high: Math.max(last.high, lp),
        low: Math.min(last.low, lp),
        close: lp,
      });
    } catch (_) {}
  }, [livePrice]);

  return (
    <div className="w-full h-full relative bg-white rounded-xl border border-slate-200 shadow-xs flex flex-col overflow-hidden">
      {/* Dynamic Toolbar with Chart Indicator Toggles */}
      <div className="px-5 py-2.5 border-b border-slate-100 flex flex-wrap items-center justify-between text-xs gap-2 bg-white shrink-0">
        <div className="flex items-center space-x-3 flex-wrap gap-y-1">
          <div className="flex items-center space-x-2 mr-2">
            <span className="font-bold text-slate-900 text-sm">{symbol}</span>
            <span className="px-2 py-0.5 rounded bg-slate-100 text-slate-700 font-semibold text-[11px]">
              {interval}
            </span>
            {livePrice != null && (
              <span className="px-2 py-0.5 rounded bg-emerald-50 text-emerald-700 font-mono font-bold text-[11px] border border-emerald-200">
                ⬤ LIVE
              </span>
            )}
          </div>

          {/* Independent Indicator Controls */}
          <div className="flex items-center space-x-1.5 flex-wrap gap-1">
            {/* EMA 7 */}
            <button
              onClick={() => toggleIndicator('ema7')}
              className={`px-2 py-0.5 rounded text-[11px] font-semibold border transition-all flex items-center gap-1 ${
                visibleIndicators.ema7
                  ? 'bg-amber-50 text-amber-800 border-amber-300'
                  : 'bg-slate-50 text-slate-400 border-slate-200 hover:text-slate-600'
              }`}
              title="EMA 7 (Yellow, width 3)"
            >
              <span className="w-2.5 h-0.5 bg-yellow-500 rounded inline-block"></span> EMA 7
            </button>

            {/* EMA 21 */}
            <button
              onClick={() => toggleIndicator('ema21')}
              className={`px-2 py-0.5 rounded text-[11px] font-semibold border transition-all flex items-center gap-1 ${
                visibleIndicators.ema21
                  ? 'bg-slate-100 text-black border-slate-400 font-bold'
                  : 'bg-slate-50 text-slate-400 border-slate-200 hover:text-slate-600'
              }`}
              title="EMA 21 (Black, width 3)"
            >
              <span className="w-2.5 h-0.5 bg-black rounded inline-block"></span> EMA 21
            </button>

            {/* EMA 50 */}
            <button
              onClick={() => toggleIndicator('ema50')}
              className={`px-2 py-0.5 rounded text-[11px] font-semibold border transition-all flex items-center gap-1 ${
                visibleIndicators.ema50
                  ? 'bg-orange-50 text-orange-800 border-orange-300'
                  : 'bg-slate-50 text-slate-400 border-slate-200 hover:text-slate-600'
              }`}
              title="EMA 50 (Orange, width 4)"
            >
              <span className="w-2.5 h-0.5 bg-orange-500 rounded inline-block"></span> EMA 50
            </button>

            {/* EMA 200 */}
            <button
              onClick={() => toggleIndicator('ema200')}
              className={`px-2 py-0.5 rounded text-[11px] font-semibold border transition-all flex items-center gap-1 ${
                visibleIndicators.ema200
                  ? 'bg-purple-50 text-purple-800 border-purple-300'
                  : 'bg-slate-50 text-slate-400 border-slate-200 hover:text-slate-600'
              }`}
              title="EMA 200 (Purple, width 4)"
            >
              <span className="w-2.5 h-0.5 bg-purple-600 rounded inline-block"></span> EMA 200
            </button>

            {/* VWAP */}
            <button
              onClick={() => toggleIndicator('vwap')}
              className={`px-2 py-0.5 rounded text-[11px] font-semibold border transition-all flex items-center gap-1 ${
                visibleIndicators.vwap
                  ? 'bg-blue-50 text-blue-800 border-blue-300'
                  : 'bg-slate-50 text-slate-400 border-slate-200 hover:text-slate-600'
              }`}
              title="Session VWAP (Dark Blue, width 3)"
            >
              <span className="w-2.5 h-0.5 bg-blue-700 rounded inline-block"></span> VWAP
            </button>

            {/* SuperTrend */}
            <button
              onClick={() => toggleIndicator('supertrend')}
              className={`px-2 py-0.5 rounded text-[11px] font-semibold border transition-all flex items-center gap-1 ${
                visibleIndicators.supertrend
                  ? 'bg-emerald-50 text-emerald-800 border-emerald-300'
                  : 'bg-slate-50 text-slate-400 border-slate-200 hover:text-slate-600'
              }`}
              title="SuperTrend (14, 3.0)"
            >
              <span className="w-2 h-2 rounded-full bg-emerald-500 inline-block"></span> SuperTrend
            </button>

            {/* Ichimoku */}
            <button
              onClick={() => toggleIndicator('ichimoku')}
              className={`px-2 py-0.5 rounded text-[11px] font-semibold border transition-all flex items-center gap-1 ${
                visibleIndicators.ichimoku
                  ? 'bg-indigo-50 text-indigo-800 border-indigo-300'
                  : 'bg-slate-50 text-slate-400 border-slate-200 hover:text-slate-600'
              }`}
              title="Ichimoku Cloud (9, 26, 52)"
            >
              <span className="w-2 h-2 rounded-sm bg-indigo-500 inline-block"></span> Ichimoku
            </button>
          </div>
        </div>

        <div className="text-[11px] text-slate-400 font-medium hidden md:block">
          Scroll to zoom • Drag to pan • Click tags to toggle
        </div>
      </div>

      {/* Chart fills remaining flex height */}
      <div ref={chartContainerRef} className="w-full flex-1 min-h-0" />
    </div>
  );
}
