import { useEffect, useRef, useState } from 'react';
import { createChart, ColorType, CrosshairMode } from 'lightweight-charts';
import api from '../../utils/api';
import './TechnicalChart.css';

export default function TechnicalChart({ ticker, period = '6mo' }) {
  const chartContainerRef = useRef(null);
  const chartRef = useRef(null);
  const [isLoading, setIsLoading] = useState(true);
  const [overlays, setOverlays] = useState({ sma20: true, sma50: true, bb: false });

  useEffect(() => {
    if (!ticker || !chartContainerRef.current) return;

    // Önceki chart'ı temizle
    if (chartRef.current) {
      chartRef.current.remove();
      chartRef.current = null;
    }

    const loadChart = async () => {
      setIsLoading(true);

      try {
        const data = await api.getIndicatorSeries(ticker, period);
        if (!data || !data.dates || data.dates.length === 0) {
          setIsLoading(false);
          return;
        }

        const container = chartContainerRef.current;
        const chart = createChart(container, {
          width: container.clientWidth,
          height: 420,
          layout: {
            background: { type: ColorType.Solid, color: 'transparent' },
            textColor: '#94a3b8',
            fontFamily: 'Inter, sans-serif',
            fontSize: 11,
          },
          grid: {
            vertLines: { color: 'rgba(255, 255, 255, 0.03)' },
            horzLines: { color: 'rgba(255, 255, 255, 0.03)' },
          },
          crosshair: {
            mode: CrosshairMode.Normal,
            vertLine: {
              color: 'rgba(99, 102, 241, 0.4)',
              labelBackgroundColor: '#6366f1',
            },
            horzLine: {
              color: 'rgba(99, 102, 241, 0.4)',
              labelBackgroundColor: '#6366f1',
            },
          },
          rightPriceScale: {
            borderColor: 'rgba(255, 255, 255, 0.06)',
            scaleMargins: { top: 0.1, bottom: 0.2 },
          },
          timeScale: {
            borderColor: 'rgba(255, 255, 255, 0.06)',
            timeVisible: false,
          },
        });

        chartRef.current = chart;

        // Candlestick series
        const candleSeries = chart.addCandlestickSeries({
          upColor: '#10b981',
          downColor: '#ef4444',
          borderDownColor: '#ef4444',
          borderUpColor: '#10b981',
          wickDownColor: '#ef4444',
          wickUpColor: '#10b981',
        });

        const candles = data.dates.map((date, i) => ({
          time: date,
          open: data.open[i],
          high: data.high[i],
          low: data.low[i],
          close: data.close[i],
        }));
        candleSeries.setData(candles);

        // Volume series
        const volumeSeries = chart.addHistogramSeries({
          priceFormat: { type: 'volume' },
          priceScaleId: 'volume',
        });

        chart.priceScale('volume').applyOptions({
          scaleMargins: { top: 0.85, bottom: 0 },
        });

        const volumes = data.dates.map((date, i) => ({
          time: date,
          value: data.volume[i],
          color: data.close[i] >= data.open[i]
            ? 'rgba(16, 185, 129, 0.2)'
            : 'rgba(239, 68, 68, 0.2)',
        }));
        volumeSeries.setData(volumes);

        // SMA 20
        if (overlays.sma20 && data.sma_20) {
          const sma20Series = chart.addLineSeries({
            color: '#6366f1',
            lineWidth: 1,
            title: 'SMA 20',
          });
          const sma20Data = data.dates
            .map((date, i) => ({ time: date, value: data.sma_20[i] }))
            .filter(d => d.value != null);
          sma20Series.setData(sma20Data);
        }

        // SMA 50
        if (overlays.sma50 && data.sma_50) {
          const sma50Series = chart.addLineSeries({
            color: '#f59e0b',
            lineWidth: 1,
            title: 'SMA 50',
          });
          const sma50Data = data.dates
            .map((date, i) => ({ time: date, value: data.sma_50[i] }))
            .filter(d => d.value != null);
          sma50Series.setData(sma50Data);
        }

        // Bollinger Bands
        if (overlays.bb && data.bb_upper && data.bb_lower) {
          const bbUpperSeries = chart.addLineSeries({
            color: 'rgba(139, 92, 246, 0.5)',
            lineWidth: 1,
            lineStyle: 2,
            title: 'BB Upper',
          });
          const bbUpperData = data.dates
            .map((date, i) => ({ time: date, value: data.bb_upper[i] }))
            .filter(d => d.value != null);
          bbUpperSeries.setData(bbUpperData);

          const bbLowerSeries = chart.addLineSeries({
            color: 'rgba(139, 92, 246, 0.5)',
            lineWidth: 1,
            lineStyle: 2,
            title: 'BB Lower',
          });
          const bbLowerData = data.dates
            .map((date, i) => ({ time: date, value: data.bb_lower[i] }))
            .filter(d => d.value != null);
          bbLowerSeries.setData(bbLowerData);
        }

        // Fit content
        chart.timeScale().fitContent();

        // Resize handler
        const handleResize = () => {
          if (chartRef.current && container) {
            chartRef.current.applyOptions({ width: container.clientWidth });
          }
        };
        window.addEventListener('resize', handleResize);

        setIsLoading(false);

        return () => {
          window.removeEventListener('resize', handleResize);
        };
      } catch (err) {
        console.error('Chart yükleme hatası:', err);
        setIsLoading(false);
      }
    };

    loadChart();

    return () => {
      if (chartRef.current) {
        chartRef.current.remove();
        chartRef.current = null;
      }
    };
  }, [ticker, period, overlays]);

  return (
    <div className="technical-chart-wrapper">
      <div className="chart-controls">
        <label className="chart-toggle">
          <input type="checkbox" checked={overlays.sma20} onChange={() => setOverlays(o => ({ ...o, sma20: !o.sma20 }))} />
          <span className="toggle-dot" style={{ background: overlays.sma20 ? '#6366f1' : 'var(--text-muted)' }} />
          SMA 20
        </label>
        <label className="chart-toggle">
          <input type="checkbox" checked={overlays.sma50} onChange={() => setOverlays(o => ({ ...o, sma50: !o.sma50 }))} />
          <span className="toggle-dot" style={{ background: overlays.sma50 ? '#f59e0b' : 'var(--text-muted)' }} />
          SMA 50
        </label>
        <label className="chart-toggle">
          <input type="checkbox" checked={overlays.bb} onChange={() => setOverlays(o => ({ ...o, bb: !o.bb }))} />
          <span className="toggle-dot" style={{ background: overlays.bb ? '#8b5cf6' : 'var(--text-muted)' }} />
          Bollinger
        </label>
      </div>
      {isLoading && (
        <div className="chart-loader"><div className="spinner" /></div>
      )}
      <div ref={chartContainerRef} className="chart-container" />
    </div>
  );
}
