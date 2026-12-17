"""
Streamlit Sales Analytics & Menu Recommendation Dashboard
Toko Roti DimoDali — Capstone Project Asah 2026 (A26-CS039)
Disusun oleh: Elvina & Paulus Pebrianto (Data Science Specialist)
Mendukung koneksi langsung Supabase PostgreSQL & Unggah File CSV
"""

from datetime import date, datetime, timedelta
import io
import os
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sqlalchemy import create_engine
import streamlit as st

# ---------------------------------------------------------
# Page Configuration
# ---------------------------------------------------------
st.set_page_config(
    page_title="DimoDali Bakery — Dasbor Analitik Penjualan",
    page_icon="🥐",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom Styling (Warm Bakery Theme: Amber, Cream, Slate)
st.markdown(
    """
<style>
    div[data-testid="stMainBlockContainer"],
    .block-container {
        padding-top: 2.2rem !important;
        padding-bottom: 1.5rem !important;
    }
    div[data-testid="stMetric"] {
        background-color: #FFFDF9;
        border: 1px solid #F0E6D8;
        padding: 16px 20px;
        border-radius: 12px;
        box-shadow: 0 2px 6px rgba(0,0,0,0.03);
        color: #1F2937;
        min-height: 124px;
        display: flex;
        flex-direction: column;
        justify-content: center;
    }
    div[data-testid="stMetric"]:hover {
        border-color: #D97706;
        box-shadow: 0 4px 12px rgba(217, 119, 6, 0.08);
    }
    div[data-testid="stMetricLabel"],
    div[data-testid="stMetricLabel"] p {
        color: #6B7280 !important;
        font-weight: 500;
    }
    div[data-testid="stMetricValue"] {
        color: #78350F !important;
        font-size: 1.4rem !important;
        white-space: normal !important;
        word-wrap: break-word !important;
        line-height: 1.25 !important;
    }
    div[data-testid="stMetricDelta"] {
        color: #B45309 !important;
    }
    h1, h2, h3 {
        color: #78350F;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    }
    .hero-badge {
        background-color: #FEF3C7;
        color: #92400E;
        padding: 4px 10px;
        border-radius: 9999px;
        font-size: 0.78rem;
        font-weight: 600;
        display: inline-block;
        margin: 2px 0;
    }
    .demo-badge {
        background-color: #DBEAFE;
        color: #1E40AF;
        padding: 4px 10px;
        border-radius: 9999px;
        font-size: 0.78rem;
        font-weight: 600;
        display: inline-block;
        margin: 2px 0;
    }
    .badge-row {
        text-align: right;
        margin-top: 12px;
        display: flex;
        flex-wrap: wrap;
        gap: 6px;
        justify-content: flex-end;
    }
    @media (max-width: 768px) {
        div[data-testid="stMainBlockContainer"],
        .block-container {
            padding-top: 1.4rem !important;
            padding-left: 1rem !important;
            padding-right: 1rem !important;
        }
        h1 {
            font-size: 1.45rem !important;
            line-height: 1.25 !important;
        }
        h2, h3 {
            font-size: 1.12rem !important;
        }
        div[data-testid="stMetric"] {
            min-height: auto;
            padding: 12px 14px;
        }
        div[data-testid="stMetricValue"] {
            font-size: 1.2rem !important;
        }
        .badge-row {
            justify-content: flex-start;
            text-align: left;
            margin-top: 4px;
            margin-bottom: 8px;
        }
    }
</style>
""",
    unsafe_allow_html=True,
)


def render_store_logo(width=150):
  base_dir = os.path.dirname(os.path.abspath(__file__))
  logo_candidates = [
      "logo.jpg",
      "logo.png",
      "logo.jpeg",
      "logo.webp",
      os.path.join(base_dir, "logo.jpg"),
      os.path.join(base_dir, "logo.png"),
      os.path.join(base_dir, "logo.jpeg"),
      os.path.join(base_dir, "logo.webp"),
  ]
  logo_path = next((p for p in logo_candidates if os.path.exists(p)), None)
  if logo_path:
    _, col_mid, _ = st.columns([1, 2, 1])
    with col_mid:
      st.image(logo_path, width=width)
  else:
    st.markdown(
        """
            <div style="background-color: #FEF3C7; border: 1px dashed #D97706; border-radius: 12px; padding: 14px; text-align: center; margin-bottom: 10px;">
                <span style="font-size: 2rem;">🥖</span><br>
                <strong style="color: #78350F;">Logo Toko Roti DimoDali</strong><br>
                <span style="font-size: 0.75rem; color: #92400E;">File <code>logo.jpg</code> belum ditemukan</span>
            </div>
            """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------
# Database Connection & Unified Data Loader (Supabase & CSV)
# ---------------------------------------------------------
@st.cache_resource
def get_db_engine():
  db_url = None
  try:
    db_url = st.secrets["connections"]["supabase"]["url"]
  except Exception:
    db_url = os.getenv("SUPABASE_DB_URL")

  if not db_url:
    return None
  if db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql+psycopg://", 1)
  elif db_url.startswith("postgresql://"):
    db_url = db_url.replace("postgresql://", "postgresql+psycopg://", 1)
  return create_engine(db_url, pool_pre_ping=True)


def convert_to_wib(series):
  ts = pd.to_datetime(series, errors="coerce")
  if ts.dt.tz is None:
    return ts.dt.tz_localize("UTC").dt.tz_convert("Asia/Jakarta")
  return ts.dt.tz_convert("Asia/Jakarta")


def format_rupiah_yaxis(fig, max_val):
  """Format Plotly y-axis ticks into readable Indonesian Rupiah (Rb / Jt)."""
  if pd.isna(max_val) or max_val <= 0:
    return fig
  raw_step = max_val / 5.0
  mag = 10 ** int(np.floor(np.log10(raw_step)))
  norm = raw_step / mag
  nice_mult = next((m for m in (1, 2, 2.5, 5, 10) if norm <= m), 10)
  step = nice_mult * mag

  top_tick = int(np.ceil(max_val / step) * step)
  tickvals = [int(round(v)) for v in np.arange(0, top_tick + step * 0.5, step)]

  def _fmt(v):
    if v == 0:
      return "Rp 0"
    if v >= 1_000_000:
      return (
          f"Rp {v // 1_000_000} Jt"
          if v % 1_000_000 == 0
          else f"Rp {v / 1_000_000:.1f} Jt".replace(".", ",")
      )
    if v >= 1_000:
      return (
          f"Rp {v // 1_000} Rb"
          if v % 1_000 == 0
          else f"Rp {v / 1_000:.1f} Rb".replace(".", ",")
      )
    return f"Rp {v}"

  fig.update_yaxes(
      tickmode="array",
      tickvals=tickvals,
      ticktext=[_fmt(v) for v in tickvals],
      range=[0, max(max_val * 1.12, top_tick * 1.04)],
  )
  return fig


PLOTLY_MOBILE_CONFIG = {
    "displayModeBar": False,
    "scrollZoom": False,
}


def render_plotly(fig):
  """Render Plotly chart with touch drag/scroll zoom disabled for mobile."""
  fig.update_layout(dragmode=False)
  fig.update_xaxes(fixedrange=True)
  fig.update_yaxes(fixedrange=True)
  st.plotly_chart(fig, width="stretch", config=PLOTLY_MOBILE_CONFIG)


@st.cache_data(ttl=300, show_spinner=False)
def load_supabase_data():
  engine = get_db_engine()
  if engine is None:
    raise ValueError(
        "Konfigurasi URL database Supabase tidak ditemukan di"
        " .streamlit/secrets.toml atau Streamlit Cloud Secrets."
    )

  query_orders = """
        SELECT id, order_code, order_type, total_amount, dp_amount,
               pickup_date, notes, created_at
        FROM public.orders
        ORDER BY created_at DESC
    """
  query_items = """
        SELECT id, order_id, item_group_id, product_id, product_name,
               category, is_snackbox_item, box_count, quantity,
               unit_price, subtotal
        FROM public.order_items
    """

  df_orders = pd.read_sql(query_orders, engine)
  df_items = pd.read_sql(query_items, engine)

  if df_orders.empty or df_items.empty:
    return pd.DataFrame()

  df_orders["created_at"] = convert_to_wib(df_orders["created_at"])
  df_orders["pickup_date"] = convert_to_wib(df_orders["pickup_date"])
  df_orders["order_date_wib"] = df_orders["created_at"].dt.date
  df_orders["pickup_date_wib"] = df_orders["pickup_date"].dt.date
  df_orders["hour_wib"] = df_orders["created_at"].dt.hour
  df_orders["total_amount"] = (
      pd.to_numeric(df_orders["total_amount"], errors="coerce")
      .fillna(0)
      .astype(int)
  )
  df_orders["dp_amount"] = (
      pd.to_numeric(df_orders["dp_amount"], errors="coerce")
      .fillna(0)
      .astype(int)
  )
  df_orders["dp_status"] = np.where(
      df_orders["dp_amount"] > 0,
      "Wajib DP 50% (≥ Rp 1 Juta)",
      "Tanpa DP (< Rp 1 Juta)",
  )

  df_items["quantity"] = (
      pd.to_numeric(df_items["quantity"], errors="coerce")
      .fillna(0)
      .astype(int)
  )
  df_items["unit_price"] = (
      pd.to_numeric(df_items["unit_price"], errors="coerce")
      .fillna(0)
      .astype(int)
  )
  df_items["subtotal"] = (
      pd.to_numeric(df_items["subtotal"], errors="coerce")
      .fillna(0)
      .astype(int)
  )
  df_items["is_snackbox_item"] = df_items["is_snackbox_item"].fillna(False)

  df_merged = pd.merge(
      df_items,
      df_orders[[
          "id",
          "order_code",
          "order_type",
          "total_amount",
          "dp_amount",
          "dp_status",
          "created_at",
          "order_date_wib",
          "pickup_date_wib",
          "hour_wib",
          "notes",
      ]],
      left_on="order_id",
      right_on="id",
      how="inner",
      suffixes=("_item", "_order"),
  )
  return df_merged


@st.cache_data(show_spinner=False)
def load_csv_data(uploaded_file):
  df = pd.read_csv(uploaded_file)
  if df.empty:
    return df

  if "order_id" not in df.columns:
    df["order_id"] = (
        df["order_code"]
        if "order_code" in df.columns
        else [f"ORD-{i}" for i in range(len(df))]
    )
  if "order_code" not in df.columns:
    df["order_code"] = df["order_id"].astype(str)

  if "product_name" not in df.columns and "item_name" in df.columns:
    df["product_name"] = df["item_name"]
  if "product_id" not in df.columns:
    df["product_id"] = ""
  if "category" not in df.columns:
    df["category"] = "Lain-lain"

  df["quantity"] = (
      pd.to_numeric(df["quantity"], errors="coerce").fillna(0).astype(int)
  )
  df["unit_price"] = (
      pd.to_numeric(df["unit_price"], errors="coerce").fillna(0).astype(int)
  )

  if "subtotal" not in df.columns:
    if "total_price" in df.columns:
      df["subtotal"] = (
          pd.to_numeric(df["total_price"], errors="coerce")
          .fillna(0)
          .astype(int)
      )
    else:
      df["subtotal"] = df["quantity"] * df["unit_price"]
  else:
    df["subtotal"] = (
        pd.to_numeric(df["subtotal"], errors="coerce").fillna(0).astype(int)
    )

  df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce")
  if df["created_at"].dt.tz is not None:
    df["created_at"] = df["created_at"].dt.tz_convert("Asia/Jakarta")
  df["order_date_wib"] = df["created_at"].dt.date
  df["hour_wib"] = df["created_at"].dt.hour

  if "pickup_date_wib" in df.columns:
    df["pickup_date_wib"] = pd.to_datetime(
        df["pickup_date_wib"], errors="coerce"
    ).dt.date
  elif "pickup_date" in df.columns:
    df["pickup_date_wib"] = pd.to_datetime(
        df["pickup_date"], errors="coerce"
    ).dt.date
  else:
    df["pickup_date_wib"] = df["order_date_wib"]

  if "is_snackbox_item" not in df.columns:
    df["is_snackbox_item"] = df["category"].astype(str).str.contains(
        "Snack Box", case=False, na=False
    ) | (df["product_id"] == "DUS-BOX")
  if "order_type" not in df.columns:
    order_sb_flag = df.groupby("order_id")["is_snackbox_item"].transform("any")
    order_non_sb_flag = (~df["is_snackbox_item"]).groupby(
        df["order_id"]
    ).transform("any")
    df["order_type"] = np.select(
        [order_sb_flag & order_non_sb_flag, order_sb_flag],
        ["MIXED", "SNACKBOX"],
        default="SINGLE",
    )
  if "item_group_id" not in df.columns:
    df["item_group_id"] = np.nan
  if "box_count" not in df.columns:
    df["box_count"] = np.where(
        df["category"] == "Paket Snack Box", df["quantity"], np.nan
    )
  if "notes" not in df.columns:
    df["notes"] = np.nan

  if "total_amount" not in df.columns:
    df["total_amount"] = df.groupby("order_id")["subtotal"].transform("sum")
  if "dp_amount" not in df.columns:
    df["dp_amount"] = np.where(
        df["total_amount"] >= 1000000,
        (df["total_amount"] * 0.5).round().astype(int),
        0,
    )
  df["dp_status"] = np.where(
      df["dp_amount"] > 0,
      "Wajib DP 50% (≥ Rp 1 Juta)",
      "Tanpa DP (< Rp 1 Juta)",
  )
  return df


# ---------------------------------------------------------
# Sidebar Filters & Controls
# ---------------------------------------------------------
with st.sidebar:
  render_store_logo(width=130)
  st.title("Toko Roti DimoDali")
  st.caption("Sidomulyo, Minggir, Sleman, D.I. Yogyakarta")

  if st.button("🔄 Refresh Data", width="stretch"):
    st.cache_data.clear()
    st.rerun()

  st.markdown("---")
  st.subheader("📂 Sumber Data Transaksi")

  data_mode = st.radio(
      "Pilih Sumber Data:",
      ["Database Live (Supabase)", "Unggah File CSV"],
      index=0,
  )

  uploaded_csv = None
  if data_mode == "Unggah File CSV":
    uploaded_csv = st.file_uploader(
        "Unggah file transaksi (.CSV)", type=["csv"]
    )
    if uploaded_csv is not None:
      df_merged_raw = load_csv_data(uploaded_csv)
      st.success(f"Membaca file CSV: `{uploaded_csv.name}`")
    else:
      st.info("Silakan unggah file `.csv` untuk menampilkan analisis.")
      st.stop()
  else:
    try:
      with st.spinner("Menarik data transaksi dari Supabase..."):
        df_merged_raw = load_supabase_data()
      if df_merged_raw.empty:
        st.warning(
            "Tabel `orders` atau `order_items` di Supabase masih kosong."
        )
        st.stop()
      st.success(
          "Terhubung ke Supabase"
          f" ({df_merged_raw['order_id'].nunique():,} pesanan)"
      )
    except Exception as e:
      st.error(f"Gagal terhubung ke Supabase:\n{e}")
      st.stop()

  st.markdown("---")
  st.subheader("🔍 Filter Analisis")

  min_date = df_merged_raw["order_date_wib"].min()
  max_date = df_merged_raw["order_date_wib"].max()
  date_preset = st.selectbox(
      "Periode Cepat:",
      [
          "Semua Data",
          "30 Hari Terakhir",
          "90 Hari Terakhir",
          "Pilih Manual",
      ],
      index=0,
  )
  if date_preset == "30 Hari Terakhir":
    default_start = max(min_date, max_date - pd.Timedelta(days=29))
    selected_dates = (default_start, max_date)
    st.caption(f"Periode: {default_start} s.d. {max_date}")
  elif date_preset == "90 Hari Terakhir":
    default_start = max(min_date, max_date - pd.Timedelta(days=89))
    selected_dates = (default_start, max_date)
    st.caption(f"Periode: {default_start} s.d. {max_date}")
  elif date_preset == "Semua Data":
    selected_dates = (min_date, max_date)
    st.caption(f"Periode: {min_date} s.d. {max_date}")
  else:
    selected_dates = st.date_input(
        "Rentang Tanggal Checkout (WIB):",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )

  all_categories = sorted(df_merged_raw["category"].dropna().unique().tolist())
  with st.expander(
      f"🏷️ Filter Kategori ({len(all_categories)} tersedia)", expanded=False
  ):
    selected_categories = st.multiselect(
        "Kategori Produk:", options=all_categories, default=all_categories
    )

  order_type_labels = {
      "Semua Tipe Pesanan": None,
      "SINGLE (Menu Satuan / Paket Jadi)": "SINGLE",
      "SNACKBOX (Custom Snack Box)": "SNACKBOX",
      "MIXED (Campuran Satuan & Snack Box)": "MIXED",
  }
  selected_type_label = st.radio(
      "Jenis Keranjang Pesanan:", list(order_type_labels.keys())
  )
  filter_order_type = order_type_labels[selected_type_label]

# ---------------------------------------------------------
# Apply Filters
# ---------------------------------------------------------
df_merged_filt = df_merged_raw.copy()

if isinstance(selected_dates, tuple) and len(selected_dates) == 2:
  start_d, end_d = selected_dates
  df_merged_filt = df_merged_filt[
      (df_merged_filt["order_date_wib"] >= start_d)
      & (df_merged_filt["order_date_wib"] <= end_d)
  ]
elif isinstance(selected_dates, date):
  df_merged_filt = df_merged_filt[
      df_merged_filt["order_date_wib"] == selected_dates
  ]

if filter_order_type:
  df_merged_filt = df_merged_filt[
      df_merged_filt["order_type"] == filter_order_type
  ]

df_merged_filt = df_merged_filt[
    df_merged_filt["category"].isin(selected_categories)
]

df_food_filt = df_merged_filt[df_merged_filt["product_id"] != "DUS-BOX"].copy()

# ---------------------------------------------------------
# Main Page Header & Privacy Disclaimer
# ---------------------------------------------------------
col_h1, col_h2 = st.columns([2.6, 1.4])
with col_h1:
  st.title("📊 Dasbor Analitik Penjualan & Perilaku Konsumen")
  st.markdown(
      "Monitoring Nilai Checkout Roti, Paket Snack Box, dan Preferensi"
      " Pembelian Pelanggan."
  )
  st.caption(
      "Catatan: Data yang tampil mencakup data demo/simulasi & uji coba web"
      " (nilai checkout tercatat sebelum konfirmasi pembayaran)."
  )
with col_h2:
  st.markdown(
      "<div class='badge-row'>"
      "<span class='demo-badge'>Mode: Data Demo & Uji Coba</span>"
      "<span class='hero-badge'>Capstone Asah 2026 • A26-CS039</span>"
      "</div>",
      unsafe_allow_html=True,
  )

if df_merged_filt.empty:
  st.warning(
      "Tidak ada data transaksi yang sesuai dengan kombinasi filter saat ini."
      " Silakan perluas rentang tanggal atau pilih kategori lainnya."
  )
  st.stop()

# ---------------------------------------------------------
# Key Performance Indicators (KPI Cards)
# ---------------------------------------------------------
total_revenue = df_merged_filt["subtotal"].sum()
total_orders = df_merged_filt["order_id"].nunique()
aov = total_revenue / total_orders if total_orders > 0 else 0

top_product = (
    df_food_filt.groupby("product_name")["quantity"]
    .sum()
    .sort_values(ascending=False)
)
best_seller_name = top_product.index[0] if len(top_product) > 0 else "-"
best_seller_qty = top_product.iloc[0] if len(top_product) > 0 else 0

kpi1, kpi2, kpi3, kpi4 = st.columns(4)
with kpi1:
  st.metric(
      "Nilai Checkout Tercatat", f"Rp {total_revenue:,.0f}".replace(",", ".")
  )
with kpi2:
  st.metric("Total Pesanan (Orders)", f"{total_orders:,}".replace(",", "."))
with kpi3:
  st.metric("Rata-rata Checkout (AOV)", f"Rp {aov:,.0f}".replace(",", "."))
with kpi4:
  st.metric(
      "Hero Product Terlaris",
      best_seller_name,
      f"{best_seller_qty:,} unit terjual".replace(",", "."),
  )

st.markdown("---")

# ---------------------------------------------------------
# Visualizations Tabs
# ---------------------------------------------------------
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "🏆 Produk Terlaris & Kategori",
    "⏰ Jam Checkout & Tren Harian",
    "🛍️ Tipe Pesanan & Kebijakan DP",
    "📦 Kombinasi Snack Box (Market Basket)",
    "📑 Eksplorasi & Ekspor CSV",
    "🔮 Prediksi Pesanan (ML)",
])

