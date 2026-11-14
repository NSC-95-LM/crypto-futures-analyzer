import React, { useEffect, useRef } from 'react';
import { createChart, ColorType, CandlestickSeries, HistogramSeries, LineSeries } from 'lightweight-charts';

export default function CandlestickChart({
  candles = [],
  symbol = 'BTCUSDT',
  interval = '1h',
  livePrice = null,   // live WS tick price — updates last candle in real-time
  showEma = true
}) {
  const chartContainerRef = useRef(null);
  const chartInstanceRef = useRef(null);
  const candleSeriesRef = useRef(null);
  const volumeSeriesRef = useRef(null);
  const ema20SeriesRef = useRef(null);
  const ema50SeriesRef = useRef(null);

  // Helper to calculate EMA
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

  // Chart initialization — runs once on mount
  useEffect(() => {
    if (!chartContainerRef.current) return;

    // Initial height: fill the container's available space
    const getH = () =>
      Math.max(300, chartContainerRef.current?.parentElement?.clientHeight ?? 480);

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
        vertLine: {
          color: '#94a3b8',
          width: 1,
          style: 3,
          labelBackgroundColor: '#0f172a',
        },
        horzLine: {
          color: '#94a3b8',
          width: 1,
          style: 3,
          labelBackgroundColor: '#0f172a',
        },
      },
      rightPriceScale: {
        borderColor: '#e2e8f0',
        scaleMargins: {
          top: 0.08,
          bottom: 0.20,  // reserve 20% of chart height for volume bars
        },
      },
      timeScale: {
        borderColor: '#e2e8f0',
        timeVisible: true,
        secondsVisible: false,
      },
    });

    // Candlestick Series
    let candleSeries;
    try {
      candleSeries = chart.addSeries(CandlestickSeries, {
        upColor: '#10b981',
        downColor: '#ef4444',
        borderVisible: false,
        wickUpColor: '#10b981',
        wickDownColor: '#ef4444',
      });
    } catch {
      candleSeries = chart.addCandlestickSeries({
        upColor: '#10b981',
        downColor: '#ef4444',
        borderVisible: false,
        wickUpColor: '#10b981',
        wickDownColor: '#ef4444',
      });
    }

    // Volume Histogram
    let volumeSeries;
    try {
      volumeSeries = chart.addSeries(HistogramSeries, {
        priceFormat: { type: 'volume' },
        priceScaleId: '',
      });
      volumeSeries.priceScale().applyOptions({
        scaleMargins: { top: 0.80, bottom: 0 },
      });
    } catch {
      try {
        volumeSeries = chart.addHistogramSeries({
          priceFormat: { type: 'volume' },
          priceScaleId: '',
        });
        volumeSeries.priceScale().applyOptions({
          scaleMargins: { top: 0.80, bottom: 0 },
        });
      } catch (err) {
        console.warn('Volume histogram error:', err);
      }
    }

    // EMA 20
    let ema20Series;
    try {
      ema20Series = chart.addSeries(LineSeries, { color: '#2563eb', lineWidth: 2, title: 'EMA 20' });
    } catch {
      try { ema20Series = chart.addLineSeries({ color: '#2563eb', lineWidth: 2, title: 'EMA 20' }); }
      catch (e) { console.warn('EMA 20 init error:', e); }
    }

    // EMA 50
    let ema50Series;
    try {
      ema50Series = chart.addSeries(LineSeries, { color: '#f59e0b', lineWidth: 2, title: 'EMA 50' });
    } catch {
      try { ema50Series = chart.addLineSeries({ color: '#f59e0b', lineWidth: 2, title: 'EMA 50' }); }
      catch (e) { console.warn('EMA 50 init error:', e); }
    }

    chartInstanceRef.current = chart;
    candleSeriesRef.current = candleSeries;
    volumeSeriesRef.current = volumeSeries;
    ema20SeriesRef.current = ema20Series;
    ema50SeriesRef.current = ema50Series;

    // Window resize handler
    const handleResize = () => {
      if (chartContainerRef.current) {
        chart.applyOptions({
          width: chartContainerRef.current.clientWidth,
          height: getH(),
        });
      }
    };

    // ResizeObserver on the chart container's parent so chart fills the flex cell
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

  // Update full dataset when candles change (symbol/interval switch or 5s refresh)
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

      if (showEma) {
        if (ema20SeriesRef.current) {
          ema20SeriesRef.current.setData(calculateEMA(sortedCandles, 20));
        }
        if (ema50SeriesRef.current) {
          ema50SeriesRef.current.setData(calculateEMA(sortedCandles, 50));
        }
      }

      chartInstanceRef.current?.timeScale().fitContent();
    } catch (err) {
      console.error('Error feeding Lightweight Charts series:', err);
    }
  }, [candles, showEma]);

  // Live price tick: update the last candle in real-time (500ms WS stream)
  useEffect(() => {
    if (!candleSeriesRef.current || livePrice == null || !candles || candles.length === 0) return;
    try {
      const sorted = [...candles].sort((a, b) => a.open_time - b.open_time);
      const last = sorted[sorted.length - 1];
      if (!last) return;
      const lp = parseFloat(livePrice);
      if (isNaN(lp)) return;
      // Patch the last candle close in-place — no full re-render, just the wick tip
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
      {/* Toolbar */}
      <div className="px-5 py-2.5 border-b border-slate-100 flex flex-wrap items-center justify-between text-xs gap-2 bg-white shrink-0">
        <div className="flex items-center space-x-3">
          <div className="flex items-center space-x-2">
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
          {showEma && (
            <div className="flex items-center space-x-3 text-[11px] font-medium">
              <span className="flex items-center gap-1.5 text-blue-600">
                <span className="w-2.5 h-0.5 bg-blue-600 rounded inline-block"></span> EMA 20
              </span>
              <span className="flex items-center gap-1.5 text-amber-600">
                <span className="w-2.5 h-0.5 bg-amber-600 rounded inline-block"></span> EMA 50
              </span>
              <span className="flex items-center gap-1.5 text-emerald-600">
                <span className="w-2 h-2 bg-emerald-500 rounded-sm inline-block"></span> Vol
              </span>
            </div>
          )}
        </div>
        <div className="text-[11px] text-slate-400 font-medium">
          Scroll to zoom • Drag to pan • Hover crosshair
        </div>
      </div>

      {/* Chart fills remaining flex height */}
      <div ref={chartContainerRef} className="w-full flex-1 min-h-0" />
    </div>
  );
}
