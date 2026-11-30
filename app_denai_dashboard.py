"""
Dasbor Analitik Restoran Denai — The Olive Restaurant
=====================================================
Dashboard Streamlit 7 halaman, berdasarkan app_denai.py yang kamu berikan.

Cara menjalankan:
    pip install streamlit plotly pandas numpy
    streamlit run app_denai_dashboard.py

Lalu buka http://localhost:8501

Yang dipertahankan dari app_denai.py (supaya angkanya sama dengan laporan):
- muat_data() tidak diubah: data sintetis seed 42, 600 pesanan, 16-22 Mei 2025.
  Total revenue $36.257,52 | 167 pesanan terlambat (27,83%)
  | median Grill 21,45 menit | Pasta Alfredo margin 12,0%
  | 5 dari 9 bahan Low Stock | okupansi 33/40 meja (82,5%).

Yang baru dibanding app_denai.py (sesuai Tabel 25 laporan):
- Navigasi 7 halaman di sidebar: Dashboard, Orders, Tables, Kitchen,
  Inventory, Reports, Food Cost & Profit.
- Design system laporan Bab 5.3: biru navy/royal, bukan oranye.
  BRAND primary #2563EB, secondary #1E40AF.
- Filter global: rentang tanggal + cabang, diterapkan ke semua halaman.
- Tambahan: heatmap revenue jam x hari (Reports), tabel 12 pesanan
  terbaru (Orders), denah meja yang bisa diubah statusnya (Tables),
  dan 5 aturan insight otomatis.
"""

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ---------- Design system laporan Bab 5.3 ----------
BRAND = {
    'primary': '#2563EB',
    'secondary': '#1E40AF',
    'success': '#16A34A',
    'warning': '#D97706',
    'danger': '#DC2626',
    'neutral': '#9CA3AF',
}
NAVY = BRAND['primary']
DARK_NAVY = BRAND['secondary']
GREEN = BRAND['success']
ORANGE = BRAND['warning']
RED = BRAND['danger']
GREY = BRAND['neutral']
PURPLE = '#7C3AED'
TEAL = '#0891B2'
CABANG_WARNA = {'Main Branch': NAVY, 'New Cairo': GREEN, '6th of October': PURPLE}

st.set_page_config(page_title='Dashboard Denai', layout='wide')
st.title('Dashboard Denai — The Olive Restaurant')
st.caption('16–22 Mei 2025  •  Data sintetis, seed 42  •  600 pesanan, 3 cabang di Kairo')