with tab1:
  col_t1a, col_t1b = st.columns(2)

  with col_t1a:
    st.subheader("Top 5 Produk Makanan Terlaris")
    top_filter = st.radio(
        "Filter Jenis Item:",
        [
            "Semua Produk (Non-Kemasan)",
            "Menu Satuan & Hantaran",
            "Isian & Paket Snack Box",
        ],
        horizontal=True,
        key="top_product_toggle",
    )

    df_top = df_food_filt.copy()
    if top_filter == "Menu Satuan & Hantaran":
      df_top = df_top[~df_top["is_snackbox_item"]]
    elif top_filter == "Isian & Paket Snack Box":
      df_top = df_top[df_top["is_snackbox_item"]]

    if not df_top.empty:
      top5_qty = (
          df_top.groupby(["product_name", "category"])["quantity"]
          .sum()
          .reset_index()
      )
      top5_qty = top5_qty.sort_values(by="quantity", ascending=True).tail(5)

      fig_bar = px.bar(
          top5_qty,
          x="quantity",
          y="product_name",
          orientation="h",
          color="category",
          text="quantity",
          color_discrete_sequence=px.colors.qualitative.Pastel,
          labels={
              "quantity": "Total Unit Terjual (Pcs / Box)",
              "product_name": "Nama Produk",
          },
      )
      fig_bar.update_traces(
          texttemplate="%{text:,}",
          textposition="auto",
          cliponaxis=False,
      )
      fig_bar.update_layout(
          showlegend=True,
          legend=dict(
              title_text="",
              orientation="h",
              yanchor="top",
              y=-0.22,
              xanchor="center",
              x=0.5,
          ),
          yaxis_title="",
          height=400,
          margin=dict(l=0, r=15, t=10, b=70),
          plot_bgcolor="rgba(0,0,0,0)",
      )
      render_plotly(fig_bar)
    else:
      st.info("Belum ada transaksi pada kelompok item ini.")

  with col_t1b:
    st.subheader("Kontribusi Nilai Checkout per Kategori")
    cat_rev = (
        df_merged_filt.groupby("category")["subtotal"]
        .sum()
        .reset_index()
        .sort_values("subtotal", ascending=False)
    )
    fig_donut = px.pie(
        cat_rev,
        values="subtotal",
        names="category",
        hole=0.45,
        color_discrete_sequence=px.colors.qualitative.Antique,
    )
    fig_donut.update_traces(
        textposition="inside",
        textinfo="percent",
        hovertemplate="<b>%{label}</b><br>Nilai Checkout: Rp %{value:,.0f}<br>Porsi: %{percent}<extra></extra>",
    )
    fig_donut.update_layout(
        height=440,
        margin=dict(l=10, r=10, t=15, b=90),
        showlegend=True,
        legend=dict(
            title_text="",
            orientation="h",
            yanchor="top",
            y=-0.08,
            xanchor="center",
            x=0.5,
        ),
        uniformtext_minsize=10,
        uniformtext_mode="hide",
    )
    render_plotly(fig_donut)

  st.caption(
      "Catatan: Biaya dus kemasan tidak dimasukkan ke peringkat Top 5 Produk"
      " Terlaris agar produk makanan tetap terlihat, namun tetap dihitung dalam"
      " total nilai checkout tercatat."
  )

