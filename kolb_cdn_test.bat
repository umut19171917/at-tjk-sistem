@echo off
REM K180 tani: PDF sunucusu ve www.tjk.org betige cevap veriyor mu (3 istek). Sonuc veri\kolb\tani.txt
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
cd /d "%~dp0"
.venv\Scripts\python.exe kod\kolb_cdn_test.py > veri\kolb\tani.txt 2>&1
