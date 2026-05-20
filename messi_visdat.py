import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Dashboard Gol Lionel Messi",
    layout="wide",
)

def get_data():
    file_path = "messi_all_goals.xlsx"
    df = pd.read_excel(file_path)
    df.columns = df.columns.str.strip()
    df['date'] = pd.to_datetime(df['date'])
    df['season'] = df['season'].astype(str)
    return df

df_master = get_data()

st.title("Dashboard Gol Lionel Messi")
st.markdown("Dashboard ini menampilkan analisis gol berdasarkan data **Messi All Goals**.")
st.title("Tabel Data")
st.dataframe(df_master)

# ── SIDEBAR FILTER ──────────────────────────────────────────────────────────────
st.sidebar.header("🔽 Filter Data")

daftar_musim = sorted(df_master['season'].unique())
filter_musim = st.sidebar.multiselect("Musim (Season)", options=daftar_musim, default=daftar_musim)

daftar_klub = sorted(df_master['club'].unique())
filter_klub = st.sidebar.multiselect("Klub (Club)", options=daftar_klub, default=daftar_klub)

daftar_kompetisi = sorted(df_master['competition'].unique())
filter_kompetisi = st.sidebar.multiselect("Kompetisi (Competition)", options=daftar_kompetisi, default=daftar_kompetisi)

daftar_venue = sorted(df_master['venue'].unique())
filter_venue = st.sidebar.multiselect("Kandang/Tandang (Venue)", options=daftar_venue, default=daftar_venue)

daftar_jenis_gol = sorted(df_master['goal_type'].unique())
filter_jenis_gol = st.sidebar.multiselect("Jenis Gol (Goal Type)", options=daftar_jenis_gol, default=daftar_jenis_gol)

daftar_posisi = sorted(df_master['player_position'].unique())
filter_posisi = st.sidebar.multiselect("Posisi Pemain (Position)", options=daftar_posisi, default=daftar_posisi)

# ── APPLY FILTER ────────────────────────────────────────────────────────────────
df = df_master[
    (df_master['season'].isin(filter_musim)) &
    (df_master['club'].isin(filter_klub)) &
    (df_master['competition'].isin(filter_kompetisi)) &
    (df_master['venue'].isin(filter_venue)) &
    (df_master['goal_type'].isin(filter_jenis_gol)) &
    (df_master['player_position'].isin(filter_posisi))
].copy()

if df.empty:
    st.warning("Tidak ada data yang sesuai dengan filter.")
    st.stop()

# ── METRIK ──────────────────────────────────────────────────────────────────────
kolom_metrik1, kolom_metrik2, kolom_metrik3 = st.columns(3)

with kolom_metrik1:
    st.metric("Total Gol", len(df))
with kolom_metrik2:
    st.metric("Total Musim", df['season'].nunique())
with kolom_metrik3:
    st.metric("Total Kompetisi", df['competition'].nunique())

st.divider()

# ── GRAFIK 1 & 2 ────────────────────────────────────────────────────────────────
kolom1, kolom2 = st.columns(2)

with kolom1:
    st.subheader("1. Tren Karier Messi per Klub")
    df_tren_karier = df.groupby(['season', 'club']).size().reset_index(name='jumlah_gol')
    fig_tren_karier = px.line(df_tren_karier, x='season', y='jumlah_gol', color='club', markers=True)
    fig_tren_karier.update_xaxes(type='category')
    st.plotly_chart(fig_tren_karier, use_container_width=True)

with kolom2:
    st.subheader("2. Tren Gol per Posisi Tiap Musim")
    df_tren_posisi = df.groupby(['season', 'player_position']).size().reset_index(name='jumlah_gol')
    fig_tren_posisi = px.line(df_tren_posisi, x='season', y='jumlah_gol', color='player_position', markers=True)
    fig_tren_posisi.update_xaxes(type='category')
    st.plotly_chart(fig_tren_posisi, use_container_width=True)

# ── GRAFIK 3 & 4 ────────────────────────────────────────────────────────────────
kolom3, kolom4 = st.columns(2)

with kolom3:
    st.subheader("3. Home vs Away per Musim")
    df_home_away = df.groupby(['season', 'venue']).size().reset_index(name='jumlah_gol')
    fig_home_away = px.area(df_home_away, x='season', y='jumlah_gol', color='venue')
    fig_home_away.update_xaxes(type='category')
    st.plotly_chart(fig_home_away, use_container_width=True)