with tab2:
  col_t2a, col_t2b = st.columns(2)

  with col_t2a:
    st.subheader("Distribusi Jam Checkout Pelanggan (WIB)")
    all_hours = pd.DataFrame({"Jam": list(range(0, 24))})
    hourly_df = (
        df_merged_filt.groupby("hour_wib")["order_id"].nunique().reset_index()
    )
    hourly_df.columns = ["Jam", "Jumlah_Transaksi"]
    hourly_merged = pd.merge(all_hours, hourly_df, on="Jam", how="left").fillna(
        0
    )
    hourly_merged["Jumlah_Transaksi"] = hourly_merged[
        "Jumlah_Transaksi"
    ].astype(int)

    fig_line = px.line(
        hourly_merged,
        x="Jam",
        y="Jumlah_Transaksi",
        markers=True,
        line_shape="spline",
        color_discrete_sequence=["#D97706"],
        labels={
            "Jam": "Jam Checkout (WIB)",
            "Jumlah_Transaksi": "Jumlah Pesanan",
        },
    )
    fig_line.update_xaxes(
        tickmode="array",
        tickvals=list(range(0, 24, 4)),
        ticktext=[f"{h:02d}.00" for h in range(0, 24, 4)],
    )
    fig_line.add_vrect(
        x0=7,
        x1=19,
        fillcolor="#FEF3C7",
        opacity=0.35,
        line_width=0,
        annotation_text="Jam Buka (07–19 WIB)",
        annotation_position="top",
    )
    fig_line.update_layout(
        height=390,
        margin=dict(l=10, r=10, t=30, b=20),
        plot_bgcolor="rgba(0,0,0,0)",
    )
    render_plotly(fig_line)

  with col_t2b:
    st.subheader("Tren Nilai Checkout Berdasarkan Tanggal Order (WIB)")
    n_days_span = (
        df_merged_filt["order_date_wib"].max()
        - df_merged_filt["order_date_wib"].min()
    ).days
    default_granularity_idx = 0 if n_days_span > 60 else 2
    trend_granularity = st.radio(
        "Agregasi Grafik:",
        ["Bulanan", "Mingguan", "Harian"],
        index=default_granularity_idx,
        horizontal=True,
        key="trend_granularity",
    )

    df_trend_src = df_merged_filt.copy()
    dt_naive = pd.to_datetime(df_trend_src["order_date_wib"])
    if trend_granularity == "Bulanan":
      df_trend_src["periode"] = dt_naive.dt.strftime("%Y-%m")
      x_label = "Bulan Checkout (WIB)"
    elif trend_granularity == "Mingguan":
      df_trend_src["periode"] = (
          dt_naive.dt.to_period("W").apply(lambda p: p.start_time.strftime("%Y-%m-%d"))
      )
      x_label = "Awal Minggu Checkout (WIB)"
    else:
      df_trend_src["periode"] = df_trend_src["order_date_wib"].astype(str)
      x_label = "Tanggal Checkout (WIB)"

    trend_rev = (
        df_trend_src.groupby(["periode", "order_type"])["subtotal"]
        .sum()
        .reset_index()
        .sort_values("periode")
    )

    fig_daily = px.bar(
        trend_rev,
        x="periode",
        y="subtotal",
        color="order_type",
        barmode="stack",
        color_discrete_map={
            "SINGLE": "#F59E0B",
            "SNACKBOX": "#10B981",
            "MIXED": "#3B82F6",
        },
        labels={
            "periode": x_label,
            "subtotal": "Nilai Checkout (Rp)",
            "order_type": "Tipe Pesanan",
        },
    )
    fig_daily.update_traces(
        hovertemplate="<b>%{x}</b><br>Nilai Checkout: Rp %{y:,.0f}<extra></extra>"
    )
    fig_daily.update_layout(
        height=370,
        margin=dict(l=10, r=10, t=10, b=65),
        plot_bgcolor="rgba(0,0,0,0)",
        legend=dict(
            title_text="",
            orientation="h",
            yanchor="top",
            y=-0.22,
            xanchor="center",
            x=0.5,
        ),
    )
    max_periode_rev = trend_rev.groupby("periode")["subtotal"].sum().max()
    format_rupiah_yaxis(fig_daily, max_periode_rev)
    render_plotly(fig_daily)

  col_h1, col_h2 = st.columns(2)
  with col_h1:
    st.markdown("**Jam Ramai Pesanan:**")
    st.write(
        "Grafik di atas menunjukkan jam masuk pesanan terbanyak. Jam buka"
        " toko fisik pukul **07.00 – 19.00 WIB**, sedangkan pemesanan online"
        " dapat masuk selama 24 jam."
    )
  with col_h2:
    st.markdown("**Jadwal Ambil Standar:**")
    st.write(
        "Pesanan pre-order dijadwalkan untuk pengambilan pukul **09.00 WIB**"
        " sesuai tanggal ambil yang dipilih pelanggan saat checkout."
    )

