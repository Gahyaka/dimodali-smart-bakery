"""
Exploratory Data Analysis (EDA) & Data Wrangling Script
Toko Roti DimoDali — Capstone Project Asah 2026 (A26-CS039)
Disusun oleh: Paulus Pebrianto & Elvina (Data Science Specialist)
"""

import json
import os
import numpy as np
import pandas as pd


def format_rp(amount):
  """Format integer/float Rupiah values with Indonesian dot separators."""
  return f"Rp {amount:,.0f}".replace(",", ".")


def load_datasets(base_dir):
  """Load primary simulation CSVs and menu catalog using relative paths."""
  csv_files = [
      "dummy_transactions.csv",
      "dummy_transactions_tambahan.csv",
  ]
  frames = []
  for fname in csv_files:
    fpath = os.path.join(base_dir, fname)
    if os.path.exists(fpath):
      part = pd.read_csv(fpath)
      part["source_file"] = fname
      frames.append(part)
      print(f"Loaded {fname}: {len(part):,} baris")

  if not frames:
    raise FileNotFoundError(
        "File dataset transaksi simulasi tidak ditemukan di direktori kerja."
    )

  df = pd.concat(frames, ignore_index=True)

  catalog_path = os.path.join(base_dir, "menu_catalog.json")
  with open(catalog_path, "r", encoding="utf-8") as f:
    catalog = json.load(f)

  return df, catalog


def wrangle_transactions(df):
  """Run Assessing and Cleaning steps (CRISP-DM Data Preparation)."""
  print("\n--- Data Assessing ---")
  print(f"Total baris gabungan : {len(df):,}")
  print(f"Jumlah kolom         : {df.shape[1]}")
  print(f"Jumlah order unik    : {df['order_id'].nunique():,}")
  print(f"Baris duplikat penuh : {df.duplicated().sum()}")
  print(f"Order ID duplikat    : {df['order_id'].duplicated().sum()}")
  print("Missing values per kolom:")
  print(df.isna().sum().to_string())

  # Cleaning & type standardization
  df_clean = df.drop_duplicates().copy()
  df_clean["created_at"] = pd.to_datetime(
      df_clean["created_at"], errors="coerce"
  )
  df_clean = df_clean.dropna(subset=["created_at"]).copy()

  for col in ("quantity", "unit_price", "total_price"):
    df_clean[col] = (
        pd.to_numeric(df_clean[col], errors="coerce").fillna(0).astype(int)
    )

  price_mismatch = (
      df_clean["quantity"] * df_clean["unit_price"] != df_clean["total_price"]
  ).sum()
  print(f"Ketidaksesuaian (qty * unit_price != total_price): {price_mismatch}")

  df_clean["hour"] = df_clean["created_at"].dt.hour
  df_clean["date"] = df_clean["created_at"].dt.date
  df_clean["year_month"] = df_clean["created_at"].dt.strftime("%Y-%m")
  df_clean["day_name"] = df_clean["created_at"].dt.day_name()
  df_clean["is_dp_50"] = df_clean["total_price"] >= 1_000_000

  print(
      "Rentang tanggal bersih:"
      f" {df_clean['date'].min()} s.d. {df_clean['date'].max()}"
  )
  return df_clean


