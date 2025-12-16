# TA-10: Simulasi Sistem Kaku (Stiff ODEs) - Aplikasi Web Streamlit

Aplikasi web interaktif untuk Tugas Akhir 10 tentang Simulasi Sistem Kaku dan Analisis Kestabilan Numerik menggunakan Streamlit.

## 📋 Deskripsi

Aplikasi ini memungkinkan pengguna untuk:
- Menguji berbagai metode numerik (Euler, RK4, RK45, Radau, BDF) pada sistem ODE kaku
- Menganalisis kegagalan metode eksplisit pada sistem kaku
- Membandingkan performa berbagai metode solver
- Memvisualisasikan hasil dalam berbagai format

## 🚀 Instalasi

1. Clone atau download repository ini

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## 💻 Menjalankan Aplikasi

### Lokal
```bash
streamlit run app.py
```

Aplikasi akan terbuka di browser pada `http://localhost:8501`

### Hosting di Streamlit Cloud

1. **Persiapan Repository:**
   - Push kode ke GitHub repository
   - Pastikan file `app.py` dan `requirements.txt` ada di root directory

2. **Deploy ke Streamlit Cloud:**
   - Buka [https://share.streamlit.io/](https://share.streamlit.io/)
   - Login dengan akun GitHub
   - Klik "New app"
   - Pilih repository dan branch
   - Set main file path: `app.py`
   - Klik "Deploy"

3. **Alternatif menggunakan Streamlit CLI:**
   ```bash
   streamlit deploy
   ```

## 📖 Cara Menggunakan

1. **Atur Parameter di Sidebar:**
   - Parameter μ (kekakuan): 1-2000
   - Kondisi awal: x(0) dan y(0)
   - Interval waktu: t_start dan t_end
   - Step size untuk metode eksplisit
   - Toleransi untuk metode adaptif

2. **Pilih Metode yang Akan Diuji:**
   - Centang metode yang ingin dianalisis
   - Minimal pilih 1 metode

3. **Jalankan Simulasi:**
   - Klik tombol "🚀 Jalankan Simulasi"
   - Tunggu proses selesai

4. **Lihat Hasil:**
   - **Tabel Kinerja**: Perbandingan waktu komputasi, jumlah evaluasi fungsi, dan status
   - **Visualisasi**: 
     - Solusi x(t) dan y(t)
     - Phase portrait
     - Perbandingan efisiensi
     - Adaptive step size

## 📊 Fitur

- ✅ Input parameter interaktif
- ✅ Perbandingan 5 metode numerik
- ✅ Visualisasi multi-tab
- ✅ Tabel kinerja dengan styling
- ✅ Download hasil dalam format CSV
- ✅ Analisis otomatis dan kesimpulan

## 🔧 Struktur File

```
.
├── app.py                 # Aplikasi Streamlit utama
├── requirements.txt       # Dependencies Python
├── README.md             # Dokumentasi ini
└── TA10_Stiff_ODEs_Analysis.ipynb  # Notebook Jupyter (opsional)
```

## 📝 Catatan

- Untuk sistem sangat kaku (μ > 1000), metode eksplisit (Euler, RK4) akan gagal
- Metode stiff solver (Radau, BDF) direkomendasikan untuk sistem kaku
- Waktu komputasi dapat bervariasi tergantung parameter yang dipilih

## 🐛 Troubleshooting

**Error: Module not found**
- Pastikan semua dependencies terinstall: `pip install -r requirements.txt`

**Aplikasi lambat**
- Kurangi interval waktu (t_end)
- Gunakan step size yang lebih besar untuk metode eksplisit
- Pilih hanya metode yang diperlukan

**Metode gagal**
- Ini normal untuk metode eksplisit pada sistem kaku
- Coba kurangi step size atau gunakan stiff solver

## 📄 Lisensi

Tugas Akhir untuk mata kuliah Pemodelan dan Simulasi / Metode Numerik

## 👤 Author

Dibuat untuk TUGAS AKHIR 10 (TA-10)