# ---------- Langkah 0: dataset sintetis (sama persis dengan app_denai.py) ----------
@st.cache_data
def muat_data():
    rng = np.random.default_rng(42)
    n = 600
    dates = pd.date_range('2025-05-16', '2025-05-22')
    hours = np.arange(10, 22)
    w = np.array([3, 4, 6, 10, 10, 7, 6, 7, 10, 12, 8, 5])
    stations = ['Grill', 'Pasta', 'Salad', 'Desserts', 'Drinks']
    mean_prep = {'Grill': 22, 'Pasta': 18, 'Salad': 10, 'Desserts': 12, 'Drinks': 8}
    orders = pd.DataFrame({
        'order_id': np.arange(4000, 4000 + n),
        'tanggal': rng.choice(dates, n),
        'jam': rng.choice(hours, n, p=w / w.sum()),
        'tipe': rng.choice(['Dine-in', 'Takeaway'], n, p=[0.7, 0.3]),
        'cabang': rng.choice(['Main Branch', 'New Cairo', '6th of October'], n, p=[0.59, 0.26, 0.15]),
        'station': rng.choice(stations, n, p=[0.30, 0.25, 0.15, 0.10, 0.20]),
    })
    orders['waktu_persiapan'] = [max(3, rng.normal(mean_prep[s], 4)) for s in orders['station']]
    orders['waktu_persiapan'] = orders['waktu_persiapan'].round(1)
    orders['total'] = np.clip(rng.normal(60, 20, n), 10, None).round(2)
    orders['tanggal'] = pd.to_datetime(orders['tanggal'])
    menu_cost = pd.DataFrame({
        'menu': ['Grilled Salmon', 'Chicken Pasta', 'Beef Steak', 'Caesar Salad',
                 'Margherita Pizza', 'Lamb Chops', 'Pasta Alfredo', 'Tomato Soup'],
        'kategori': ['Seafood', 'Pasta', 'Meat', 'Salad', 'Pizza', 'Meat', 'Pasta', 'Soup'],
        'food_cost': [4.20, 2.10, 3.80, 1.20, 1.90, 4.50, 9.24, 0.80],
        'harga_jual': [16.00, 10.00, 15.00, 7.00, 9.00, 18.00, 10.50, 5.00],
    })
    inventory = pd.DataFrame({
        'item': ['Tomatoes', 'Chicken Breast', 'Lettuce', 'Mozzarella', 'Olive Oil',
                 'Fresh Salmon', 'Onions', 'Basil', 'Eggs'],
        'kategori': ['Produce', 'Meat', 'Produce', 'Dairy', 'Dry Goods',
                     'Seafood', 'Produce', 'Produce', 'Dairy'],
        'stok': [12, 8, 25, 4, 15, 3, 20, 2, 30],
        'min_stok': [15, 10, 10, 6, 5, 5, 10, 4, 10],
    })
    tables = pd.DataFrame({
        'table_id': np.arange(1, 41),
        'x': np.tile(np.arange(1, 9), 5),
        'y': np.repeat(np.arange(5, 0, -1), 8),
        'status': rng.choice(['Occupied', 'Available', 'Cleaning', 'Out of Service'],
                             40, p=[0.70, 0.25, 0.05, 0.0]),
    })
    daily = orders.groupby('tanggal')['total'].sum().reset_index(name='revenue')
    daily['food_cost'] = (daily['revenue'] * rng.uniform(0.30, 0.36, len(daily))).round(2)
    menu_cost['margin'] = (menu_cost['harga_jual'] - menu_cost['food_cost']) / menu_cost['harga_jual']
    orders['terlambat'] = orders['waktu_persiapan'] > 20
    return orders, menu_cost, inventory, tables, daily


orders, menu_cost, inventory, tables, daily = muat_data()


def status_stok(row):
    if row['stok'] == 0:
        return 'Out of Stock'
    if row['stok'] < 0.5 * row['min_stok']:
        return 'Critical'
    if row['stok'] < row['min_stok']:
        return 'Low Stock'
    return 'In Stock'


inventory = inventory.copy()
inventory['status'] = inventory.apply(status_stok, axis=1)

# Status meja bisa diubah dari halaman Tables, disimpan di session_state
if 'status_meja' not in st.session_state:
    st.session_state.status_meja = dict(zip(tables['table_id'], tables['status']))
tables_live = tables.copy()
tables_live['status'] = tables_live['table_id'].map(st.session_state.status_meja)

# ---------- Sidebar: navigasi 7 halaman + filter global ----------
st.sidebar.header('Navigasi')
halaman = st.sidebar.radio(
    'Halaman',
    ['Dashboard', 'Orders', 'Tables', 'Kitchen', 'Inventory', 'Reports', 'Food Cost & Profit'],
)

st.sidebar.header('Filter')
tanggal_min = orders['tanggal'].min().date()
tanggal_max = orders['tanggal'].max().date()
rentang = st.sidebar.date_input(
    'Rentang tanggal', value=(tanggal_min, tanggal_max),
    min_value=tanggal_min, max_value=tanggal_max,
)
cabang_pilih = st.sidebar.multiselect(
    'Cabang', options=sorted(orders['cabang'].unique()),
    default=sorted(orders['cabang'].unique()),
)
if st.sidebar.button('Reset filter'):
    st.rerun()

if len(rentang) == 2:
    tgl_awal, tgl_akhir = pd.to_datetime(rentang[0]), pd.to_datetime(rentang[1])
else:
    tgl_awal, tgl_akhir = pd.to_datetime(tanggal_min), pd.to_datetime(tanggal_max)

terfilter = orders[
    (orders['tanggal'] >= tgl_awal)
    & (orders['tanggal'] <= tgl_akhir + pd.Timedelta(days=1) - pd.Timedelta(seconds=1))
    & (orders['cabang'].isin(cabang_pilih))
]
st.sidebar.write(f'Pesanan terfilter: **{len(terfilter)}** dari {len(orders)}')

if terfilter.empty:
    st.warning('Tidak ada pesanan pada filter ini. Longgarkan rentang tanggal atau pilih cabang lain.')
    st.stop()

