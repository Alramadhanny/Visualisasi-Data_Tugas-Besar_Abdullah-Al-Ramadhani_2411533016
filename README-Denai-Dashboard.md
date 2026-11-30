# Dasbor Analitik Restoran Denai — The Olive Restaurant

Dashboard Streamlit 7 halaman untuk restoran fiktif Denai (The Olive Restaurant),
3 cabang di Kairo, Mesir. Dibangun berdasarkan `app_denai.py` dan Laporan
Proyek Akhir Visualisasi Data "Dasbor Analitik Restoran Denai: Pemantauan
Operasional dan Profitabilitas" (Abdullah Al Ramadhani, 2411533016).

## File yang dibutuhkan

| File | Isi |
| --- | --- |
| `app_denai_dashboard.py` | Kode utama dashboard Streamlit (7 halaman) |
| `requirements-denai.txt` | Daftar library Python yang harus diinstal |
| `README-Denai-Dashboard.md` | File ini — cara menjalankan dan penjelasan dashboard |
| `setup_env.bat` | Sekali klik untuk membuat virtual environment (`.venv`) dan menginstal library |

Semua library diinstal di dalam virtual environment (`.venv`) di folder
proyek ini, bukan di Python sistem. Jadi Python di laptop kamu tetap bersih
dan tidak bentrok dengan proyek lain.

File asli `app_denai.py` (satu halaman, tema oranye) tidak dibutuhkan lagi
untuk menjalankan dashboard ini, karena fungsi datanya sudah disalin utuh
ke dalam `app_denai_dashboard.py`.

## Cara menjalankan

### 1. Siapkan Python

Butuh Python 3.12. Cek versinya:

```bash
python --version
```

### 2. Buat virtual environment dan instal library (sekali saja)

Cara paling mudah, double-klik saja:

```
setup_env.bat
```

File ini akan membuat folder `.venv`, mengaktifkannya, lalu menginstal
library dari `requirements-denai.txt`. Tunggu sampai muncul tulisan
"Selesai", lalu tutup jendelanya.

Isi `requirements-denai.txt`:

```
streamlit
plotly
pandas
numpy
```

