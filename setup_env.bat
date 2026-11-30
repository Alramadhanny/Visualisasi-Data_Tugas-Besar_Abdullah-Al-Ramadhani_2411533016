@echo off
REM Setup virtual environment untuk Dashboard Denai (Windows)
REM Jalankan file ini sekali saja, dengan double-klik.
REM Semua perintah di bawah ini dijalankan dari folder file ini berada.

cd /d "%~dp0"
echo Folder kerja: %CD%
echo.

if not exist app_denai_dashboard.py (
    echo File app_denai_dashboard.py tidak ditemukan di folder ini.
    echo Jangan jalankan file ini dari dalam file ZIP.
    echo Ekstrak dulu dashboard-denai.zip, lalu jalankan dari folder hasil ekstrak.
    pause
    exit /b 1
)

python --version
if errorlevel 1 (
    echo.
    echo Python tidak ditemukan. Instal Python dulu dan centang "Add python.exe to PATH".
    pause
    exit /b 1
)

echo.
echo Membuat virtual environment (.venv)...
python -m venv .venv
if errorlevel 1 (
    echo.
    echo Gagal membuat .venv.
    pause
    exit /b 1
)

echo Mengaktifkan .venv dan menginstal library...
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements-denai.txt
if errorlevel 1 (
    echo.
    echo Gagal menginstal library. Cek koneksi internet, lalu jalankan lagi file ini.
    pause
    exit /b 1
)

echo.
echo Selesai. Virtual environment sudah siap.
echo Folder .venv sekarang ada di folder ini.
echo Untuk menjalankan dashboard, double-klik run_dashboard.bat
pause