# ---------- KPI (dihitung dari data terfilter, kecuali okupansi & margin) ----------
def tampilkan_kpi(df):
    k1, k2, k3, k4, k5, k6 = st.columns(6)
    k1.metric('Total Revenue', f"${df['total'].sum():,.2f}")
    k2.metric('Total Orders', f"{len(df)}")
    k3.metric('Avg. Prep Time', f"{df['waktu_persiapan'].mean():.2f} mnt")
    k4.metric('Delayed Orders', f"{int(df['terlambat'].sum())}")
    k5.metric('Occupancy', f"{(tables_live['status'] == 'Occupied').mean() * 100:.1f}%")
    k6.metric('Avg. Profit Margin', f"{menu_cost['margin'].mean() * 100:.2f}%")


def kotak_insight(df):
    """5 aturan insight otomatis (laporan Bab 1.7)."""
    pesan = []
    grill_median = df[df['station'] == 'Grill']['waktu_persiapan'].median()
    if pd.notna(grill_median) and grill_median > 20:
        pesan.append(f"Grill bottleneck: median {grill_median:.2f} menit (batas 20 menit).")
    menu_rendah = menu_cost.loc[menu_cost['margin'] < 0.25, 'menu'].tolist()
    if menu_rendah:
        pesan.append(f"Low Margin Alert: {', '.join(menu_rendah)} — margin di bawah 25%.")
    low = inventory[inventory['status'] == 'Low Stock']['item'].tolist()
    if low:
        pesan.append(f"Pesan ulang bahan Low Stock: {', '.join(low)} ({len(low)} bahan).")
    if len(df) and df['terlambat'].mean() > 0.25:
        pesan.append(f"Pesanan terlambat tinggi: {df['terlambat'].mean() * 100:.1f}% dari pesanan terfilter.")
    if (tables_live['status'] == 'Occupied').mean() > 0.8:
        pesan.append('Meja hampir penuh: okupansi di atas 80%.')
    if pesan:
        st.info(' | '.join(pesan))
    else:
        st.success('Tidak ada peringatan pada filter ini.')


# ============================================================
# HALAMAN 1 — DASHBOARD
# ============================================================
if halaman == 'Dashboard':
    st.subheader('Ringkasan 16–22 Mei 2025')
    tampilkan_kpi(terfilter)
    st.caption('Okupansi dihitung dari denah 40 meja (tidak berubah oleh filter tanggal/cabang); '
               'margin rata-rata dari 8 menu.')

    c1, c2 = st.columns(2)
    with c1:
        per_jam = terfilter.groupby('jam')['total'].sum()
        fig = px.bar(x=per_jam.index, y=per_jam.values,
                     labels={'x': 'Jam', 'y': 'Penjualan ($)'},
                     title='Penjualan per Jam (terfilter)',
                     color_discrete_sequence=[NAVY])
        fig.update_layout(template='plotly_white')
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        harian = terfilter.groupby(['tanggal', 'cabang'])['total'].sum().reset_index()
        fig = px.line(harian, x='tanggal', y='total', color='cabang', markers=True,
                      title='Revenue per Hari per Cabang (terfilter)',
                      labels={'tanggal': 'Tanggal', 'total': 'USD', 'cabang': 'Cabang'},
                      color_discrete_map=CABANG_WARNA)
        fig.update_layout(template='plotly_white')
        st.plotly_chart(fig, use_container_width=True)

    kotak_insight(terfilter)
    st.subheader('12 Pesanan Terbaru')
    st.dataframe(terfilter.sort_values('tanggal', ascending=False).head(12),
                 use_container_width=True)