Kalau mau lewat PowerShell manual, perintahnya sama dengan yang dilakukan
`setup_env.bat`:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-denai.txt
```

> Kalau PowerShell menolak mengaktifkan venv dengan pesan tentang
> execution policy, jalankan dulu perintah ini sekali saja, lalu ulangi
> aktivasi di atas:
> ```powershell
> Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
> ```

### 3. Jalankan dashboard — pakai command di CMD

Jalankan dashboard lewat CMD (Command Prompt), bukan dengan double-klik
file `.bat`. Caranya:

1. Buka CMD di folder proyek. Caranya: buka folder hasil ekstrak di
   File Explorer, klik address bar, ketik `cmd`, lalu tekan Enter.
   Atau buka CMD biasa lalu pindah ke folder itu:
   ```cmd
   cd /d "D:\lokasi\folder\dashboard-denai"
   ```
   Sesuaikan path-nya dengan lokasi folder kamu.
2. Aktifkan virtual environment:
   ```cmd
   .venv\Scripts\activate.bat
   ```
   Kalau berhasil, prompt CMD akan diawali `(.venv)`, misalnya
   `(.venv) C:\Users\Lenovo\...`.
3. Jalankan Streamlit:
   ```cmd
   python -m streamlit run app_denai_dashboard.py
   ```
4. Browser akan terbuka otomatis ke:
   ```
   http://localhost:8501
   ```
   Kalau browser tidak terbuka sendiri, salin alamat itu dan buka manual
   di browser.

Untuk menghentikan dashboard, kembali ke CMD dan tekan `Ctrl + C`,
lalu ketik `deactivate` untuk keluar dari virtual environment.

> Catatan: perintah di atas hanya menjalankan dashboard di laptop sendiri
> (localhost). Dashboard ini belum di-deploy ke internet.
> Folder `.venv` tidak perlu dikirim atau di-zip — cukup kirim 4 file
> di atas, dan penerima tinggal menjalankan `setup_env.bat` di laptopnya.

## 7 halaman dashboard

Pindah halaman lewat menu **Navigasi** di sidebar kiri.

| Halaman | Isi |
| --- | --- |
| **Dashboard** | Ringkasan: 6 KPI, penjualan per jam, revenue per hari per cabang, insight otomatis, 12 pesanan terbaru |
| **Orders** | 12 pesanan terbaru, filter tipe Dine-in/Takeaway dan hanya terlambat, grafik revenue per tipe dan terlambat per station |
| **Tables** | Denah 40 meja Floor 1, okupansi, filter status meja, dan ubah status meja (disimpan selama sesi berjalan) |
| **Kitchen** | Median waktu persiapan 5 station, box plot waktu persiapan, Grill ditandai bottleneck |
| **Inventory** | Donut status stok, grafik stok vs batas minimum, tabel 9 bahan baku |
| **Reports** | Revenue per cabang, revenue per hari per cabang, heatmap revenue jam x tanggal, prediksi 3 hari ke depan |
| **Food Cost & Profit** | Margin 8 menu, filter kategori menu, tabel food cost dan harga jual |

## Filter

Filter di sidebar diterapkan ke semua halaman:

- **Rentang tanggal** — 16–22 Mei 2025 (data hanya ada pada rentang ini).
- **Cabang** — Main Branch, New Cairo, 6th of October (boleh pilih lebih dari satu).
- **Reset filter** — tombol di sidebar untuk kembali ke semua tanggal dan semua cabang.

Filter tambahan ada di halaman masing-masing, misalnya filter tipe pesanan
di Orders, filter status meja di Tables, filter kategori bahan di Inventory,
dan filter kategori menu di Food Cost & Profit.

Angka KPI, grafik, dan prediksi dihitung ulang dari data yang terfilter,
kecuali okupansi meja dan margin rata-rata yang memakai data penuh
(sesuai laporan Bab 6.6).

## Data

Data dibuat sendiri di dalam kode, lewat fungsi `muat_data()` — tidak ada
file CSV eksternal, dan fungsi ini **tidak diubah** dari `app_denai.py`
supaya angkanya sama persis dengan laporan:

- Data sintetis, `seed 42`, 600 pesanan, 16–22 Mei 2025.
- 8 menu, 9 bahan baku, 40 meja.
- Total revenue **$36.257,52**.
- Pesanan terlambat **167 dari 600 (27,83%)** — terlambat artinya waktu
  persiapan di atas 20 menit.
- Median waktu persiapan Grill **21,45 menit** (bottleneck).
- Margin Pasta Alfredo hanya **12,0%** (food cost $9,24 dari harga $10,50).
- Margin rata-rata 8 menu **70,02%**.
- Bahan Low Stock **5 dari 9**.
- Meja terisi **33 dari 40 (82,5%)**.

## Insight otomatis

Dashboard menampilkan peringatan otomatis berdasarkan 5 aturan:

1. Grill bottleneck — median Grill di atas 20 menit.
2. Low Margin Alert — ada menu bermargin di bawah 25%.
3. Pesan ulang bahan Low Stock.
4. Pesanan terlambat tinggi — di atas 25% dari pesanan terfilter.
5. Meja hampir penuh — okupansi di atas 80%.

## Prediksi 3 hari ke depan

Halaman Reports menampilkan prediksi revenue 23–25 Mei 2025 dengan dua
metode sederhana: rata-rata bergerak 3 hari dan regresi linear.
Karena hanya ada 7 hari data dan trennya hampir datar (R² = 0,016),
prediksi ini hanya baseline — jangan dipakai sebagai ramalan pasti.

## Desain

Warna mengikuti design system laporan Bab 5.3:

- Primary (biru royal): `#2563EB`
- Secondary (biru navy): `#1E40AF`
- Success (hijau): `#16A34A`
- Warning (amber): `#D97706`
- Danger (merah): `#DC2626`
- Neutral (abu-abu): `#9CA3AF`
- Cabang 6th of October: ungu `#7C3AED`
- Station Drinks: cyan-teal `#0891B2`

## Kalau ada error

| Masalah | Cara mengatasi |
| --- | --- |
| `streamlit: command not found` | Pastikan virtual environment aktif — prompt CMD harus diawali `(.venv)`. Kalau belum, jalankan `.venv\Scripts\activate.bat` dulu, baru `python -m streamlit run app_denai_dashboard.py` |
| `ModuleNotFoundError: No module named 'plotly'` (atau pandas/numpy) | Pastikan `.venv` aktif, lalu jalankan `pip install -r requirements-denai.txt` |
| Dashboard kosong / "Tidak ada pesanan pada filter ini" | Longgarkan rentang tanggal atau pilih lagi semua cabang di sidebar |
| Port 8501 sudah dipakai | Jalankan dengan port lain: `streamlit run app_denai_dashboard.py --server.port 8502` |
| Dashboard tidak jalan saat double-klik file `.bat` | Jangan jalankan dashboard dengan double-klik. Buat folder `.venv` tetap pakai `setup_env.bat` (double-klik, sekali saja), tapi untuk menjalankan dashboard pakai command di CMD seperti di langkah 3 di atas, supaya pesan error-nya terlihat |
| Jendela CMD langsung menutup / tidak ada pesan | Jalankan lewat CMD seperti di langkah 3, jangan double-klik. Kalau ada error, salin pesan yang muncul di CMD |
