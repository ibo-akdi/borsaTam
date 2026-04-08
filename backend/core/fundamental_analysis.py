"""
Temel Analiz Modülü — Finansal oran analizi ve sektör karşılaştırma
"""
import pandas as pd
import numpy as np
from typing import Optional
import logging

from core.data_engine import data_engine
from utils.constants import SECTOR_MAP
from utils.helpers import safe_divide

logger = logging.getLogger(__name__)


class FundamentalAnalyzer:
    """Temel analiz: finansal oranlar, sektör karşılaştırma, composite skor"""

    def analyze(self, ticker: str) -> dict:
        """Tam temel analiz"""
        info = data_engine.get_stock_info(ticker)
        if "error" in info:
            return {"ticker": ticker, "error": info["error"]}

        # Finansal oranlar
        ratios = self._calculate_ratios(info)

        # Sektör bilgisi
        sector = self._find_sector(ticker)
        sector_comparison = {}
        if sector:
            sector_comparison = self._compare_to_sector(ticker, sector, ratios)

        # Temel analiz skoru
        score = self._calculate_fundamental_score(ratios, sector_comparison)

        return {
            "ticker": ticker,
            "name": info.get("name", ticker),
            "sector": sector or info.get("sector", "N/A"),
            "market_cap": info.get("market_cap", 0),
            "ratios": ratios,
            "sector_comparison": sector_comparison,
            "fundamental_score": score,
            "summary": self._generate_summary(ticker, ratios, score),
        }

    def _calculate_ratios(self, info: dict) -> dict:
        """Finansal oranları hesapla"""
        current_price = info.get("current_price", 0)
        previous_close = info.get("previous_close", 0)

        ratios = {
            # Değerleme
            "pe_ratio": info.get("pe_ratio"),
            "forward_pe": info.get("forward_pe"),
            "pb_ratio": info.get("pb_ratio"),
            "eps": info.get("eps"),
            "dividend_yield": info.get("dividend_yield"),

            # Kârlılık
            "roe": info.get("roe"),
            "roa": info.get("roa"),
            "profit_margin": info.get("profit_margin"),

            # Finansal Sağlık
            "debt_to_equity": info.get("debt_to_equity"),
            "free_cash_flow": info.get("free_cash_flow"),
            "revenue": info.get("revenue"),

            # Piyasa
            "market_cap": info.get("market_cap", 0),
            "beta": info.get("beta"),
            "high_52w": info.get("high_52w"),
            "low_52w": info.get("low_52w"),
            "current_price": current_price,

            # Hesaplanan
            "price_to_52w_high": safe_divide(current_price, info.get("high_52w", 1)) * 100 if info.get("high_52w") else None,
            "price_to_52w_low": safe_divide(current_price, info.get("low_52w", 1)) * 100 if info.get("low_52w") else None,
        }

        # EV/EBITDA tahmini (yfinance'tan doğrudan gelmeyebilir)
        # Basit yaklaşım: market_cap / (revenue * profit_margin) * 10
        if ratios["revenue"] and ratios["profit_margin"]:
            ebitda_approx = ratios["revenue"] * max(ratios["profit_margin"], 0.01) * 1.5
            ratios["ev_ebitda_approx"] = safe_divide(ratios["market_cap"], ebitda_approx)

        return ratios

    def _find_sector(self, ticker: str) -> Optional[str]:
        """Ticker'ın sektörünü bul"""
        for sector, tickers in SECTOR_MAP.items():
            if ticker in tickers:
                return sector
        return None

    def _compare_to_sector(self, ticker: str, sector: str, ratios: dict) -> dict:
        """Sektör ortalamasıyla karşılaştır"""
        sector_tickers = SECTOR_MAP.get(sector, [])
        if len(sector_tickers) < 2:
            return {}

        sector_data = []
        for t in sector_tickers:
            if t == ticker:
                continue
            try:
                info = data_engine.get_stock_info(t)
                if "error" not in info:
                    sector_data.append(self._calculate_ratios(info))
            except Exception:
                continue

        if not sector_data:
            return {}

        # Sektör ortalamaları
        comparison = {}
        metrics = ["pe_ratio", "pb_ratio", "roe", "roa", "profit_margin", "dividend_yield"]

        for metric in metrics:
            values = [d[metric] for d in sector_data if d.get(metric) is not None]
            if values:
                avg = np.mean(values)
                my_val = ratios.get(metric)
                if my_val is not None:
                    comparison[metric] = {
                        "value": round(float(my_val), 4),
                        "sector_avg": round(float(avg), 4),
                        "vs_sector": round(float(safe_divide(my_val - avg, abs(avg) + 1e-10) * 100), 2),
                        "rank": self._rank_in_list(my_val, values, metric),
                    }

        return comparison

    def _rank_in_list(self, value: float, values: list, metric: str) -> str:
        """Değeri sektör içinde sırala"""
        # Düşük iyi olan metrikler
        lower_is_better = ["pe_ratio", "pb_ratio", "debt_to_equity"]
        all_vals = sorted(values + [value], reverse=(metric not in lower_is_better))

        try:
            rank = all_vals.index(value) + 1
            total = len(all_vals)
            if rank <= total * 0.25:
                return "excellent"
            elif rank <= total * 0.5:
                return "good"
            elif rank <= total * 0.75:
                return "average"
            return "weak"
        except ValueError:
            return "unknown"

    def _calculate_fundamental_score(self, ratios: dict, sector_comparison: dict) -> int:
        """Temel analiz puanı (0-100)"""
        score = 50

        # F/K Oranı
        pe = ratios.get("pe_ratio")
        if pe is not None:
            if 0 < pe < 8:
                score += 15
            elif 8 <= pe < 15:
                score += 10
            elif 15 <= pe < 25:
                score += 0
            elif pe >= 25:
                score -= 10
            elif pe < 0:
                score -= 15

        # PD/DD
        pb = ratios.get("pb_ratio")
        if pb is not None:
            if 0 < pb < 1:
                score += 12
            elif 1 <= pb < 2:
                score += 6
            elif 2 <= pb < 4:
                score -= 3
            elif pb >= 4:
                score -= 8

        # ROE
        roe = ratios.get("roe")
        if roe is not None:
            if roe > 0.25:
                score += 12
            elif roe > 0.15:
                score += 8
            elif roe > 0.08:
                score += 3
            elif roe < 0:
                score -= 10

        # ROA
        roa = ratios.get("roa")
        if roa is not None:
            if roa > 0.10:
                score += 8
            elif roa > 0.05:
                score += 4
            elif roa < 0:
                score -= 8

        # Kar Marjı
        margin = ratios.get("profit_margin")
        if margin is not None:
            if margin > 0.20:
                score += 8
            elif margin > 0.10:
                score += 4
            elif margin < 0:
                score -= 10

        # Borç/Özkaynak
        de = ratios.get("debt_to_equity")
        if de is not None:
            if de < 50:
                score += 6
            elif de < 100:
                score += 2
            elif de > 200:
                score -= 8

        # Temettü Verimi
        div = ratios.get("dividend_yield")
        if div is not None and div > 0:
            if div > 0.05:
                score += 6
            elif div > 0.02:
                score += 3

        # 52 Hafta pozisyonu
        pos_52w = ratios.get("price_to_52w_high")
        if pos_52w is not None:
            if pos_52w < 60:
                score += 5  # düşükte → fırsat
            elif pos_52w > 95:
                score -= 5  # zirveye yakın → riskli

        # Sektör karşılaştırma bonusu
        for _, comp in sector_comparison.items():
            rank = comp.get("rank", "unknown")
            if rank == "excellent":
                score += 3
            elif rank == "good":
                score += 1
            elif rank == "weak":
                score -= 2

        return max(0, min(100, score))

    def _generate_summary(self, ticker: str, ratios: dict, score: int) -> str:
        """Temel analiz özeti oluştur"""
        parts = []

        if score >= 70:
            parts.append(f"{ticker} temel göstergeler açısından güçlü görünüyor.")
        elif score >= 50:
            parts.append(f"{ticker} temel göstergeler açısından nötr bölgede.")
        else:
            parts.append(f"{ticker} temel göstergeler açısından zayıf sinyaller veriyor.")

        pe = ratios.get("pe_ratio")
        if pe is not None:
            if pe < 10:
                parts.append(f"F/K oranı ({pe:.1f}) düşük — ucuz olabilir.")
            elif pe > 25:
                parts.append(f"F/K oranı ({pe:.1f}) yüksek — pahalı olabilir.")

        roe = ratios.get("roe")
        if roe is not None and roe > 0.20:
            parts.append(f"ROE ({roe:.1%}) yüksek — kârlılık güçlü.")

        de = ratios.get("debt_to_equity")
        if de is not None and de > 150:
            parts.append(f"Borç/Özkaynak ({de:.0f}) yüksek — risk faktörü.")

        return " ".join(parts)

    def get_sector_overview(self, sector: str) -> list[dict]:
        """Sektör genel görünümü"""
        tickers = SECTOR_MAP.get(sector, [])
        results = []

        for ticker in tickers:
            try:
                analysis = self.analyze(ticker)
                if "error" not in analysis:
                    results.append({
                        "ticker": ticker,
                        "name": analysis.get("name", ticker),
                        "score": analysis["fundamental_score"],
                        "pe_ratio": analysis["ratios"].get("pe_ratio"),
                        "pb_ratio": analysis["ratios"].get("pb_ratio"),
                        "roe": analysis["ratios"].get("roe"),
                        "market_cap": analysis["ratios"].get("market_cap", 0),
                    })
            except Exception as e:
                logger.warning(f"Sektör analiz hatası ({ticker}): {e}")

        results.sort(key=lambda x: x["score"], reverse=True)
        return results


# Singleton
fundamental_analyzer = FundamentalAnalyzer()
