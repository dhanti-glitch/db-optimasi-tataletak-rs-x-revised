import streamlit as st
import numpy as np
import random
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import time

st.set_page_config(page_title="Optimasi Tata Letak RS X", layout="wide", page_icon="🏥")

# ─── CSS ─────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
.metric-card {
    background: linear-gradient(135deg, #1e3a5f 0%, #2d5986 100%);
    border-radius: 12px;
    padding: 20px;
    color: white;
    text-align: center;
    margin-bottom: 10px;
}
.metric-card .label { font-size: 13px; opacity: 0.8; margin-bottom: 4px; }
.metric-card .value { font-size: 28px; font-weight: 700; }
.section-header {
    background: linear-gradient(90deg, #1e3a5f, transparent);
    padding: 8px 16px;
    border-radius: 8px;
    color: white;
    font-weight: 600;
    margin: 16px 0 8px 0;
}
.dept-tag {
    display: inline-block;
    background: rgba(74, 144, 217, 0.15);
    color: inherit;
    border: 1px solid rgba(74, 144, 217, 0.3);
    border-radius: 20px;
    padding: 4px 12px;
    font-size: 13px;
    margin: 3px;
    font-weight: 500;
}
.flow-legend {
    background: rgba(74, 144, 217, 0.12);
    border-left: 4px solid #4A90D9;
    padding: 12px 16px;
    border-radius: 4px;
    font-size: 13px;
    margin: 8px 0;
    color: inherit;
}
.info-box {
    background: rgba(74, 144, 217, 0.12);
    border: 1px solid rgba(74, 144, 217, 0.35);
    border-radius: 8px;
    padding: 14px;
    margin: 8px 0;
    font-size: 13px;
    color: inherit;
}
.assignment-row {
    display: flex;
    align-items: center;
    padding: 6px 0;
    border-bottom: 1px solid #f0f0f0;
    font-size: 14px;
}
</style>
""", unsafe_allow_html=True)

# ─── DATA ────────────────────────────────────────────────────────────────────
DEPT_KECIL = [
    "Manual Charging (F3)", "Cardiology (F6)", "Internal Medicine (F9)",
    "Endocrinology (F12)", "Ultrasound Dept (F17)"
]
FLOW_KECIL = np.array([
    [0, 3213, 566, 404, 13538],
    [3213, 0, 0, 0, 0],
    [566, 0, 0, 0, 0],
    [404, 0, 0, 0, 0],
    [13538, 0, 0, 0, 0],
], dtype=float)
DIST_KECIL = np.array([
    [0, 47, 126, 110, 73],
    [47, 0, 162, 148, 111],
    [126, 162, 0, 45, 69],
    [110, 148, 45, 0, 46],
    [73, 111, 69, 46, 0],
], dtype=float)

DEPT_SEDANG = [
    "Pediatrics (F1)", "Obstetrics Gynecology (F2)", "Manual Charging (F3)",
    "Cardiology (F6)", "Neurology (F7)", "Hepatobiliary Surgery (F8)",
    "Internal Medicine (F9)", "Ophthalmology (F10)", "Rheumatology (F11)",
    "Endocrinology (F12)", "Nephrology (F13)", "Ultrasound Dept (F17)"
]
FLOW_SEDANG = np.array([
    [0,76687,0,819,135,1368,819,5630,0,3432,9082,13732],
    [76687,0,40951,2055,1917,2746,1097,5712,0,0,268,0],
    [0,40951,0,3213,2072,4225,566,0,0,404,9372,13538],
    [819,2055,3213,0,0,0,0,926,161,0,0,0],
    [135,1917,2072,0,0,0,196,1538,196,0,0,0],
    [1368,2746,4225,0,0,0,0,0,301,0,0,0],
    [819,1097,566,0,196,0,0,1954,418,0,0,0],
    [5630,5712,0,926,1538,0,1954,0,0,282,0,0],
    [0,0,0,161,196,301,418,0,0,1686,0,226],
    [3432,0,404,0,0,0,0,282,1686,0,0,0],
    [9082,268,9372,0,0,0,0,0,0,0,0,0],
    [13732,0,13538,0,0,0,0,0,226,0,0,0],
], dtype=float)
DIST_SEDANG = np.array([
    [0,12,36,44,110,126,94,63,130,102,65,126],
    [12,0,24,75,108,70,124,86,93,106,58,70],
    [36,24,0,47,110,73,126,71,95,110,46,73],
    [44,75,47,0,148,111,162,52,96,148,49,111],
    [110,108,110,148,0,46,46,136,47,30,108,46],
    [126,70,73,111,46,0,69,141,63,46,119,27],
    [94,124,126,162,46,69,0,102,34,45,84,69],
    [63,86,71,52,136,141,102,0,64,118,29,141],
    [130,93,95,96,47,63,34,64,0,47,56,63],
    [102,106,110,148,30,46,45,118,47,0,100,46],
    [65,58,46,49,108,119,84,29,56,100,0,119],
    [126,70,73,111,46,27,69,141,63,46,119,0],
], dtype=float)

DEPT_BESAR = [
    "Pediatrics (F1)", "Obstetrics Gynecology (F2)", "Manual Charging (F3)",
    "Machine Charges (F4)", "Pharmacy (F5)", "Cardiology (F6)",
    "Neurology (F7)", "Hepatobiliary Surgery (F8)", "Internal Medicine (F9)",
    "Ophthalmology (F10)", "Rheumatology (F11)", "Endocrinology (F12)",
    "Nephrology (F13)", "Surgical (F14)", "Orthopedics (F15)",
    "Dentistry (F16)", "Ultrasound Dept (F17)", "Dermatology (F18)",
    "Otolaryngology (F19)"
]
FLOW_BESAR = np.array([
    [0,76687,0,0,0,819,135,1368,819,5630,0,3432,9082,0,0,0,13732,0,2136],
    [76687,0,40951,0,0,2055,1917,2746,1097,5712,0,0,268,0,0,0,0,0,1783],
    [0,40951,0,0,0,3213,2072,4225,566,0,0,404,9372,0,0,0,13538,0,0],
    [0,0,0,0,1250,0,0,0,0,0,0,0,0,890,340,0,0,0,0],
    [0,0,0,1250,0,0,0,0,0,0,0,0,0,560,210,0,0,180,0],
    [819,2055,3213,0,0,0,0,0,0,926,161,0,0,0,0,0,0,0,0],
    [135,1917,2072,0,0,0,0,0,196,1538,196,0,0,0,0,0,0,0,0],
    [1368,2746,4225,0,0,0,0,0,0,0,301,0,0,0,0,0,0,0,0],
    [819,1097,566,0,0,0,196,0,0,1954,418,0,0,0,0,0,0,0,0],
    [5630,5712,0,0,0,926,1538,0,1954,0,0,282,0,0,0,0,0,0,0],
    [0,0,0,0,0,161,196,301,418,0,0,1686,0,0,0,0,226,0,0],
    [3432,0,404,0,0,0,0,0,0,282,1686,0,0,0,0,0,0,0,0],
    [9082,268,9372,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [0,0,0,890,560,0,0,0,0,0,0,0,0,0,750,320,0,0,0],
    [0,0,0,340,210,0,0,0,0,0,0,0,0,750,0,180,0,0,0],
    [0,0,0,0,0,0,0,0,0,0,0,0,0,320,180,0,0,240,160],
    [13732,0,13538,0,0,0,0,0,0,0,226,0,0,0,0,0,0,0,0],
    [0,0,0,0,180,0,0,0,0,0,0,0,0,0,0,240,0,0,310],
    [2136,1783,0,0,0,0,0,0,0,0,0,0,0,0,0,160,0,310,0],
], dtype=float)
DIST_BESAR = np.array([
    [0,12,36,55,80,44,110,126,94,63,130,102,65,148,162,175,126,190,210],
    [12,0,24,48,70,75,108,70,124,86,93,106,58,140,155,168,70,182,202],
    [36,24,0,30,55,47,110,73,126,71,95,110,46,125,140,152,73,165,185],
    [55,48,30,0,25,65,90,85,100,75,80,95,50,110,125,138,85,148,168],
    [80,70,55,25,0,88,105,95,115,90,95,110,65,100,115,128,95,138,158],
    [44,75,47,65,88,0,148,111,162,52,96,148,49,130,145,158,111,168,188],
    [110,108,110,90,105,148,0,46,46,136,47,30,108,80,95,108,46,118,138],
    [126,70,73,85,95,111,46,0,69,141,63,46,119,70,85,98,27,108,128],
    [94,124,126,100,115,162,46,69,0,102,34,45,84,90,105,118,69,128,148],
    [63,86,71,75,90,52,136,141,102,0,64,118,29,120,135,148,141,158,178],
    [130,93,95,80,95,96,47,63,34,64,0,47,56,75,90,103,63,113,133],
    [102,106,110,95,110,148,30,46,45,118,47,0,100,85,100,113,46,123,143],
    [65,58,46,50,65,49,108,119,84,29,56,100,0,115,130,143,119,153,173],
    [148,140,125,110,100,130,80,70,90,120,75,85,115,0,45,58,70,68,88],
    [162,155,140,125,115,145,95,85,105,135,90,100,130,45,0,25,85,55,75],
    [175,168,152,138,128,158,108,98,118,148,103,113,143,58,25,0,98,40,60],
    [126,70,73,85,95,111,46,27,69,141,63,46,119,70,85,98,0,108,128],
    [190,182,165,148,138,168,118,108,128,158,113,123,153,68,55,40,108,0,35],
    [210,202,185,168,158,188,138,128,148,178,133,143,173,88,75,60,128,35,0],
], dtype=float)

DEFAULT_PARAMS = {
    "Data Kecil (n=5)":   dict(popsize=30,  elite_count=1, pc=0.8,  pm=0.2,  max_gen=200),
    "Data Sedang (n=12)": dict(popsize=80,  elite_count=3, pc=0.85, pm=0.15, max_gen=500),
    "Data Besar (n=19)":  dict(popsize=150, elite_count=5, pc=0.85, pm=0.15, max_gen=800),
}
DATASETS = {
    "Data Kecil (n=5)":   {"flow": FLOW_KECIL,  "dist": DIST_KECIL,  "dept": DEPT_KECIL,  "n": 5},
    "Data Sedang (n=12)": {"flow": FLOW_SEDANG, "dist": DIST_SEDANG, "dept": DEPT_SEDANG, "n": 12},
    "Data Besar (n=19)":  {"flow": FLOW_BESAR,  "dist": DIST_BESAR,  "dept": DEPT_BESAR,  "n": 19},
}

# ─── ALGORITMA GENETIKA ──────────────────────────────────────────────────────
def calc_objective(perm, flow, dist):
    n = len(perm)
    z = 0.0
    for a in range(n):
        for b in range(n):
            z += flow[a][b] * dist[perm[a]][perm[b]]
    return z

def fitness(z):
    return 1.0 / (z + 1)

def order_crossover(p1, p2):
    n = len(p1)
    c1, c2 = sorted(random.sample(range(n), 2))
    child = [None] * n
    child[c1:c2] = p1[c1:c2]
    remaining = [g for g in p2 if g not in child]
    idx = 0
    for i in range(n):
        if child[i] is None:
            child[i] = remaining[idx]; idx += 1
    return child

def reciprocal_mutation(chrom):
    c = chrom[:]
    i, j = random.sample(range(len(c)), 2)
    c[i], c[j] = c[j], c[i]
    return c

def run_ga(flow, dist, n, popsize, elite_count, pc, pm, max_gen, progress_cb=None):
    pop = [random.sample(range(n), n) for _ in range(popsize)]
    history, avg_history = [], []
    best_overall, best_z_overall = None, float('inf')
    for gen in range(max_gen):
        zvals = [calc_objective(c, flow, dist) for c in pop]
        fits  = [fitness(z) for z in zvals]
        order = sorted(range(popsize), key=lambda i: fits[i], reverse=True)
        pop   = [pop[i] for i in order]
        zvals = [zvals[i] for i in order]
        best_z = zvals[0]
        avg_z  = float(np.mean(zvals))
        if best_z < best_z_overall:
            best_z_overall = best_z
            best_overall   = pop[0][:]
        history.append(best_z)
        avg_history.append(avg_z)
        if progress_cb:
            progress_cb(gen + 1, max_gen, best_z)
        new_pop = [pop[i][:] for i in range(elite_count)]
        while len(new_pop) < popsize:
            p1, p2 = random.choices(pop[:max(2, popsize // 2)], k=2)
            child = order_crossover(p1, p2) if random.random() < pc else p1[:]
            if random.random() < pm:
                child = reciprocal_mutation(child)
            new_pop.append(child)
        pop = new_pop
    return best_overall, best_z_overall, history, avg_history

# ─── UI ──────────────────────────────────────────────────────────────────────
st.title("🏥 Optimasi Tata Letak Departemen Rumah Sakit X")
st.caption("Quadratic Assignment Problem (QAP) — Algoritma Genetika | Kelompok 8, Universitas Airlangga 2026")

# ── SIDEBAR ──
st.sidebar.header("⚙️ Pengaturan")
data_choice = st.sidebar.selectbox("Pilih Dataset", list(DATASETS.keys()))
data   = DATASETS[data_choice]
n      = data["n"]
params = DEFAULT_PARAMS[data_choice]

st.sidebar.markdown("---")
st.sidebar.subheader("🧬 Parameter Algoritma Genetika")
with st.sidebar.expander("ℹ️ Panduan Parameter", expanded=False):
    st.markdown("""
    - **Ukuran Populasi**: Jumlah solusi yang dicoba tiap generasi. Lebih besar = lebih akurat, tapi lebih lambat.
    - **Jumlah Elite**: Solusi terbaik yang langsung dipertahankan ke generasi berikutnya.
    - **Prob. Crossover**: Peluang dua solusi digabung untuk menghasilkan solusi baru.
    - **Prob. Mutasi**: Peluang solusi mengalami perubahan acak kecil.
    - **Maks. Generasi**: Berapa kali proses evolusi diulang.
    """)

popsize     = st.sidebar.slider("Ukuran Populasi",  10, 200, params["popsize"],     10)
elite_count = st.sidebar.slider("Jumlah Elite",      1,  10, params["elite_count"],  1)
pc          = st.sidebar.slider("Prob. Crossover", 0.5, 1.0, params["pc"],         0.05)
pm          = st.sidebar.slider("Prob. Mutasi",    0.0, 0.5, params["pm"],         0.05)
max_gen     = st.sidebar.slider("Maks. Generasi",   10, 1000, params["max_gen"],    10)

st.sidebar.markdown("---")
st.sidebar.subheader("📊 Info Dataset")
st.sidebar.info(f"""
**{data_choice}**
- Jumlah departemen: **{n}**
- Total lokasi tersedia: **{n}**
- Kombinasi solusi: **{n}!**
""")

run_btn = st.sidebar.button("🚀 Jalankan Optimasi", type="primary", use_container_width=True)

# ── TABS ──
tab1, tab2, tab3 = st.tabs(["📊 Hasil Optimasi", "🔢 Data Matrix", "📖 Tentang"])

# ── Tab Data Matrix ──
with tab2:
    st.subheader("🔢 Data Matrix")
    st.markdown("""
    <div class="info-box">
    Tab ini menampilkan dua matriks utama yang digunakan dalam optimasi:<br>
    <b>Matriks Aliran (Flow)</b> menunjukkan seberapa sering pasien/staf berpindah antar departemen — 
    semakin merah, semakin tinggi frekuensi perpindahannya.<br>
    <b>Matriks Jarak (Distance)</b> menunjukkan jarak fisik antar lokasi di rumah sakit (dalam meter) — 
    semakin biru gelap, semakin jauh jaraknya.<br><br>
    <b>Tujuan optimasi:</b> menempatkan departemen yang sering berinteraksi (aliran tinggi) 
    sedekat mungkin satu sama lain, sehingga total biaya perjalanan menjadi minimum.
    </div>
    """, unsafe_allow_html=True)

    dept_labels = [f"D{i+1}" for i in range(n)]
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**📌 Matriks Aliran (Flow)**")
        st.markdown("""
        <div class="flow-legend">
        Nilai = jumlah pergerakan pasien/staf per periode antar dua departemen.<br>
        <b>Warna merah tua</b> = aliran sangat tinggi (harus ditempatkan berdekatan).
        </div>
        """, unsafe_allow_html=True)
        fig, ax = plt.subplots(figsize=(6, 5))
        im = ax.imshow(data["flow"], cmap="YlOrRd")
        ax.set_xticks(range(n)); ax.set_yticks(range(n))
        ax.set_xticklabels(dept_labels, fontsize=7)
        ax.set_yticklabels(dept_labels, fontsize=7)
        # Tambahkan label nilai pada sel yang besar
        max_flow = data["flow"].max()
        for i in range(n):
            for j in range(n):
                val = data["flow"][i][j]
                if val > max_flow * 0.3:
                    ax.text(j, i, f'{int(val):,}', ha='center', va='center', fontsize=5.5,
                            color='white' if val > max_flow*0.6 else 'black', fontweight='bold')
        plt.colorbar(im, ax=ax)
        ax.set_title("Flow Matrix (frekuensi pergerakan)", fontsize=9)
        st.pyplot(fig); plt.close()

    with col2:
        st.markdown("**📌 Matriks Jarak (Distance)**")
        st.markdown("""
        <div class="flow-legend">
        Nilai = jarak fisik antar dua lokasi dalam meter.<br>
        <b>Warna biru tua</b> = lokasi sangat berjauhan (hindari menempatkan dept. sibuk di sini).
        </div>
        """, unsafe_allow_html=True)
        fig, ax = plt.subplots(figsize=(6, 5))
        im = ax.imshow(data["dist"], cmap="Blues")
        ax.set_xticks(range(n)); ax.set_yticks(range(n))
        ax.set_xticklabels(dept_labels, fontsize=7)
        ax.set_yticklabels(dept_labels, fontsize=7)
        plt.colorbar(im, ax=ax)
        ax.set_title("Distance Matrix (meter)", fontsize=9)
        st.pyplot(fig); plt.close()

    st.markdown("---")
    st.markdown("**📋 Keterangan Kode Departemen**")
    st.markdown("""
    <div class="info-box">
    Kode <b>D1, D2, ...</b> pada matriks di atas merujuk pada departemen berikut. 
    Kode dalam kurung (misal F1, F2) adalah kode internal rumah sakit.
    </div>
    """, unsafe_allow_html=True)

    # Tampilkan dalam grid
    cols_dept = st.columns(3)
    for i, d in enumerate(data["dept"]):
        with cols_dept[i % 3]:
            st.markdown(f"""
            <div style="background:rgba(74,144,217,0.12);border:1px solid rgba(74,144,217,0.3);border-radius:8px;padding:8px 12px;margin:4px 0;font-size:13px">
            <b style="color:#4A90D9">D{i+1}</b> &nbsp;|&nbsp; {d}
            </div>
            """, unsafe_allow_html=True)

# ── Tab Tentang ──
with tab3:
    st.markdown("""
    ### Tentang Program Ini
    Program ini mengimplementasikan **Algoritma Genetika** untuk menyelesaikan
    **Quadratic Assignment Problem (QAP)** dalam konteks optimasi tata letak
    departemen Rumah Sakit "X".

    #### Operator yang digunakan:
    - **Seleksi** : Elitisme — individu terbaik dipertahankan langsung
    - **Crossover** : Order Crossover (OX) — menjaga validitas permutasi
    - **Mutasi** : Reciprocal Exchange Mutation — menukar dua gen secara acak

    #### Fungsi Objektif:
    ```
    Z = Σ F[a][b] × D[π(a)][π(b)]
    ```
    Minimasi total biaya = (frekuensi aliran) × (jarak antar lokasi)

    #### Dataset:
    - **Data Kecil (n=5)** : 5 departemen
    - **Data Sedang (n=12)** : 12 departemen
    - **Data Besar (n=19)** : 19 departemen

    #### Referensi:
    Laporan Kelompok 8, Program Studi S-1 Matematika,
    Fakultas Sains dan Teknologi, Universitas Airlangga, 2026.
    """)

# ── Tab Hasil ──
with tab1:
    if not run_btn:
        # Landing state yang informatif
        st.markdown("### 👋 Selamat datang di Dashboard Optimasi Tata Letak RS X")
        col_info1, col_info2, col_info3 = st.columns(3)
        with col_info1:
            st.markdown("""
            <div class="metric-card">
                <div class="label">📌 Masalah</div>
                <div class="value" style="font-size:16px">Quadratic Assignment Problem</div>
            </div>
            """, unsafe_allow_html=True)
        with col_info2:
            st.markdown("""
            <div class="metric-card">
                <div class="label">🧬 Metode</div>
                <div class="value" style="font-size:16px">Algoritma Genetika</div>
            </div>
            """, unsafe_allow_html=True)
        with col_info3:
            st.markdown("""
            <div class="metric-card">
                <div class="label">🏥 Objek</div>
                <div class="value" style="font-size:16px">Rumah Sakit X</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("#### 🎯 Cara Menggunakan Dashboard")
        step1, step2, step3, step4 = st.columns(4)
        with step1:
            st.info("**1️⃣ Pilih Dataset**\n\nPilih ukuran data (kecil/sedang/besar) di sidebar kiri")
        with step2:
            st.info("**2️⃣ Atur Parameter**\n\nSesuaikan parameter Algoritma Genetika sesuai kebutuhan")
        with step3:
            st.info("**3️⃣ Jalankan**\n\nKlik tombol 🚀 Jalankan Optimasi di sidebar")
        with step4:
            st.info("**4️⃣ Lihat Hasil**\n\nHasil tata letak optimal akan muncul di sini")

        st.markdown("---")
        st.markdown("#### 📂 Dataset yang Dipilih Saat Ini")
        st.markdown(f"**{data_choice}** — {n} departemen")
        cols_preview = st.columns(min(n, 4))
        for i, d in enumerate(data["dept"][:min(n,4)]):
            with cols_preview[i]:
                st.markdown(f"""
                <div style="background:rgba(74,144,217,0.12);border:1px solid rgba(74,144,217,0.3);border-radius:8px;padding:10px;text-align:center;font-size:12px">
                <b>D{i+1}</b><br>{d}
                </div>
                """, unsafe_allow_html=True)
        if n > 4:
            st.caption(f"... dan {n-4} departemen lainnya. Lihat tab **Data Matrix** untuk selengkapnya.")

    else:
        # Progress area
        prog_bar  = st.progress(0)
        prog_text = st.empty()

        # Live convergence di expander supaya tidak memenuhi layar
        with st.expander("📡 Live Progress Konvergensi (klik untuk lihat)", expanded=True):
            hist_placeholder = st.empty()
        hist_so_far = []

        def update_progress(g, total, best_z):
            prog_bar.progress(int(g / total * 100))
            prog_text.text(f"⏳ Generasi {g}/{total} — Nilai objektif terbaik saat ini: {best_z:,.0f}")
            hist_so_far.append(best_z)
            if g % max(1, total // 20) == 0 or g == total:
                fig, ax = plt.subplots(figsize=(8, 2.5))
                ax.plot(hist_so_far, color="#E94F37", linewidth=1.5)
                ax.set_xlabel("Generasi", fontsize=9)
                ax.set_ylabel("Nilai Objektif", fontsize=9)
                ax.set_title("Konvergensi Real-time", fontsize=10)
                ax.grid(True, alpha=0.3)
                hist_placeholder.pyplot(fig); plt.close()

        t0 = time.time()
        best_perm, best_z, history, avg_history = run_ga(
            data["flow"], data["dist"], n,
            popsize, elite_count, pc, pm, max_gen,
            progress_cb=update_progress
        )
        elapsed = time.time() - t0

        prog_bar.progress(100)
        prog_text.text(f"✅ Optimasi selesai dalam {elapsed:.2f} detik")

        st.markdown("---")

        # Metrics
        st.markdown("#### 📊 Ringkasan Hasil")
        col1, col2, col3, col4 = st.columns(4)
        improvement = (history[0] - history[-1]) / history[0] * 100
        col1.metric("🏆 Nilai Objektif Terbaik", f"{best_z:,.0f}", help="Semakin kecil semakin baik")
        col2.metric("📈 Perbaikan dari Generasi Awal", f"{improvement:.1f}%", help=f"Nilai objektif awal: {history[0]:,.0f}")
        col3.metric("⏱ Waktu Komputasi", f"{elapsed:.2f} s")
        col4.metric("🔁 Generasi", f"{max_gen}")

        st.markdown("---")

        # Layout visual
        st.markdown("#### 🗺️ Visualisasi Tata Letak Optimal")
        st.markdown("""
        <div class="info-box">
        Setiap kotak mewakili satu <b>lokasi fisik</b> di rumah sakit. 
        Warna menunjukkan departemen yang ditempatkan di lokasi tersebut.
        Tata letak ini meminimalkan total perjalanan antar departemen.
        </div>
        """, unsafe_allow_html=True)

        cols_layout = int(np.ceil(np.sqrt(n)))
        rows_layout = int(np.ceil(n / cols_layout))
        cmap = plt.cm.get_cmap("tab20", n)
        fig, ax = plt.subplots(figsize=(cols_layout * 2.5, rows_layout * 2.2))
        ax.set_xlim(0, cols_layout); ax.set_ylim(0, rows_layout)
        ax.axis("off")
        ax.set_title(f"Tata Letak Optimal — Nilai Objektif (Z): {best_z:,.0f}", fontsize=13, pad=12)
        for loc in range(n):
            col_pos = loc % cols_layout
            row_pos = rows_layout - 1 - (loc // cols_layout)
            dept_idx = best_perm[loc]
            rect = mpatches.FancyBboxPatch(
                (col_pos + 0.05, row_pos + 0.05), 0.9, 0.9,
                boxstyle="round,pad=0.05",
                facecolor=cmap(dept_idx), edgecolor="white", linewidth=2
            )
            ax.add_patch(rect)
            short = data['dept'][dept_idx].split('(')[1].rstrip(')')
            full  = data['dept'][dept_idx].split('(')[0].strip()
            ax.text(col_pos+0.5, row_pos+0.62, f"Lok {loc+1}", ha='center', fontsize=9, fontweight='bold', color='white')
            ax.text(col_pos+0.5, row_pos+0.42, short,          ha='center', fontsize=8, color='white')
            ax.text(col_pos+0.5, row_pos+0.22, full[:14],      ha='center', fontsize=6.5, color='white', alpha=0.9)
        st.pyplot(fig); plt.close()

        st.markdown("---")

        # Tabel penugasan — lebih rapi
        st.markdown("#### 📋 Detail Penugasan Departemen ke Lokasi")
        st.markdown("""
        <div class="info-box">
        Tabel ini menunjukkan hasil akhir penempatan: departemen mana ditempatkan di lokasi mana.
        </div>
        """, unsafe_allow_html=True)

        assignment = [0] * n
        for loc, dept in enumerate(best_perm):
            assignment[dept] = loc + 1

        col_a, col_b = st.columns(2)
        with col_a:
            st.markdown("**📍 Lokasi → Departemen**")
            for i, dept_idx in enumerate(best_perm):
                st.markdown(f"""
                <div style="display:flex;align-items:center;padding:5px 0;border-bottom:1px solid #f0f0f0;font-size:13px">
                <span style="background:#1e3a5f;color:white;border-radius:4px;padding:2px 8px;margin-right:8px;min-width:70px;text-align:center">Lokasi {i+1}</span>
                <span>{data['dept'][dept_idx]}</span>
                </div>
                """, unsafe_allow_html=True)
        with col_b:
            st.markdown("**🏥 Departemen → Lokasi**")
            for i, dept in enumerate(data['dept']):
                st.markdown(f"""
                <div style="display:flex;align-items:center;padding:5px 0;border-bottom:1px solid #f0f0f0;font-size:13px">
                <span style="background:#2d6a4f;color:white;border-radius:4px;padding:2px 8px;margin-right:8px;min-width:70px;text-align:center">Lokasi {assignment[i]}</span>
                <span>{dept}</span>
                </div>
                """, unsafe_allow_html=True)

        st.markdown("---")

        # Kurva konvergensi final
        st.markdown("#### 📈 Kurva Konvergensi Akhir")
        st.markdown("""
        <div class="info-box">
        <b>Kurva konvergensi</b> menunjukkan bagaimana kualitas solusi meningkat seiring bertambahnya generasi. 
        Garis merah = solusi terbaik, garis biru putus-putus = rata-rata populasi. 
        Semakin cepat kurva turun dan mendatar, semakin efisien algoritma bekerja.
        </div>
        """, unsafe_allow_html=True)
        fig, ax = plt.subplots(figsize=(10, 4))
        ax.plot(history,     color="#E94F37", linewidth=2, label="Nilai Terbaik (Best Z)")
        ax.plot(avg_history, color="#4A90D9", linewidth=1.5, linestyle="--", label="Rata-rata Populasi", alpha=0.7)
        ax.fill_between(range(len(history)), history, alpha=0.1, color="#E94F37")
        ax.set_xlabel("Generasi", fontsize=11)
        ax.set_ylabel("Nilai Objektif (Z)", fontsize=11)
        ax.set_title("Konvergensi Algoritma Genetika", fontsize=13)
        ax.legend(fontsize=10); ax.grid(True, alpha=0.3)
        st.pyplot(fig); plt.close()

        st.success(
            f"✅ Perbaikan dari generasi awal ke akhir: **{improvement:.1f}%**  "
            f"(dari {history[0]:,.0f} → {history[-1]:,.0f})"
        )
