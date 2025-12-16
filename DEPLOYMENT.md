# 🚀 Panduan Deployment ke Streamlit Cloud

## Persiapan

1. **Pastikan semua file sudah ada:**
   ```
   ├── app.py
   ├── requirements.txt
   ├── README.md
   └── .streamlit/config.toml (opsional)
   ```

2. **Push ke GitHub:**
   ```bash
   git init
   git add .
   git commit -m "Initial commit: TA-10 Streamlit App"
   git branch -M main
   git remote add origin <your-github-repo-url>
   git push -u origin main
   ```

## Deployment via Web Interface

### Langkah 1: Login
1. Buka [https://share.streamlit.io/](https://share.streamlit.io/)
2. Login dengan akun GitHub Anda
3. Authorize Streamlit untuk mengakses repository GitHub

### Langkah 2: Deploy App
1. Klik tombol **"New app"**
2. Isi form:
   - **Repository**: Pilih repository yang berisi `app.py`
   - **Branch**: Pilih branch (biasanya `main` atau `master`)
   - **Main file path**: `app.py`
   - **App URL**: (opsional) custom URL untuk aplikasi Anda
3. Klik **"Deploy"**

### Langkah 3: Tunggu Deployment
- Streamlit akan otomatis:
  - Install dependencies dari `requirements.txt`
  - Menjalankan `app.py`
  - Membuat URL publik untuk aplikasi Anda

### Langkah 4: Akses Aplikasi
- Setelah deployment selesai, Anda akan mendapatkan URL seperti:
  `https://your-app-name.streamlit.app`

## Deployment via CLI (Alternatif)

1. **Install Streamlit CLI:**
   ```bash
   pip install streamlit
   ```

2. **Login:**
   ```bash
   streamlit login
   ```

3. **Deploy:**
   ```bash
   streamlit deploy
   ```

## Troubleshooting

### Error: "Module not found"
- Pastikan semua dependencies ada di `requirements.txt`
- Pastikan versi Python yang digunakan kompatibel (Streamlit Cloud menggunakan Python 3.9-3.11)

### Error: "App failed to start"
- Cek log error di dashboard Streamlit Cloud
- Pastikan `app.py` tidak ada syntax error
- Pastikan semua import statement benar

### Aplikasi lambat
- Optimasi kode untuk mengurangi waktu komputasi
- Gunakan caching dengan `@st.cache_data` untuk data yang tidak berubah

## Update Aplikasi

1. **Update kode di repository GitHub**
2. Streamlit Cloud akan otomatis:
   - Detect perubahan
   - Redeploy aplikasi
   - Update URL yang sama

Atau manual:
- Buka dashboard Streamlit Cloud
- Klik **"Reboot app"** atau **"Redeploy"**

## Konfigurasi Lanjutan

### Environment Variables
Jika perlu environment variables:
1. Buka dashboard Streamlit Cloud
2. Pilih aplikasi Anda
3. Klik **"Settings"** → **"Secrets"**
4. Tambahkan secrets dalam format TOML

### Custom Domain
- Streamlit Cloud tidak mendukung custom domain di tier gratis
- Untuk custom domain, gunakan Streamlit Enterprise

## Tips Optimasi

1. **Gunakan Caching:**
   ```python
   @st.cache_data
   def expensive_computation():
       # ... kode yang mahal
       return result
   ```

2. **Lazy Loading:**
   - Jangan import library besar di awal
   - Import hanya saat diperlukan

3. **Optimasi Visualisasi:**
   - Gunakan `st.pyplot(fig, use_container_width=True)`
   - Batasi jumlah data yang diplot

## Monitoring

- Dashboard Streamlit Cloud menyediakan:
  - View count
  - Error logs
  - Performance metrics
  - Usage statistics

## Support

- Dokumentasi: [https://docs.streamlit.io/](https://docs.streamlit.io/)
- Community: [https://discuss.streamlit.io/](https://discuss.streamlit.io/)
- GitHub Issues: [https://github.com/streamlit/streamlit/issues](https://github.com/streamlit/streamlit/issues)