with kolom4:
    st.subheader("4. Gol per Menit Berdasarkan Kompetisi")
    urutan_menit = ['0-15', '16-30', '31-45', '46-60', '61-75', '76-90', '91+']
    df_menit = df.groupby(['goal_minute_bucket', 'competition']).size().reset_index(name='jumlah_gol')
    fig_menit = px.bar(
        df_menit, x='goal_minute_bucket', y='jumlah_gol', color='competition', barmode='stack',
        category_orders={'goal_minute_bucket': urutan_menit}
    )
    st.plotly_chart(fig_menit, use_container_width=True)

# ── GRAFIK 5 & 6 ────────────────────────────────────────────────────────────────
kolom5, kolom6 = st.columns(2)

with kolom5:
    st.subheader("5. Jenis Gol per Posisi Pemain")
    df_jenis_gol = df.groupby(['goal_type', 'player_position']).size().reset_index(name='jumlah_gol')
    fig_jenis_gol = px.bar(df_jenis_gol, x='goal_type', y='jumlah_gol', color='player_position', barmode='stack')
    st.plotly_chart(fig_jenis_gol, use_container_width=True)

with kolom6:
    st.subheader("6. Assist Partner Terbaik per Klub")
    df_ada_assist = df[df['assist_player'] != 'Not Applicable']
    df_assist_per_klub = df_ada_assist.groupby(['assist_player', 'club']).size().reset_index(name='jumlah_assist')
    top15_assist = df_ada_assist['assist_player'].value_counts().nlargest(15).index
    df_assist_top15 = df_assist_per_klub[df_assist_per_klub['assist_player'].isin(top15_assist)]
    fig_assist = px.bar(
        df_assist_top15, y='assist_player', x='jumlah_assist', color='club',
        orientation='h', barmode='stack'
    )
    st.plotly_chart(fig_assist, use_container_width=True)

st.divider()

# ── GRAFIK 7 & 8 ────────────────────────────────────────────────────────────────
kolom7, kolom8 = st.columns(2)

with kolom7:
    st.subheader("7. Heatmap Kompetisi vs Jenis Gol")
    df_heatmap_kompetisi = df.groupby(['competition', 'goal_type']).size().reset_index(name='jumlah_gol')
    df_pivot_kompetisi = df_heatmap_kompetisi.pivot(
        index='competition', columns='goal_type', values='jumlah_gol'
    ).fillna(0)
    fig_heatmap_kompetisi = px.imshow(df_pivot_kompetisi, text_auto=True, aspect='auto')
    st.plotly_chart(fig_heatmap_kompetisi, use_container_width=True)

with kolom8:
    st.subheader("8. Heatmap Produktivitas Menit vs Lawan (Top 15)")
    top15_lawan = df['opponent'].value_counts().nlargest(15).index
    df_top15_lawan = df[df['opponent'].isin(top15_lawan)]
    df_heatmap_produktivitas = df_top15_lawan.groupby(
        ['goal_minute_bucket', 'opponent']
    ).size().reset_index(name='jumlah_gol')
    df_pivot_produktivitas = df_heatmap_produktivitas.pivot(
        index='goal_minute_bucket', columns='opponent', values='jumlah_gol'
    ).fillna(0)
    df_pivot_produktivitas = df_pivot_produktivitas.reindex(
        [m for m in urutan_menit if m in df_pivot_produktivitas.index]
    )
    fig_heatmap_produktivitas = px.imshow(df_pivot_produktivitas, text_auto=True, aspect='auto')
    st.plotly_chart(fig_heatmap_produktivitas, use_container_width=True)

st.divider()

# ── GRAFIK 9 ─────────────────────────────────────────────────────────────────────
st.subheader("9. Distribusi Gol: Posisi Pemain vs Jenis Gol (Matrix)")
df_matrix_posisi_gol = df.groupby(['player_position', 'goal_type']).size().reset_index(name='jumlah_gol')
df_pivot_matrix = df_matrix_posisi_gol.pivot(
    index='player_position', columns='goal_type', values='jumlah_gol'
).fillna(0)
fig_matrix = px.imshow(df_pivot_matrix, text_auto=True, aspect='auto')
st.plotly_chart(fig_matrix, use_container_width=True)