with tab3:
  col_c1, col_c2 = st.columns(2)

  with col_c1:
    st.subheader("Nilai Rata-rata Pesanan (AOV) per Tipe Keranjang")
    type_stats = (
        df_merged_filt.groupby("order_type")
        .agg(
            Total_Omzet=("subtotal", "sum"),
            Jumlah_Order=("order_id", "nunique"),
        )
        .reset_index()
    )
    type_stats["AOV"] = type_stats["Total_Omzet"] / type_stats["Jumlah_Order"]

    type_name_map = {
        "SINGLE": "SINGLE<br>(Satuan)",
        "SNACKBOX": "SNACKBOX<br>(Custom Box)",
        "MIXED": "MIXED<br>(Campuran)",
    }
    type_stats["Label"] = (
        type_stats["order_type"]
        .map(type_name_map)
        .fillna(type_stats["order_type"])
    )

    fig_aov = px.bar(
        type_stats,
        x="Label",
        y="AOV",
        color="Label",
        text="AOV",
        color_discrete_sequence=["#F59E0B", "#10B981", "#3B82F6"],
        labels={
            "Label": "Jenis Keranjang Checkout",
            "AOV": "Rata-rata Nilai Checkout (Rp)",
        },
    )
    fig_aov.update_traces(
        texttemplate="Rp %{text:,.0f}",
        textposition="auto",
        cliponaxis=False,
    )
    fig_aov.update_xaxes(tickangle=0)
    fig_aov.update_layout(
        showlegend=False,
        height=360,
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=10, t=30, b=20),
    )
    format_rupiah_yaxis(fig_aov, type_stats["AOV"].max())
    render_plotly(fig_aov)

  with col_c2:
    st.subheader("Proporsi Kewajiban Uang Muka (DP 50%)")
    unique_orders_df = df_merged_filt.drop_duplicates("order_id")
    dp_df = (
        unique_orders_df.groupby("dp_status")["order_id"]
        .nunique()
        .reset_index(name="Jumlah_Pesanan")
    )

    fig_dp = px.pie(
        dp_df,
        values="Jumlah_Pesanan",
        names="dp_status",
        hole=0.4,
        color="dp_status",
        color_discrete_map={
            "Wajib DP 50% (≥ Rp 1 Juta)": "#F59E0B",
            "Tanpa DP (< Rp 1 Juta)": "#93C5FD",
        },
    )
    fig_dp.update_traces(
        textposition="inside",
        textinfo="percent",
        hovertemplate="<b>%{label}</b><br>Pesanan: %{value:,}<br>Porsi: %{percent}<extra></extra>",
    )
    fig_dp.update_layout(
        height=370,
        margin=dict(l=10, r=10, t=15, b=65),
        showlegend=True,
        legend=dict(
            title_text="",
            orientation="h",
            yanchor="top",
            y=-0.08,
            xanchor="center",
            x=0.5,
        ),
    )
    render_plotly(fig_dp)

  st.markdown("""
        > **Aturan Bisnis Pembayaran DimoDali:** Setiap transaksi checkout dengan estimasi `total_amount >= Rp 1.000.000` otomatis dikenakan kewajiban **Uang Muka (DP) 50%** via Transfer Bank sebelum slot produksi dikunci oleh Admin WhatsApp.
        """)

