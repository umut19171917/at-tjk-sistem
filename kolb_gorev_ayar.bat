@echo off
REM K179: gorevin guc ayarini TJK Takip ile esitler, gorevi simdi calistirir, sonucu veri\kolb\tani.txt dosyasina yazar.
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File kod\kolb_gorev_ayar.ps1 > veri\kolb\tani.txt 2>&1
schtasks /Run /TN "TJK KolB Topla" >> veri\kolb\tani.txt 2>&1
timeout /t 15 /nobreak >nul
schtasks /Query /TN "TJK KolB Topla" /V /FO LIST >> veri\kolb\tani.txt 2>&1
echo ---- durum ---- >> veri\kolb\tani.txt
.venv\Scripts\python.exe kod\kolb_topla.py --durum >> veri\kolb\tani.txt 2>&1
