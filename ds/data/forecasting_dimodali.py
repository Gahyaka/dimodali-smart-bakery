"""
Daily Order Forecasting & Model Comparison Script
Toko Roti DimoDali — Capstone Project Asah 2026 (A26-CS039)
Disusun oleh: Paulus Pebrianto & Elvina (Data Science Specialist)
"""

import os
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

BASELINE_FEATURES = ["day_index", "month", "day_of_month"]
ENGINEERED_FEATURES = [
    "day_of_week",
    "is_weekend",
    "sin_dow",
    "cos_dow",
    "is_payday",
    "month",
    "lag_1",
    "lag_7",
    "rolling_mean_7",
    "rolling_std_7",
]
PAYDAY_DAYS = {1, 2, 3, 4, 5, 25, 26, 27, 28, 29, 30, 31}


def load_daily_orders(base_dir):
  """Load simulation CSVs and aggregate into a complete daily time series."""
  frames = []
  for fname in ("dummy_transactions.csv", "dummy_transactions_tambahan.csv"):
    fpath = os.path.join(base_dir, fname)
    if os.path.exists(fpath):
      frames.append(pd.read_csv(fpath))
  if not frames:
    raise FileNotFoundError(
        "Dataset transaksi simulasi tidak ditemukan di direktori kerja."
    )

  df = pd.concat(frames, ignore_index=True).drop_duplicates().copy()
  df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce")
  df = df.dropna(subset=["created_at"])

  daily = (
      df.groupby(df["created_at"].dt.normalize())
      .agg(
          orders=("order_id", "nunique"),
          revenue=("total_price", "sum"),
          quantity=("quantity", "sum"),
      )
      .sort_index()
  )
  full_idx = pd.date_range(daily.index.min(), daily.index.max(), freq="D")
  daily = daily.reindex(full_idx, fill_value=0)
  daily.index.name = "date"
  return daily


def build_features(daily):
  """Create calendar, lag, and rolling features strictly from past days."""
  feat = daily.copy()
  feat["day_index"] = np.arange(len(feat))
  feat["month"] = feat.index.month
  feat["day_of_month"] = feat.index.day
  feat["day_of_week"] = feat.index.dayofweek
  feat["is_weekend"] = (feat["day_of_week"] >= 5).astype(int)
  feat["sin_dow"] = np.sin(2 * np.pi * feat["day_of_week"] / 7.0)
  feat["cos_dow"] = np.cos(2 * np.pi * feat["day_of_week"] / 7.0)
  feat["is_payday"] = feat["day_of_month"].isin(PAYDAY_DAYS).astype(int)

  # Strict anti-leakage lag/rolling features using shift(1) and shift(7)
  past_orders = feat["orders"].shift(1)
  feat["lag_1"] = past_orders
  feat["lag_7"] = feat["orders"].shift(7)
  feat["rolling_mean_7"] = past_orders.rolling(7).mean()
  feat["rolling_std_7"] = past_orders.rolling(7).std()
  return feat.dropna().copy()


def compute_metrics(y_true, y_pred):
  """Compute regression/forecasting evaluation metrics."""
  mae = mean_absolute_error(y_true, y_pred)
  rmse = root_mean_squared_error(y_true, y_pred)
  mape = np.mean(np.abs((y_true - y_pred) / np.maximum(y_true, 1))) * 100.0
  r2 = r2_score(y_true, y_pred)
  return {"MAE": mae, "RMSE": rmse, "MAPE (%)": mape, "R2": r2}


def get_model_builders():
  """Return candidate regression models for comparison."""
  return {
      "Ridge Regression": lambda: make_pipeline(
          StandardScaler(), Ridge(alpha=1.0)
      ),
      "Random Forest": lambda: RandomForestRegressor(
          n_estimators=200, max_depth=6, random_state=42
      ),
      "Gradient Boosting": lambda: GradientBoostingRegressor(
          n_estimators=150, max_depth=3, learning_rate=0.05, random_state=42
      ),
  }


def evaluate_models(train_df, test_df):
  """Compare baseline vs feature-engineered performance across candidate models."""
  rows = []
  fitted_after_fe = {}
  test_predictions = {}

  # Naive lag-7 reference
  naive_metrics = compute_metrics(test_df["orders"], test_df["lag_7"])
  rows.append({
      "Model": "Naive Baseline (Lag-7)",
      "Feature Set": "Lag-7 Only",
      **naive_metrics,
  })

  for name, builder in get_model_builders().items():
    for feat_label, cols in (
        ("Baseline (Kalender)", BASELINE_FEATURES),
        ("After Feature Engineering", ENGINEERED_FEATURES),
    ):
      model = builder()
      model.fit(train_df[cols], train_df["orders"])
      preds = model.predict(test_df[cols])
      metrics = compute_metrics(test_df["orders"], preds)
      rows.append({
          "Model": name,
          "Feature Set": feat_label,
          **metrics,
      })
      if feat_label == "After Feature Engineering":
        fitted_after_fe[name] = model
        test_predictions[name] = preds

  results_df = pd.DataFrame(rows)
  return results_df, fitted_after_fe, test_predictions