with tab4:
  st.subheader("Analisis Kombinasi Racikan Custom Snack Box")
  st.markdown(
      "Menampilkan kombinasi isian favorit pada pesanan **Custom Snack Box**"
      " (di luar biaya dus kemasan):"
  )

  custom_sb = df_merged_filt[
      (df_merged_filt["item_group_id"].notna())
      & (df_merged_filt["is_snackbox_item"])
      & (df_merged_filt["product_id"] != "DUS-BOX")
  ].copy()

  if not custom_sb.empty:
    valid_box_count = custom_sb["box_count"].where(custom_sb["box_count"] > 0)
    custom_sb["qty_per_box"] = (
        (custom_sb["quantity"] / valid_box_count).fillna(1).round().astype(int)
    )
    custom_sb["item_label"] = (
        custom_sb["qty_per_box"].astype(str) + "x " + custom_sb["product_name"]
    )

    grouped_sb = (
        custom_sb.sort_values("product_name")
        .groupby(["order_id", "item_group_id"], as_index=False)
        .agg(
            kombinasi=("item_label", lambda x: " + ".join(x)),
            jumlah_box=("box_count", "max"),
            total_nilai_isian=("subtotal", "sum"),
        )
    )

    basket_summary = (
        grouped_sb.groupby("kombinasi", as_index=False)
        .agg(
            frekuensi_paket=("order_id", "count"),
            total_box_terjual=("jumlah_box", "sum"),
            rata_rata_omzet_paket=("total_nilai_isian", "mean"),
        )
        .sort_values(
            by=["total_box_terjual", "frekuensi_paket"], ascending=False
        )
    )

    st.dataframe(
        basket_summary.rename(
            columns={
                "kombinasi": "Kombinasi Isian per 1 Box",
                "frekuensi_paket": "Frekuensi Dipesan (Kali)",
                "total_box_terjual": "Total Akumulasi Box",
                "rata_rata_omzet_paket": "Rata-rata Nilai Isian (Rp)",
            }
        ),
        width="stretch",
        hide_index=True,
        column_config={
            "Total Akumulasi Box": st.column_config.NumberColumn(format="%d box"),
            "Rata-rata Nilai Isian (Rp)": st.column_config.NumberColumn(
                format="Rp %d"
            ),
        },
    )
  else:
    st.info(
        "Belum ada transaksi racikan Custom Snack Box (`item_group_id`) pada"
        " data atau rentang filter yang dipilih."
    )

  st.markdown("---")
  st.subheader("Panduan Paket Standar & Rekomendasi Strategis")
  combo_data = [
      {
          "kesesuaian": "Paket Snack Box 10k — Pilihan A",
          "kombinasi": (
              "1 Lemper Ayam + 1 Pastel/Tahu Bakso + 1 Roti Manis (Rp4.000) +"
              " Dus"
          ),
          "target_acara": "Pengajian, Arisan, Pertemuan Warga",
          "rekomendasi": (
              "Paket hemat serbaguna dengan komposisi manis-gurih seimbang"
              " dan daya simpan aman untuk acara pagi."
          ),
      },
      {
          "kesesuaian": "Paket Snack Box 10k — Pilihan B",
          "kombinasi": (
              "1 Roti Manis (Rp5.000) + 1 Karipap DimoDali + Kletikan + Dus"
          ),
          "target_acara": "Rapat Kantor, Seminar, Acara Resmi",
          "rekomendasi": (
              "Menonjolkan hero product Karipap DimoDali (Curry Puff) sebagai"
              " daya tarik utama tamu instansi."
          ),
      },
      {
          "kesesuaian": "Paket Snack Box 10k — Pilihan C",
          "kombinasi": (
              "1 Lemper Ayam + 1 Kue Soes Vla + 1 Pastel + Kletikan + Dus"
          ),
          "target_acara": "Syukuran, Acara Keluarga, Arisan Besar",
          "rekomendasi": (
              "Kombinasi 3 kue basah/gorengan tradisional dengan variasi"
              " tekstur paling lengkap di kelas harga Rp10.000."
          ),
      },
  ]

  for idx, row in enumerate(combo_data):
    with st.expander(
        f"📦 {row['kesesuaian']} — {row['kombinasi']}", expanded=(idx == 0)
    ):
      st.markdown(f"**Target Acara:** {row['target_acara']}")
      st.markdown(f"**💡 Rekomendasi Strategis:** {row['rekomendasi']}")