def run_eda():
  """Execute full EDA answering the 4 DimoDali business questions."""
  base_dir = os.path.dirname(os.path.abspath(__file__))

  print("=" * 64)
  print("1. LOADING DATASET & KAMUS MENU (DATA SIMULASI)")
  print("=" * 64)
  df_raw, catalog = load_datasets(base_dir)
  print(f"Data Katalog Menu    : {len(catalog['catalog'])} produk terdaftar")

  print("\n" + "=" * 64)
  print("2. DATA WRANGLING (ASSESSING & CLEANING)")
  print("=" * 64)
  df = wrangle_transactions(df_raw)

  total_rev_all = df["total_price"].sum()
  total_orders_all = df["order_id"].nunique()
  aov_all = total_rev_all / total_orders_all if total_orders_all else 0

  print("\nRingkasan KPI Data Simulasi:")
  print(f" - Nilai Checkout Tercatat : {format_rp(total_rev_all)}")
  print(f" - Total Pesanan           : {total_orders_all:,}")
  print(f" - Rata-rata Checkout (AOV): {format_rp(aov_all)}")

  print("\n" + "=" * 64)
  print("3. PERTANYAAN BISNIS #1: PRODUK TERLARIS & KONTRIBUSI KATEGORI")
  print("=" * 64)
  qty_by_item = (
      df.groupby(["item_name", "category"])["quantity"]
      .sum()
      .sort_values(ascending=False)
      .head(5)
  )
  print("Top 5 Produk Terlaris (Unit Terjual):")
  for idx, (k, val) in enumerate(qty_by_item.items(), 1):
    print(f" {idx}. {k[0]} [{k[1]}]: {val:,} pcs/box")

  rev_by_item = (
      df.groupby(["item_name", "category"])["total_price"]
      .sum()
      .sort_values(ascending=False)
      .head(5)
  )
  print("\nTop 5 Produk Penyumbang Nilai Checkout Tertinggi:")
  for idx, (k, val) in enumerate(rev_by_item.items(), 1):
    print(f" {idx}. {k[0]} [{k[1]}]: {format_rp(val)}")

  cat_summary = (
      df.groupby("category")
      .agg(
          nilai_checkout=("total_price", "sum"),
          total_unit=("quantity", "sum"),
          transaksi=("order_id", "nunique"),
      )
      .sort_values(by="nilai_checkout", ascending=False)
  )
  cat_summary["persentase_%"] = (
      cat_summary["nilai_checkout"] / total_rev_all * 100
  ).round(2)
  print("\nKomposisi Kategori Produk:")
  print(cat_summary.to_string())

  print("\n" + "=" * 64)
  print("4. PERTANYAAN BISNIS #2: JAM RAMAI & TREN BULANAN (WIB)")
  print("=" * 64)
  hourly = df.groupby("hour")["order_id"].nunique()
  print("Frekuensi Pesanan Berdasarkan Jam (WIB):")
  for h, cnt in hourly.items():
    print(f" - Jam {h:02d}.00 WIB: {cnt} transaksi")

  pagi = df[df["hour"] == 7]["order_id"].nunique()
  sore = df[(df["hour"] >= 16) & (df["hour"] <= 18)]["order_id"].nunique()
  print(f"\nPuncak Pagi (07.00 - 07.59 WIB) : {pagi} transaksi")
  print(f"Puncak Sore (16.00 - 18.59 WIB) : {sore} transaksi")

  monthly = (
      df.groupby("year_month")
      .agg(
          jumlah_order=("order_id", "nunique"),
          nilai_checkout=("total_price", "sum"),
      )
      .sort_index()
  )
  print("\nTren Bulanan:")
  print(monthly.to_string())

  print("\n" + "=" * 64)
  print("5. PERTANYAAN BISNIS #3: NILAI KERANJANG (AOV) & KEWAJIBAN DP 50%")
  print("=" * 64)
  for ch in sorted(df["channel"].dropna().unique()):
    sub = df[df["channel"] == ch]
    rev = sub["total_price"].sum()
    orders = sub["order_id"].nunique()
    aov = rev / orders if orders > 0 else 0
    print(
        f" - Channel {ch.upper():<7}: {orders:,} transaksi | "
        f"{format_rp(rev)} | AOV {format_rp(aov)}"
    )

  dp_orders = df[df["is_dp_50"]]["order_id"].nunique()
  dp_pct = dp_orders / total_orders_all * 100 if total_orders_all else 0
  print(
      f" - Pesanan Wajib DP 50% (>= Rp 1 Juta): {dp_orders} dari"
      f" {total_orders_all:,} transaksi ({dp_pct:.2f}%)"
  )

  print("\n" + "=" * 64)
  print("6. PERTANYAAN BISNIS #4: ANALISIS PAKET SNACK BOX")
  print("=" * 64)
  sb_orders = df[df["category"] == "Paket Snack Box"]
  sb_dist = (
      sb_orders.groupby("item_name")["quantity"]
      .sum()
      .sort_values(ascending=False)
  )
  sb_total_box = sb_dist.sum()
  print(
      f"Total Transaksi Paket Snack Box: {len(sb_orders):,} transaksi"
      f" ({sb_total_box:,} box terjual)"
  )
  for idx, (name, q) in enumerate(sb_dist.items(), 1):
    pct = (q / sb_total_box * 100) if sb_total_box > 0 else 0
    print(f" {idx}. {name}: {q:,} box ({pct:.1f}%)")


if __name__ == "__main__":
  run_eda()