def forecast_next_days(best_model, full_daily, horizon=7):
  """Generate recursive multi-step daily order forecasts for the next horizon."""
  history = list(full_daily["orders"].astype(float).values)
  last_date = full_daily.index.max()
  future_rows = []

  for step in range(1, horizon + 1):
    next_date = last_date + pd.Timedelta(days=step)
    dow = next_date.dayofweek
    row_features = pd.DataFrame([{
        "day_of_week": dow,
        "is_weekend": int(dow >= 5),
        "sin_dow": np.sin(2 * np.pi * dow / 7.0),
        "cos_dow": np.cos(2 * np.pi * dow / 7.0),
        "is_payday": int(next_date.day in PAYDAY_DAYS),
        "month": next_date.month,
        "lag_1": history[-1],
        "lag_7": history[-7],
        "rolling_mean_7": float(np.mean(history[-7:])),
        "rolling_std_7": float(np.std(history[-7:], ddof=1)),
    }])
    pred = float(max(0.0, best_model.predict(row_features)[0]))
    history.append(pred)
    future_rows.append({
        "date": next_date.date(),
        "day_name": next_date.day_name(),
        "predicted_orders": round(pred, 2),
        "predicted_orders_rounded": int(round(pred)),
    })
  return pd.DataFrame(future_rows)


def run_forecasting():
  """Execute full forecasting pipeline and print verification summary."""
  base_dir = os.path.dirname(os.path.abspath(__file__))
  daily = load_daily_orders(base_dir)
  feat_df = build_features(daily)

  split_idx = int(len(feat_df) * 0.8)
  train_df = feat_df.iloc[:split_idx].copy()
  test_df = feat_df.iloc[split_idx:].copy()

  print("=" * 72)
  print("1. RINGKASAN DATA & PEMBAGIAN KRONOLOGIS (TANPA DATA LEAKAGE)")
  print("=" * 72)
  print(
      f"Rentang historis penuh : {daily.index.min().date()} s.d."
      f" {daily.index.max().date()} ({len(daily)} hari)"
  )
  print(f"Total baris siap fitur : {len(feat_df)} hari (setelah lag_7)")
  print(
      f"Data Training (80%)    : {len(train_df)} hari"
      f" ({train_df.index.min().date()} s.d. {train_df.index.max().date()})"
  )
  print(
      f"Data Testing (20%)     : {len(test_df)} hari"
      f" ({test_df.index.min().date()} s.d. {test_df.index.max().date()})"
  )

  results_df, _, _ = evaluate_models(train_df, test_df)
  print("\n" + "=" * 72)
  print("2. EVALUASI FEATURE ENGINEERING & PERBANDINGAN MODEL (DATA TEST)")
  print("=" * 72)
  print(results_df.to_string(index=False, float_format=lambda x: f"{x:.4f}"))

  # Select best model on test RMSE (among engineered models)
  fe_only = results_df[
      results_df["Feature Set"] == "After Feature Engineering"
  ].sort_values("RMSE")
  best_name = fe_only.iloc[0]["Model"]
  best_rmse = fe_only.iloc[0]["RMSE"]
  best_mae = fe_only.iloc[0]["MAE"]
  print(
      f"\nModel Terbaik (Test RMSE terendah): {best_name} "
      f"(MAE={best_mae:.4f}, RMSE={best_rmse:.4f})"
  )

  # Refit best model on full historical data for 7-day forward forecast
  final_model = get_model_builders()[best_name]()
  final_model.fit(feat_df[ENGINEERED_FEATURES], feat_df["orders"])
  forecast_df = forecast_next_days(final_model, daily, horizon=7)

  print("\n" + "=" * 72)
  print("3. PROYEKSI PESANAN HARIAN 7 HARI KE DEPAN (DATA SIMULASI)")
  print("=" * 72)
  print(forecast_df.to_string(index=False))

  print("\n" + "=" * 72)
  print("4. KETERBATASAN MODEL")
  print("=" * 72)
  print(
      "- Dilatih pada data transaksi simulasi 362 hari (bukan data riil POS"
      " UMKM)."
  )
  print(
      "- Belum memasukkan variabel eksternal seperti hari libur nasional,"
      " Ramadan/Lebaran, atau promo mendadak."
  )
  print(
      "- Akurasi optimal untuk horison jangka pendek (1-7 hari) dan perlu"
      " kalibrasi ulang setelah data transaksi riil terkumpul."
  )


if __name__ == "__main__":
  run_forecasting()