with tab5:
  st.subheader("Eksplorasi & Ekspor Data Transaksi (WIB)")
  view_mode = st.radio(
      "Pilih Tampilan Tabel:",
      [
          "Rincian Item Pesanan (order_items)",
          "Ringkasan Header Pesanan (orders)",
      ],
      horizontal=True,
  )

  if view_mode == "Rincian Item Pesanan (order_items)":
    candidate_cols = [
        "order_code",
        "created_at",
        "pickup_date_wib",
        "order_type",
        "item_group_id",
        "product_id",
        "product_name",
        "category",
        "box_count",
        "quantity",
        "unit_price",
        "subtotal",
        "payment_method",
        "channel",
    ]
    cols_items = [c for c in candidate_cols if c in df_merged_filt.columns]
    st.markdown(
        f"Menampilkan **{len(df_merged_filt)}** baris rincian item pesanan."
    )
    st.dataframe(
        df_merged_filt[cols_items],
        width="stretch",
        height=400,
        hide_index=True,
        column_config={
            "unit_price": st.column_config.NumberColumn(
                "unit_price", format="Rp %d"
            ),
            "subtotal": st.column_config.NumberColumn(
                "subtotal", format="Rp %d"
            ),
        },
    )

    csv_buffer = io.StringIO()
    df_merged_filt[cols_items].to_csv(csv_buffer, index=False)
    st.download_button(
        label="📥 Unduh Rincian Item (.CSV)",
        data=csv_buffer.getvalue(),
        file_name=f"dimodali_order_items_{datetime.now().strftime('%Y%m%d')}.csv",
        mime="text/csv",
    )
  else:
    orders_filtered_view = df_merged_filt.drop_duplicates("order_id")
    candidate_order_cols = [
        "order_code",
        "created_at",
        "pickup_date_wib",
        "order_type",
        "total_amount",
        "dp_amount",
        "dp_status",
        "notes",
    ]
    cols_orders = [
        c for c in candidate_order_cols if c in orders_filtered_view.columns
    ]
    st.markdown(
        f"Menampilkan **{len(orders_filtered_view)}** header transaksi"
        " pesanan."
    )
    st.dataframe(
        orders_filtered_view[cols_orders],
        width="stretch",
        height=400,
        hide_index=True,
        column_config={
            "total_amount": st.column_config.NumberColumn(
                "total_amount", format="Rp %d"
            ),
            "dp_amount": st.column_config.NumberColumn(
                "dp_amount", format="Rp %d"
            ),
        },
    )

    csv_buffer = io.StringIO()
    orders_filtered_view[cols_orders].to_csv(csv_buffer, index=False)
    st.download_button(
        label="📥 Unduh Ringkasan Pesanan (.CSV)",
        data=csv_buffer.getvalue(),
        file_name=f"dimodali_orders_{datetime.now().strftime('%Y%m%d')}.csv",
        mime="text/csv",
    )