# ============================================================
# HALAMAN 2 — ORDERS
# ============================================================
elif halaman == 'Orders':
    st.subheader('Orders')
    st.metric('Total Pesanan (terfilter)', len(terfilter))
    f1, f2 = st.columns(2)
    with f1:
        tipe_pilih = st.multiselect('Tipe', ['Dine-in', 'Takeaway'], default=['Dine-in', 'Takeaway'])
    with f2:
        hanya_terlambat = st.checkbox('Hanya pesanan terlambat (> 20 menit)', value=False)
    tampil = terfilter[terfilter['tipe'].isin(tipe_pilih)]
    if hanya_terlambat:
        tampil = tampil[tampil['terlambat']]
    st.dataframe(
        tampil.sort_values(['tanggal', 'jam'], ascending=False).head(12)
        .assign(status=lambda d: np.where(d['terlambat'], 'Terlambat', 'Tepat waktu')),
        use_container_width=True,
    )
    st.caption('Menampilkan 12 pesanan terbaru sesuai filter di atas.')
    c1, c2 = st.columns(2)
    with c1:
        per_tipe = terfilter.groupby('tipe')['total'].sum().reset_index()
        fig = px.bar(per_tipe, x='tipe', y='total', title='Revenue per Tipe Pesanan',
                     labels={'tipe': 'Tipe', 'total': 'USD ($)'},
                     color_discrete_sequence=[NAVY])
        fig.update_layout(template='plotly_white')
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        terlambat_station = (terfilter.groupby('station')['terlambat'].sum()
                             .sort_values(ascending=False).reset_index())
        fig = px.bar(terlambat_station, x='station', y='terlambat',
                     title='Pesanan Terlambat per Station',
                     labels={'station': 'Station', 'terlambat': 'Jumlah terlambat'},
                     color_discrete_sequence=[RED])
        fig.update_layout(template='plotly_white')
        st.plotly_chart(fig, use_container_width=True)

# ============================================================
# HALAMAN 3 — TABLES
# ============================================================
elif halaman == 'Tables':
    st.subheader('Tables — Denah 40 Meja')
    okupansi = (tables_live['status'] == 'Occupied').mean() * 100
    k1, k2, k3 = st.columns(3)
    k1.metric('Okupansi', f"{okupansi:.1f}%")
    k2.metric('Meja Terisi', f"{int((tables_live['status'] == 'Occupied').sum())} / 40")
    k3.metric('Meja Tersedia', f"{int((tables_live['status'] == 'Available').sum())}")
    if okupansi > 80:
        st.warning('Peringatan: meja hampir penuh (okupansi di atas 80%).')

    status_pilih = st.multiselect(
        'Filter status meja', ['Occupied', 'Available', 'Cleaning', 'Out of Service'],
        default=['Occupied', 'Available', 'Cleaning', 'Out of Service'],
    )
    tampil_meja = tables_live[tables_live['status'].isin(status_pilih)]
    color_map = {'Occupied': NAVY, 'Available': GREEN, 'Cleaning': PURPLE, 'Out of Service': GREY}
    fig = px.scatter(tampil_meja, x='x', y='y', color='status', text='table_id',
                     color_discrete_map=color_map, hover_data=['table_id', 'status'],
                     title=f"Denah Meja Floor 1 — Okupansi {okupansi:.1f}%")
    fig.update_traces(marker=dict(size=34, symbol='square'), textfont_color='white')
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    fig.update_layout(template='plotly_white')
    st.plotly_chart(fig, use_container_width=True)

    st.subheader('Ubah Status Meja')
    c1, c2, c3 = st.columns(3)
    with c1:
        meja_id = st.selectbox('Nomor meja', sorted(tables_live['table_id'].tolist()))
    with c2:
        status_baru = st.selectbox('Status baru', ['Occupied', 'Available', 'Cleaning', 'Out of Service'])
    with c3:
        st.write('')
        if st.button('Simpan status meja'):
            st.session_state.status_meja[int(meja_id)] = status_baru
            st.rerun()
    if st.button('Reset denah ke status awal'):
        st.session_state.status_meja = dict(zip(tables['table_id'], tables['status']))
        st.rerun()

# ============================================================
# HALAMAN 4 — KITCHEN
# ============================================================
elif halaman == 'Kitchen':
    st.subheader('Kitchen — Beban 5 Station')
    median = (terfilter.groupby('station')['waktu_persiapan'].median()
              .sort_values(ascending=False).reset_index())
    median.columns = ['Station', 'Median (menit)']
    st.dataframe(median, use_container_width=True)
    grill_median = terfilter[terfilter['station'] == 'Grill']['waktu_persiapan'].median()
    if pd.notna(grill_median):
        st.metric('Median Grill', f"{grill_median:.2f} menit",
                  delta='Bottleneck' if grill_median > 20 else 'Normal')

    c1, c2 = st.columns(2)
    with c1:
        urutan = median['Station'].tolist()
        fig = px.box(terfilter, x='station', y='waktu_persiapan',
                     category_orders={'station': urutan},
                     title='Waktu Persiapan per Station (terfilter)',
                     labels={'station': 'Station', 'waktu_persiapan': 'Waktu persiapan (menit)'},
                     color_discrete_sequence=[NAVY])
        fig.add_hline(y=20, line_dash='dash', line_color=RED, annotation_text='Batas 20 menit')
        fig.update_layout(template='plotly_white')
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        fig = px.bar(median, x='Station', y='Median (menit)',
                     title='Median Waktu Persiapan per Station',
                     color_discrete_sequence=[NAVY])
        fig.add_hline(y=20, line_dash='dash', line_color=RED, annotation_text='Batas 20 menit')
        fig.update_layout(template='plotly_white')
        st.plotly_chart(fig, use_container_width=True)
    kotak_insight(terfilter)

