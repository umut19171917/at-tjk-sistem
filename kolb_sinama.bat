@echo off
REM K179: Kol B sinama - 1 komiser liste + dunun 1 idman sayfasi; dosya yazmaz, ciktiyi veri\kolb\tani.txt dosyasina koyar.
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
cd /d "%~dp0"
.venv\Scripts\python.exe kod\kolb_topla.py --sinama > veri\kolb\tani.txt 2>&1