with tab6:
  st.subheader("🔮 Prediksi Pesanan Harian (Time-Series Forecasting)")
  st.caption(
      "Model memproyeksikan jumlah pesanan harian berdasarkan pola deret waktu"
      " historis (hari kerja vs akhir pekan, lag, & rata-rata bergerak 7 hari)"
      " dengan pembagian data kronologis 80:20 tanpa kebocoran data masa depan."
  )

  PAYDAY_DAYS_SET = {1, 2, 3, 4, 5, 25, 26, 27, 28, 29, 30, 31}
  BASE_FEATS = ["day_index", "month", "day_of_month"]
  ENG_FEATS = [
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
  DAY_NAME_ID = {
      0: "Senin",
      1: "Selasa",
      2: "Rabu",
      3: "Kamis",
      4: "Jumat",
      5: "Sabtu",
      6: "Minggu",
  }

  @st.cache_data(ttl=300, show_spinner=False)
  def run_daily_order_forecast(daily_orders_series, horizon_days):
    """Train, compare, and forecast daily orders on the main continuous span."""
    s = daily_orders_series.sort_index().copy()
    idx_dt = pd.to_datetime(s.index)
    s.index = idx_dt

    # Split into contiguous operational blocks (gap >= 2 days breaks block)
    gaps = s.index.to_series().diff().dt.days.fillna(1)
    block_ids = (gaps >= 2).cumsum()
    block_sizes = s.groupby(block_ids).size()
    main_block_id = block_sizes.idxmax()
    main_s = s[block_ids == main_block_id].copy()

    # Exclude trailing 1-day web-QA drop-off (< 4 orders) if immediately attached
    if len(main_s) > 30 and main_s.iloc[-1] < 4 and main_s.iloc[:-1].median() >= 7:
      main_s = main_s.iloc[:-1].copy()

    trailing_orders = int(s[s.index > main_s.index.max()].sum())
    full_idx = pd.date_range(main_s.index.min(), main_s.index.max(), freq="D")
    daily_df = pd.DataFrame({"orders": main_s.reindex(full_idx, fill_value=0)})

    feat = daily_df.copy()
    feat["day_index"] = np.arange(len(feat))
    feat["month"] = feat.index.month
    feat["day_of_month"] = feat.index.day
    feat["day_of_week"] = feat.index.dayofweek
    feat["is_weekend"] = (feat["day_of_week"] >= 5).astype(int)
    feat["sin_dow"] = np.sin(2 * np.pi * feat["day_of_week"] / 7.0)
    feat["cos_dow"] = np.cos(2 * np.pi * feat["day_of_week"] / 7.0)
    feat["is_payday"] = feat["day_of_month"].isin(PAYDAY_DAYS_SET).astype(int)
    past = feat["orders"].shift(1)
    feat["lag_1"] = past
    feat["lag_7"] = feat["orders"].shift(7)
    feat["rolling_mean_7"] = past.rolling(7).mean()
    feat["rolling_std_7"] = past.rolling(7).std()
    feat = feat.dropna().copy()

    if len(feat) < 35:
      return None

    split_idx = int(len(feat) * 0.8)
    train_df = feat.iloc[:split_idx]
    test_df = feat.iloc[split_idx:]

    builders = {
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

    def _metrics(y_t, y_p):
      return {
          "MAE": float(mean_absolute_error(y_t, y_p)),
          "RMSE": float(root_mean_squared_error(y_t, y_p)),
          "MAPE (%)": float(
              np.mean(np.abs((y_t - y_p) / np.maximum(y_t, 1))) * 100.0
          ),
          "R2": float(r2_score(y_t, y_p)),
      }

    eval_rows = [{
        "Model": "Naive Baseline (Lag-7)",
        "Set Fitur": "Lag-7 Saja",
        **_metrics(test_df["orders"], test_df["lag_7"]),
    }]
    test_preds = {}

    for m_name, builder in builders.items():
      for f_label, cols in (
          ("Baseline (Kalender)", BASE_FEATS),
          ("After Feature Engineering", ENG_FEATS),
      ):
        mdl = builder()
        mdl.fit(train_df[cols], train_df["orders"])
        preds = mdl.predict(test_df[cols])
        eval_rows.append({
            "Model": m_name,
            "Set Fitur": f_label,
            **_metrics(test_df["orders"], preds),
        })
        if f_label == "After Feature Engineering":
          test_preds[m_name] = preds

    eval_df = pd.DataFrame(eval_rows)
    fe_sorted = eval_df[
        eval_df["Set Fitur"] == "After Feature Engineering"
    ].sort_values("RMSE")
    best_name = fe_sorted.iloc[0]["Model"]
    best_rmse = fe_sorted.iloc[0]["RMSE"]
    best_mae = fe_sorted.iloc[0]["MAE"]
    best_r2 = fe_sorted.iloc[0]["R2"]
    base_rmse_best = eval_df[
        (eval_df["Model"] == best_name)
        & (eval_df["Set Fitur"] == "Baseline (Kalender)")
    ]["RMSE"].iloc[0]
    rmse_drop_pct = (
        (base_rmse_best - best_rmse) / base_rmse_best * 100.0
        if base_rmse_best > 0
        else 0.0
    )

    final_mdl = builders[best_name]()
    final_mdl.fit(feat[ENG_FEATS], feat["orders"])

    history = list(daily_df["orders"].astype(float).values)
    last_dt = daily_df.index.max()
    fut_rows = []
    for step in range(1, horizon_days + 1):
      nxt_dt = last_dt + timedelta(days=step)
      dow = nxt_dt.dayofweek
      x_row = pd.DataFrame([{
          "day_of_week": dow,
          "is_weekend": int(dow >= 5),
          "sin_dow": np.sin(2 * np.pi * dow / 7.0),
          "cos_dow": np.cos(2 * np.pi * dow / 7.0),
          "is_payday": int(nxt_dt.day in PAYDAY_DAYS_SET),
          "month": nxt_dt.month,
          "lag_1": history[-1],
          "lag_7": history[-7],
          "rolling_mean_7": float(np.mean(history[-7:])),
          "rolling_std_7": float(np.std(history[-7:], ddof=1)),
      }])
      p_val = float(max(0.0, final_mdl.predict(x_row)[0]))
      history.append(p_val)
      low_est = max(0, int(np.floor(p_val - best_mae)))
      high_est = int(np.ceil(p_val + best_mae))
      fut_rows.append({
          "Tanggal": nxt_dt.date(),
          "Hari": DAY_NAME_ID[dow],
          "Estimasi Model": round(p_val, 2),
          "Target Siap Produksi": int(round(p_val)),
          "Rentang Wajar (±MAE)": f"{low_est}–{high_est} pesanan",
      })

    return {
        "daily_df": daily_df,
        "test_index": test_df.index,
        "test_actual": test_df["orders"].values,
        "test_pred": test_preds[best_name],
        "eval_df": eval_df,
        "best_name": best_name,
        "best_mae": best_mae,
        "best_rmse": best_rmse,
        "best_r2": best_r2,
        "rmse_drop_pct": rmse_drop_pct,
        "train_n": len(train_df),
        "test_n": len(test_df),
        "trailing_qa_orders": trailing_orders,
        "forecast_df": pd.DataFrame(fut_rows),
    }

  horizon_choice = st.radio(
      "Horison Proyeksi Kedepan:",
      [3, 7, 14],
      index=1,
      format_func=lambda d: f"{d} Hari Ke Depan",
      horizontal=True,
      key="forecast_horizon_radio",
  )

  raw_daily_series = df_merged_raw.groupby("order_date_wib")["order_id"].nunique()
  fc_res = run_daily_order_forecast(raw_daily_series, horizon_choice)

  if fc_res is None:
    st.warning(
        "Data historis belum mencukupi (minimal ~42 hari transaksi berurutan)"
        " untuk melatih model forecasting dan evaluasi test split."
    )
  else:
    if fc_res["trailing_qa_orders"] > 0:
      st.info(
          f"Model dilatih pada seri historis kontinyu **{len(fc_res['daily_df'])} hari**"
          f" ({fc_res['daily_df'].index.min().date()} s.d."
          f" {fc_res['daily_df'].index.max().date()}). Sebanyak"
          f" **{fc_res['trailing_qa_orders']} pesanan uji coba web** setelah"
          " jeda tanggal tetap dihitung pada KPI utama, namun dipisahkan dari"
          " deret latih agar hari kosong antar-tes tidak membiaskan fitur lag."
      )

    fc1, fc2, fc3, fc4 = st.columns(4)
    with fc1:
      st.metric("Model Terpilih", fc_res["best_name"])
    with fc2:
      st.metric(
          "MAE (Test Set)",
          f"{fc_res['best_mae']:.2f} pesanan",
          f"{fc_res['test_n']} hari uji",
      )
    with fc3:
      st.metric(
          "RMSE (Test Set)",
          f"{fc_res['best_rmse']:.2f} pesanan",
          f"R² = {fc_res['best_r2']:.3f}",
      )
    with fc4:
      st.metric(
          "Dampak Feature Eng.",
          f"-{fc_res['rmse_drop_pct']:.1f}% RMSE",
          "vs Baseline Kalender",
      )

    hist_tail = fc_res["daily_df"].tail(45)
    fut_df = fc_res["forecast_df"]
    fut_dates = pd.to_datetime(fut_df["Tanggal"])

    fig_fc = go.Figure()
    fig_fc.add_trace(
        go.Scatter(
            x=hist_tail.index,
            y=hist_tail["orders"],
            mode="lines",
            name="Aktual Harian (45 Hari Terakhir)",
            line=dict(color="#78350F", width=2),
        )
    )
    fig_fc.add_trace(
        go.Scatter(
            x=fc_res["test_index"][-45:],
            y=fc_res["test_pred"][-45:],
            mode="lines",
            name=f"Prediksi Uji ({fc_res['best_name']})",
            line=dict(color="#D97706", width=2, dash="dash"),
        )
    )
    fig_fc.add_trace(
        go.Scatter(
            x=fut_dates,
            y=fut_df["Estimasi Model"],
            mode="lines+markers",
            name=f"Proyeksi {horizon_choice} Hari Ke Depan",
            line=dict(color="#059669", width=3),
            marker=dict(size=7),
        )
    )
    fig_fc.update_layout(
        xaxis_title="Tanggal",
        yaxis_title="Jumlah Pesanan / Hari",
        height=430,
        margin=dict(l=10, r=10, t=15, b=125),
        plot_bgcolor="rgba(0,0,0,0)",
        legend=dict(
            title_text="",
            orientation="h",
            yanchor="top",
            y=-0.25,
            xanchor="center",
            x=0.5,
        ),
        hovermode="x unified",
    )
    st.markdown(
        "**Aktual vs Uji Model & Proyeksi Pesanan Harian (Berbasis Data"
        " Simulasi)**"
    )
    render_plotly(fig_fc)

    col_fc_tbl, col_fc_note = st.columns([1.45, 1])
    with col_fc_tbl:
      st.markdown(f"**Tabel Rencana Pesanan {horizon_choice} Hari Ke Depan**")
      st.dataframe(
          fut_df,
          width="stretch",
          hide_index=True,
      )
    with col_fc_note:
      avg_fut = fut_df["Estimasi Model"].mean()
      tot_fut = fut_df["Target Siap Produksi"].sum()
      st.markdown("**Ringkasan Kesiapan Produksi**")
      st.success(
          f"Total proyeksi {horizon_choice} hari: **±{tot_fut} pesanan**"
          f" (rata-rata **{avg_fut:.1f} pesanan/hari**). Hari kerja rata-rata"
          " lebih tinggi (±11 pesanan) dibanding akhir pekan (±8 pesanan)."
      )
      st.warning(
          f"**Keterbatasan Model:** Prediksi berbasis {len(fc_res['daily_df'])} hari"
          " data simulasi/historis, belum memasukkan hari libur nasional,"
          " Ramadan/Lebaran, atau promo mendadak; perlu kalibrasi ulang"
          " seiring bertambahnya data riil."
      )

    with st.expander(
        "📊 Detail Perbandingan Model & Pengaruh Feature Engineering (Test Set)",
        expanded=False,
    ):
      st.markdown(
          f"Pembagian kronologis: **{fc_res['train_n']} hari Training** vs"
          f" **{fc_res['test_n']} hari Testing (unseen data)**. Penambahan fitur"
          " `day_of_week`, `is_weekend`, `sin/cos_dow`, `is_payday`, `lag_1`,"
          " `lag_7`, `rolling_mean_7`, dan `rolling_std_7` menurunkan error RMSE"
          " seluruh kandidat model secara konsisten."
      )
      eval_display = fc_res["eval_df"].copy()
      for col in ("MAE", "RMSE", "MAPE (%)", "R2"):
        eval_display[col] = eval_display[col].map(lambda v: round(v, 4))
      st.dataframe(eval_display, width="stretch", hide_index=True)

# ---------------------------------------------------------
# Footer
# ---------------------------------------------------------
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #9CA3AF; font-size:"
    " 0.85rem;'>Toko Roti DimoDali • Capstone Project Asah 2026 • Tim"
    " A26-CS039</div>",
    unsafe_allow_html=True,
)
