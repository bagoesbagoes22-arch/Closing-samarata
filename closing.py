import streamlit as st
import pandas as pd
from datetime import datetime

# --- KONFIGURASI HALAMAN ---
st.set_page_config(page_title="Closingan Samarata", page_icon="💰")

st.title("💰 Closingan Kedai Samarata")
st.caption("Kalkulator Setoran Harian (Tanpa Database)")

# --- CSS SEDIKIT BIAR RAPI ---
st.markdown("""
<style>
    [data-testid="stMetricValue"] {
        font-size: 1.5rem;
    }
</style>
""", unsafe_allow_html=True)

# --- 1. BAGIAN PEMASUKAN (INCOME) ---
st.subheader("1. Sumber Pemasukan")
col1, col2 = st.columns(2)

with col1:
    cash = st.number_input("💵 Tunai (Cash)", min_value=0, step=1000, value=0)
    qris = st.number_input("📱 QRIS", min_value=0, step=1000, value=0)

with col2:
    grab = st.number_input("🟢 GrabFood", min_value=0, step=1000, value=0)
    shopee = st.number_input("🟠 ShopeeFood", min_value=0, step=1000, value=0)

# Catatan tambahan di judul (misal: grab belum cair)
catatan_income = st.text_input("Catatan Income (Opsional)", placeholder="Contoh: Grab 117k blm di tf")

# Hitung Total Income
total_income = cash + qris + grab + shopee

# Tampilkan Total Sementara
st.info(f"Total Income: **Rp {total_income:,}**".replace(",", "."))


# --- 2. BAGIAN PENGELUARAN (POTONGAN) ---
st.divider()
st.subheader("2. Daftar Potongan")
st.caption("Masukkan nama karyawan/kebutuhan (Mbebes, Jarwo, Listrik, dll)")

# Template Data Awal (Kosong)
data_awal = pd.DataFrame(
    [
        {"Nama": "Mbebes", "Nominal": 0, "Keterangan": ""},
        {"Nama": "Jarwo", "Nominal": 0, "Keterangan": ""},
        {"Nama": "", "Nominal": 0, "Keterangan": ""}, # Baris kosong tambahan
    ]
)

# EDITOR TABEL (Bisa tambah/hapus baris)
df_potongan = st.data_editor(
    data_awal,
    num_rows="dynamic", # Ini kuncinya! Bisa tambah baris tak terbatas
    column_config={
        "Nama": st.column_config.TextColumn("Nama (Siapa?)", width="medium"),
        "Nominal": st.column_config.NumberColumn("Nominal (Rp)", min_value=0, format="Rp %d"),
        "Keterangan": st.column_config.TextColumn("Ket (Opsional)", width="small"),
    },
    use_container_width=True,
    key="editor_potongan"
)

# Hitung Total Potongan
total_potongan = df_potongan["Nominal"].sum()
sisa_bersih = total_income - total_potongan


# --- 3. PREVIEW & OUTPUT ---
st.divider()

# Tampilan Angka Besar
c1, c2, c3 = st.columns(3)
c1.metric("Total Income", f"{total_income:,}".replace(",", "."))
c2.metric("Total Potong", f"{total_potongan:,}".replace(",", "."))
c3.metric("SISA BERSIH", f"{sisa_bersih:,}".replace(",", "."), delta=sisa_bersih)

if st.button("📄 BUAT LAPORAN TEKS", type="primary", use_container_width=True):
    
    # --- LOGIKA PEMBUATAN TEKS WA ---
    
    # 1. Header Tanggal & Income
    tanggal_ini = datetime.now().strftime("%d %B") # Contoh: 29 November
    # Ubah format bulan ke Indo manual dikit (opsional, default Inggris)
    bulan_indo = {
        "January": "Januari", "February": "Februari", "March": "Maret", "April": "April",
        "May": "Mei", "June": "Juni", "July": "Juli", "August": "Agustus",
        "September": "September", "October": "Oktober", "November": "November", "December": "Desember"
    }
    tgl_obj = datetime.now()
    nama_bulan = bulan_indo[tgl_obj.strftime("%B")]
    tgl_str = f"{tgl_obj.day} {nama_bulan}"
    
    # Format Income
    laporan = f"income {tgl_str} = {total_income:,}".replace(",", ".")
    
    # Tambah catatan income jika ada
    if catatan_income:
        laporan += f"\n({catatan_income})"
        
    laporan += "\npotong\n"
    
    # 2. Loop rincian potongan
    # Kita filter dulu yang nominalnya > 0 atau Namanya ada isinya
    df_valid = df_potongan[df_potongan["Nominal"] > 0]
    
    for index, row in df_valid.iterrows():
        nama = row["Nama"]
        nominal = int(row["Nominal"])
        ket = row["Keterangan"]
        
        # Format angka rupiah
        nom_str = f"{nominal:,}".replace(",", ".")
        
        # Format baris: - nama = nominal (ket)
        baris = f"- {nama} = {nom_str}"
        if ket:
            baris += f" ({ket})"
        
        laporan += baris + "\n"
        
    # 3. Footer Sisa
    # Jika minus, formatnya "- 455.000"
    if sisa_bersih < 0:
        sisa_str = f"- {abs(sisa_bersih):,}".replace(",", ".")
    else:
        sisa_str = f"{sisa_bersih:,}".replace(",", ".")
        
    laporan += f"sisa = {sisa_str}"
    
    # --- TAMPILKAN OUTPUT ---
    st.success("Laporan Siap Disalin!")
    st.code(laporan, language=None)