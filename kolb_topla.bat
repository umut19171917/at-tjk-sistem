@echo off
REM K179 / BEKLEYENLER #33: Kol B toplayicisi - ELLE kullanim (gorev pythonw ile sessiz calisir).
REM   kolb_topla.bat --sinama   : 1 liste + 1 idman sayfasi ceker, dosya yazmaz
REM   kolb_topla.bat --durum    : ne kadari toplandi
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
cd /d "%~dp0"
.venv\Scripts\python.exe kod\kolb_topla.py %*
pause