# ============================================================
# HALAMAN 5 — INVENTORY
# ============================================================
elif halaman == 'Inventory':
    st.subheader('Inventory — 9 Bahan Baku')
    low_count = int((inventory['status'] == 'Low Stock').sum())
    k1, k2, k3 = st.columns(3)
    k1.metric('Bahan Low Stock', low_count)
    k2.metric('Total Bahan', len(inventory))
    k3.metric('Bahan Critical', int((inventory['status'] == 'Critical').sum()))
    if low_count:
        st.warning(f"Pesan ulang: {', '.join(inventory[inventory['status'] == 'Low Stock']['item'])}")

    kat_pilih = st.multiselect('Kategori bahan', sorted(inventory['kategori'].unique()),
                               default=sorted(inventory['kategori'].unique()))
    tampil_inv = inventory[inventory['kategori'].isin(kat_pilih)]
    c1, c2 = st.columns(2)
    with c1:
        stok_status = (inventory['status'].value_counts()
                       .reindex(['In Stock', 'Low Stock', 'Critical', 'Out of Stock'], fill_value=0)
                       .reset_index())
        stok_status.columns = ['status', 'jumlah']
        fig = px.pie(stok_status, values='jumlah', names='status', hole=0.55,
                     title='Status Stok',
                     color='status',
                     color_discrete_map={'In Stock': GREEN, 'Low Stock': ORANGE,
                                         'Critical': RED, 'Out of Stock': GREY})
        fig.add_annotation(text=f"Total<br>{len(inventory)} item", x=0.5, y=0.5, showarrow=False)
        fig.update_layout(template='plotly_white')
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        fig = px.bar(tampil_inv, x='item', y='stok', color='status',
                     title='Stok vs Batas Minimum',
                     color_discrete_map={'In Stock': GREEN, 'Low Stock': ORANGE,
                                         'Critical': RED, 'Out of Stock': GREY})
        fig.update_layout(template='plotly_white')
        st.plotly_chart(fig, use_container_width=True)
    st.dataframe(tampil_inv[['item', 'kategori', 'stok', 'min_stok', 'status']],
                 use_container_width=True)

