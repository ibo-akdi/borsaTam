"""
ML Tahmin Modelleri — XGBoost baseline sınıflandırıcı
"""
import pandas as pd
import numpy as np
from typing import Optional
import logging
import pickle
from pathlib import Path

from sklearn.model_selection import TimeSeriesSplit
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import classification_report, accuracy_score
from xgboost import XGBClassifier

from core.data_engine import data_engine
from core.feature_engineering import feature_engineer

logger = logging.getLogger(__name__)

MODEL_DIR = Path(__file__).parent.parent / "data" / "models"
MODEL_DIR.mkdir(parents=True, exist_ok=True)


class MLPredictor:
    """ML tabanlı tahmin motoru — XGBoost Baseline"""

    def __init__(self):
        self.models: dict[str, XGBClassifier] = {}
        self.scalers: dict[str, StandardScaler] = {}
        self.feature_columns: list[str] = []

    def _prepare_features(self, df: pd.DataFrame) -> tuple[pd.DataFrame, Optional[pd.Series]]:
        """Feature hazırlığı"""
        featured = feature_engineer.build_features(df, for_ml=True)

        # Gereksiz sütunları çıkar
        drop_cols = ["ticker", "open", "high", "low", "close", "volume"]
        feature_cols = [c for c in featured.columns if c not in drop_cols + ["target"]]

        # NaN'ları temizle
        featured = featured.dropna(subset=feature_cols)

        X = featured[feature_cols]
        y = featured["target"] if "target" in featured.columns else None

        self.feature_columns = feature_cols
        return X, y

    def train(
        self,
        ticker: str,
        period: str = "2y",
        n_splits: int = 5,
    ) -> dict:
        """Modeli eğit"""
        logger.info(f"Model eğitimi: {ticker}")

        # Veri çek
        df = data_engine.get_stock_data(ticker, period=period)
        if df.empty or len(df) < 100:
            return {"error": f"Yetersiz veri: {len(df)} bar"}

        # Feature hazırlığı
        X, y = self._prepare_features(df)

        if y is None or X.empty:
            return {"error": "Feature hazırlığı başarısız"}

        # Son 5 günü tahmin seti olarak ayır (target NaN olacak)
        valid_mask = y.notna()
        X_valid = X[valid_mask]
        y_valid = y[valid_mask]

        if len(X_valid) < 50:
            return {"error": f"Eğitim verisi yetersiz: {len(X_valid)}"}

        # Scaling
        scaler = StandardScaler()
        X_scaled = pd.DataFrame(
            scaler.fit_transform(X_valid),
            index=X_valid.index,
            columns=X_valid.columns,
        )

        # Time Series Cross Validation
        tscv = TimeSeriesSplit(n_splits=n_splits)
        scores = []
        best_model = None
        best_score = 0

        for fold, (train_idx, val_idx) in enumerate(tscv.split(X_scaled)):
            X_train = X_scaled.iloc[train_idx]
            y_train = y_valid.iloc[train_idx]
            X_val = X_scaled.iloc[val_idx]
            y_val = y_valid.iloc[val_idx]

            model = XGBClassifier(
                n_estimators=200,
                max_depth=6,
                learning_rate=0.05,
                subsample=0.8,
                colsample_bytree=0.8,
                reg_alpha=0.1,
                reg_lambda=1.0,
                eval_metric="mlogloss",
                use_label_encoder=False,
                random_state=42,
                verbosity=0,
            )

            model.fit(
                X_train, y_train,
                eval_set=[(X_val, y_val)],
                verbose=False,
            )

            y_pred = model.predict(X_val)
            acc = accuracy_score(y_val, y_pred)
            scores.append(acc)

            if acc > best_score:
                best_score = acc
                best_model = model

        # En iyi modeli kaydet
        self.models[ticker] = best_model
        self.scalers[ticker] = scaler

        # Model dosyasına kaydet
        model_path = MODEL_DIR / f"{ticker}_xgb.pkl"
        with open(model_path, "wb") as f:
            pickle.dump({"model": best_model, "scaler": scaler, "features": self.feature_columns}, f)

        # Feature importance
        importance = dict(zip(self.feature_columns, best_model.feature_importances_))
        top_features = sorted(importance.items(), key=lambda x: x[1], reverse=True)[:10]

        # Son validation raporı
        y_pred_final = best_model.predict(X_scaled.iloc[-len(X_scaled) // n_splits:])
        y_true_final = y_valid.iloc[-len(X_scaled) // n_splits:]

        return {
            "ticker": ticker,
            "status": "success",
            "cv_scores": [round(s, 4) for s in scores],
            "mean_accuracy": round(np.mean(scores), 4),
            "best_accuracy": round(best_score, 4),
            "total_samples": len(X_valid),
            "top_features": [{"feature": f, "importance": round(float(imp), 4)} for f, imp in top_features],
            "class_distribution": {
                "SAT (0)": int((y_valid == 0).sum()),
                "TUT (1)": int((y_valid == 1).sum()),
                "AL (2)": int((y_valid == 2).sum()),
            },
        }

    def predict(self, ticker: str, period: str = "1y") -> dict:
        """Tahmin yap"""
        # Model yükle
        model = self.models.get(ticker)
        scaler = self.scalers.get(ticker)

        if model is None:
            # Dosyadan yükle
            model_path = MODEL_DIR / f"{ticker}_xgb.pkl"
            if model_path.exists():
                with open(model_path, "rb") as f:
                    data = pickle.load(f)
                    model = data["model"]
                    scaler = data["scaler"]
                    self.feature_columns = data["features"]
                    self.models[ticker] = model
                    self.scalers[ticker] = scaler
            else:
                # Eğitim yap
                train_result = self.train(ticker)
                if "error" in train_result:
                    return train_result
                model = self.models.get(ticker)
                scaler = self.scalers.get(ticker)

        if model is None or scaler is None:
            return {"error": "Model bulunamadı"}

        # Veri çek ve feature hazırla
        df = data_engine.get_stock_data(ticker, period=period)
        if df.empty:
            return {"error": "Veri bulunamadı"}

        featured = feature_engineer.build_features(df, for_ml=False)

        # Feature sütunlarını seç
        available_cols = [c for c in self.feature_columns if c in featured.columns]
        missing_cols = [c for c in self.feature_columns if c not in featured.columns]

        if len(available_cols) < len(self.feature_columns) * 0.8:
            return {"error": f"Yetersiz feature: {len(available_cols)}/{len(self.feature_columns)}"}

        # Eksik feature'ları 0 ile doldur
        for col in missing_cols:
            featured[col] = 0

        X = featured[self.feature_columns].iloc[[-1]]
        X = X.fillna(0)

        # Scale
        X_scaled = pd.DataFrame(
            scaler.transform(X),
            columns=self.feature_columns,
        )

        # Tahmin
        prediction = int(model.predict(X_scaled)[0])
        probabilities = model.predict_proba(X_scaled)[0]

        label_map = {0: "SAT", 1: "TUT", 2: "AL"}
        confidence = float(max(probabilities))

        # Feature importance ile açıklama
        importance = dict(zip(self.feature_columns, model.feature_importances_))
        top_features = sorted(importance.items(), key=lambda x: x[1], reverse=True)[:5]

        current_price = float(df["close"].iloc[-1])

        return {
            "ticker": ticker,
            "prediction": label_map.get(prediction, "TUT"),
            "prediction_code": prediction,
            "confidence": round(confidence * 100, 1),
            "probabilities": {
                "SAT": round(float(probabilities[0]) * 100, 1),
                "TUT": round(float(probabilities[1]) * 100, 1),
                "AL": round(float(probabilities[2]) * 100, 1),
            },
            "current_price": current_price,
            "top_factors": [
                {"feature": f, "importance": round(float(imp), 4)}
                for f, imp in top_features
            ],
            "model_type": "XGBoost",
        }

    def batch_predict(self, tickers: list[str]) -> list[dict]:
        """Birden fazla hisse için tahmin"""
        results = []
        for ticker in tickers:
            try:
                pred = self.predict(ticker)
                results.append(pred)
            except Exception as e:
                logger.error(f"Batch predict hatası ({ticker}): {e}")
                results.append({"ticker": ticker, "error": str(e)})
        return results


# Singleton
ml_predictor = MLPredictor()
