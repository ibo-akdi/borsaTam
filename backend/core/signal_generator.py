"""
Sinyal Üretim Modülü — Teknik + Temel + ML sinyallerini birleştiren ağırlıklı skor sistemi
"""
import pandas as pd
import numpy as np
from datetime import datetime
from typing import Optional
import logging

from core.data_engine import data_engine
from core.technical_analysis import technical_analyzer
from core.fundamental_analysis import fundamental_analyzer
from core.ml_models import ml_predictor
from core.risk_manager import risk_manager
from utils.constants import SIGNAL_WEIGHTS

logger = logging.getLogger(__name__)


class SignalGenerator:
    """Çoklu kaynak sinyal üretim motoru"""

    def generate_signal(self, ticker: str, period: str = "1y") -> dict:
        """
        Tek hisse için tam sinyal üret.
        Teknik + Temel + ML kaynaklarından ağırlıklı birleştirme.
        """
        signal = {
            "ticker": ticker,
            "timestamp": datetime.utcnow().isoformat(),
            "sources": {},
            "combined": {},
            "risk": {},
        }

        current_price = 0

        # ─── 1) Teknik Analiz Sinyali ───
        try:
            df = data_engine.get_stock_data(ticker, period=period)
            if not df.empty and len(df) >= 30:
                ta_result = technical_analyzer.analyze(df)
                tech_score = ta_result.get("technical_score", 50)
                current_price = ta_result.get("current_price", 0)

                # Teknik sinyal
                tech_signal = self._score_to_signal(tech_score)
                tech_reasons = self._get_technical_reasons(ta_result)

                signal["sources"]["technical"] = {
                    "signal": tech_signal,
                    "score": tech_score,
                    "reasons": tech_reasons,
                    "indicators": {
                        "rsi": ta_result["indicators"].get("rsi_14"),
                        "macd_hist": ta_result["indicators"].get("macd_histogram"),
                        "adx": ta_result["trend"].get("adx"),
                        "trend": ta_result["trend"].get("trend"),
                    },
                }

                # Risk bilgileri
                atr = ta_result["indicators"].get("atr", 0)
                supports = ta_result.get("support_resistance", {}).get("support_levels", [])
                support = supports[-1] if supports else None

                signal["risk"] = risk_manager.full_risk_analysis(
                    current_price=current_price,
                    atr=atr,
                    support_level=support,
                )
        except Exception as e:
            logger.error(f"Teknik sinyal hatası ({ticker}): {e}")
            signal["sources"]["technical"] = {"signal": "TUT", "score": 50, "error": str(e)}

        # ─── 2) Temel Analiz Sinyali ───
        try:
            fund_result = fundamental_analyzer.analyze(ticker)
            if "error" not in fund_result:
                fund_score = fund_result.get("fundamental_score", 50)
                fund_signal = self._score_to_signal(fund_score)

                signal["sources"]["fundamental"] = {
                    "signal": fund_signal,
                    "score": fund_score,
                    "pe_ratio": fund_result["ratios"].get("pe_ratio"),
                    "pb_ratio": fund_result["ratios"].get("pb_ratio"),
                    "roe": fund_result["ratios"].get("roe"),
                    "summary": fund_result.get("summary", ""),
                }
            else:
                signal["sources"]["fundamental"] = {"signal": "TUT", "score": 50, "error": fund_result["error"]}
        except Exception as e:
            logger.error(f"Temel sinyal hatası ({ticker}): {e}")
            signal["sources"]["fundamental"] = {"signal": "TUT", "score": 50, "error": str(e)}

        # ─── 3) ML Tahmini ───
        try:
            ml_result = ml_predictor.predict(ticker)
            if "error" not in ml_result:
                ml_pred = ml_result.get("prediction", "TUT")
                ml_confidence = ml_result.get("confidence", 50)

                # ML tahminini skora çevir
                ml_score = self._ml_prediction_to_score(ml_pred, ml_confidence)

                signal["sources"]["ml"] = {
                    "signal": ml_pred,
                    "score": ml_score,
                    "confidence": ml_confidence,
                    "probabilities": ml_result.get("probabilities", {}),
                    "top_factors": ml_result.get("top_factors", []),
                    "model_type": ml_result.get("model_type", "XGBoost"),
                }
            else:
                signal["sources"]["ml"] = {"signal": "TUT", "score": 50, "error": ml_result["error"]}
        except Exception as e:
            logger.error(f"ML sinyal hatası ({ticker}): {e}")
            signal["sources"]["ml"] = {"signal": "TUT", "score": 50, "error": str(e)}

        # ─── 4) Birleşik Sinyal ───
        combined = self._combine_signals(signal["sources"])
        signal["combined"] = combined

        return signal

    def _score_to_signal(self, score: int) -> str:
        """Skor → AL/SAT/TUT"""
        if score >= 65:
            return "AL"
        elif score <= 35:
            return "SAT"
        return "TUT"

    def _ml_prediction_to_score(self, prediction: str, confidence: float) -> int:
        """ML tahminini 0-100 skora çevir"""
        base = {"AL": 75, "TUT": 50, "SAT": 25}
        score = base.get(prediction, 50)

        # Güven oranına göre ayarla
        adjustment = (confidence - 50) / 50 * 15
        score += int(adjustment)

        return max(0, min(100, score))

    def _get_technical_reasons(self, ta_result: dict) -> list[str]:
        """Teknik analiz nedenlerini oluştur"""
        reasons = []
        ind = ta_result.get("indicators", {})
        trend = ta_result.get("trend", {})

        rsi = ind.get("rsi_14")
        if rsi:
            if rsi < 30:
                reasons.append(f"RSI ({rsi:.1f}) aşırı satım bölgesinde → Toparlanma beklenir")
            elif rsi > 70:
                reasons.append(f"RSI ({rsi:.1f}) aşırı alım bölgesinde → Düzeltme olabilir")
            elif rsi > 50:
                reasons.append(f"RSI ({rsi:.1f}) pozitif momentum")

        macd_hist = ind.get("macd_histogram")
        if macd_hist:
            if macd_hist > 0:
                reasons.append("MACD histogram pozitif — yükseliş momenti")
            else:
                reasons.append("MACD histogram negatif — düşüş momenti")

        adx = trend.get("adx")
        trend_dir = trend.get("trend", "sideways")
        if adx and adx > 25:
            if "up" in trend_dir:
                reasons.append(f"Güçlü yükseliş trendi (ADX: {adx:.1f})")
            elif "down" in trend_dir:
                reasons.append(f"Güçlü düşüş trendi (ADX: {adx:.1f})")
        elif adx and adx < 20:
            reasons.append(f"Zayıf trend / Yatay piyasa (ADX: {adx:.1f})")

        stoch_k = ind.get("stoch_k")
        if stoch_k:
            if stoch_k < 20:
                reasons.append(f"Stochastic ({stoch_k:.1f}) aşırı satım")
            elif stoch_k > 80:
                reasons.append(f"Stochastic ({stoch_k:.1f}) aşırı alım")

        return reasons

    def _combine_signals(self, sources: dict) -> dict:
        """Ağırlıklı sinyal birleştirme"""
        weights = SIGNAL_WEIGHTS.copy()
        total_weight = 0
        weighted_score = 0

        # Sentiment şu an yok, ağırlığını dağıt
        if "sentiment" not in sources or sources.get("sentiment", {}).get("error"):
            remaining = weights.pop("sentiment", 0.10)
            active_count = len([k for k in ["technical", "fundamental", "ml_prediction"] if k in weights])
            if active_count > 0:
                for key in ["technical", "fundamental", "ml_prediction"]:
                    if key in weights:
                        weights[key] += remaining / active_count

        # Ağırlıklı skor
        weight_map = {
            "technical": weights.get("technical", 0.45),
            "fundamental": weights.get("fundamental", 0.30),
            "ml": weights.get("ml_prediction", 0.25),
        }

        for source_key, weight in weight_map.items():
            source = sources.get(source_key, {})
            score = source.get("score", 50)
            if "error" not in source:
                weighted_score += score * weight
                total_weight += weight

        # Normalize
        if total_weight > 0:
            combined_score = int(weighted_score / total_weight)
        else:
            combined_score = 50

        # Sinyal belirleme
        combined_signal = self._score_to_signal(combined_score)

        # Güç (1-5 yıldız)
        if combined_score >= 80:
            strength = 5
        elif combined_score >= 70:
            strength = 4
        elif combined_score >= 60:
            strength = 3
        elif combined_score >= 40:
            strength = 2
        else:
            strength = 1

        # Kaynak uyumu kontrolü
        source_signals = [s.get("signal", "TUT") for s in sources.values() if "error" not in s]
        agreement = len(set(source_signals)) == 1
        agreement_pct = (
            max(source_signals.count(s) for s in set(source_signals)) / len(source_signals) * 100
            if source_signals else 0
        )

        # Ana gerekçe
        reasons = []
        for s in sources.values():
            if isinstance(s.get("reasons"), list):
                reasons.extend(s["reasons"])

        return {
            "signal": combined_signal,
            "score": combined_score,
            "strength": strength,
            "stars": "★" * strength + "☆" * (5 - strength),
            "confidence": round(agreement_pct, 1),
            "agreement": agreement,
            "reasons": reasons[:5],
            "weights_used": weight_map,
        }

    def scan_all(
        self,
        tickers: list[str],
        quick: bool = True,
    ) -> list[dict]:
        """Tüm hisseleri tara ve sinyal üret"""
        results = []

        for ticker in tickers:
            try:
                if quick:
                    # Hızlı tarama: sadece teknik
                    df = data_engine.get_stock_data(ticker, period="6mo")
                    if df.empty or len(df) < 30:
                        continue

                    ta = technical_analyzer.analyze(df)
                    score = ta.get("technical_score", 50)
                    signal = self._score_to_signal(score)

                    results.append({
                        "ticker": ticker,
                        "signal": signal,
                        "score": score,
                        "price": ta.get("current_price", 0),
                        "change_pct": ta.get("price_change_pct", 0),
                        "rsi": ta["indicators"].get("rsi_14"),
                        "trend": ta["trend"].get("trend"),
                        "adx": ta["trend"].get("adx"),
                        "source": "technical_only",
                    })
                else:
                    # Tam sinyal
                    signal = self.generate_signal(ticker)
                    combined = signal.get("combined", {})
                    results.append({
                        "ticker": ticker,
                        "signal": combined.get("signal", "TUT"),
                        "score": combined.get("score", 50),
                        "strength": combined.get("strength", 2),
                        "stars": combined.get("stars", "★★☆☆☆"),
                        "confidence": combined.get("confidence", 0),
                        "price": signal.get("risk", {}).get("current_price", 0),
                        "source": "combined",
                    })
            except Exception as e:
                logger.warning(f"Tarama hatası ({ticker}): {e}")
                continue

        # Skora göre sırala
        results.sort(key=lambda x: x.get("score", 0), reverse=True)
        return results


# Singleton
signal_generator = SignalGenerator()