# ============================================================
# HALAMAN 6 — REPORTS
# ============================================================
elif halaman == 'Reports':
    st.subheader('Reports — Tren Revenue')
    rev_cabang = terfilter.groupby('cabang')['total'].sum().reset_index()
    rev_cabang = rev_cabang.sort_values('total', ascending=False)
    st.metric('Cabang Revenue Tertinggi',
              f"{rev_cabang.iloc[0]['cabang']} — ${rev_cabang.iloc[0]['total']:,.2f}")
    c1, c2 = st.columns(2)
    with c1:
        fig = px.bar(rev_cabang, x='cabang', y='total', title='Revenue per Cabang (terfilter)',
                     labels={'cabang': 'Cabang', 'total': 'USD ($)'},
                     color='cabang', color_discrete_map=CABANG_WARNA)
        fig.update_layout(template='plotly_white', showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        harian = terfilter.groupby(['tanggal', 'cabang'])['total'].sum().reset_index()
        fig = px.line(harian, x='tanggal', y='total', color='cabang', markers=True,
                      title='Revenue per Hari per Cabang (terfilter)',
                      labels={'tanggal': 'Tanggal', 'total': 'USD', 'cabang': 'Cabang'},
                      color_discrete_map=CABANG_WARNA)
        fig.update_layout(template='plotly_white')
        st.plotly_chart(fig, use_container_width=True)

    heat = (terfilter.groupby(['tanggal', 'jam'])['total'].sum()
            .reset_index().pivot(index='jam', columns='tanggal', values='total').fillna(0))
    fig = px.imshow(heat, title='Heatmap Revenue: Jam x Tanggal (terfilter)',
                    labels={'x': 'Tanggal', 'y': 'Jam', 'color': 'USD ($)'},
                    color_continuous_scale='Blues')
    fig.update_layout(template='plotly_white')
    st.plotly_chart(fig, use_container_width=True)

    st.subheader('Prediksi Pendapatan 3 Hari ke Depan')
    st.caption('Baseline saja: hanya 7 hari data, tren hampir datar (R² = 0,016). '
               'Jangan dipakai sebagai ramalan pasti.')
    x = np.arange(len(daily), dtype=float)
    slope, intercept = np.polyfit(x, daily['revenue'].values, 1)
    ma3 = daily['revenue'].tail(3).mean()
    tanggal_pred = pd.date_range('2025-05-23', periods=3)
    prediksi = pd.DataFrame({
        'tanggal': tanggal_pred,
        'rata_rata_bergerak_3_hari': [round(ma3, 2)] * 3,
        'regresi_linear': [round(slope * i + intercept, 2) for i in (7, 8, 9)],
    })
    st.dataframe(prediksi, use_container_width=True)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=daily['tanggal'], y=daily['revenue'], mode='lines+markers',
                             line=dict(color=NAVY), name='Aktual'))
    fig.add_trace(go.Scatter(x=tanggal_pred, y=prediksi['regresi_linear'], mode='lines+markers',
                             line=dict(color=RED, dash='dash'), name='Regresi linear'))
    fig.add_trace(go.Scatter(x=tanggal_pred, y=prediksi['rata_rata_bergerak_3_hari'],
                             mode='lines+markers', line=dict(color=GREY, dash='dot'),
                             name='Rata-rata bergerak 3 hari'))
    fig.update_layout(title='Revenue Aktual vs Prediksi 23–25 Mei 2025',
                      template='plotly_white', xaxis_title='Tanggal', yaxis_title='USD ($)')
    st.plotly_chart(fig, use_container_width=True)

# ============================================================
# HALAMAN 7 — FOOD COST & PROFIT
# ============================================================
elif halaman == 'Food Cost & Profit':
    st.subheader('Food Cost & Profit — Margin 8 Menu')
    st.metric('Margin Rata-rata', f"{menu_cost['margin'].mean() * 100:.2f}%")
    kat_menu = st.multiselect('Kategori menu', sorted(menu_cost['kategori'].unique()),
                              default=sorted(menu_cost['kategori'].unique()))
    tampil_menu = menu_cost[menu_cost['kategori'].isin(kat_menu)].copy()
    tampil_menu['margin_pct'] = tampil_menu['margin'] * 100

    warna_margin = [RED if m < 0.25 else NAVY for m in tampil_menu['margin']]
    fig = go.Figure(go.Bar(x=tampil_menu['menu'], y=tampil_menu['margin_pct'],
                           marker_color=warna_margin,
                           text=[f'{m:.1f}%' for m in tampil_menu['margin_pct']],
                           textposition='outside'))
    fig.update_layout(title='Margin per Menu (%) — merah: margin < 25%',
                      template='plotly_white', xaxis_title='Menu', yaxis_title='Margin (%)')
    st.plotly_chart(fig, use_container_width=True)

    rendah = tampil_menu[tampil_menu['margin'] < 0.25]
    if not rendah.empty:
        st.error(f"Low Margin Alert: {', '.join(rendah['menu'])} — margin di bawah 25%. "
                 f"Pasta Alfredo hanya {tampil_menu.loc[tampil_menu['menu'] == 'Pasta Alfredo', 'margin'].iloc[0] * 100:.1f}% "
                 f"karena food cost $9,24 dari harga $10,50.")
    st.dataframe(
        tampil_menu[['menu', 'kategori', 'food_cost', 'harga_jual', 'margin_pct']]
        .rename(columns={'food_cost': 'Food Cost ($)', 'harga_jual': 'Harga Jual ($)',
                         'margin_pct': 'Margin (%)'}),
        use_container_width=True,
    )

st.caption('Sumber: data sintetis yang dibuat di dalam kode (seed 42). '
           'Angka di atas dihitung ulang dari filter yang aktif, kecuali okupansi dan margin rata-rata.')
