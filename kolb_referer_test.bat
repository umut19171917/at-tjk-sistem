@echo off
REM K180 tani: galop sorgusu Referer ile betige cevap veriyor mu (TEK istek). Sonuc veri\kolb\tani.txt
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
cd /d "%~dp0"
.venv\Scripts\python.exe kod\kolb_referer_test.py > veri\kolb\tani.txt 2>&1
