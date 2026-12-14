@echo off
REM K179 / BEKLEYENLER #33: "TJK KolB Topla" zamanlanmis gorevini kurar (30 dkda bir, pythonw, pencere acmaz).
REM Gorev pencere disinda hemen cikar; pencere: takip "gun bitti" sonrasi .. ertesi sabah 10:15.
REM Kaldirmak icin: schtasks /Delete /TN "TJK KolB Topla" /F
chcp 65001 >nul
cd /d "%~dp0"
schtasks /Create /F /TN "TJK KolB Topla" /SC MINUTE /MO 30 /TR "\"%~dp0.venv\Scripts\pythonw.exe\" \"%~dp0kod\kolb_topla.py\""
schtasks /Run /TN "TJK KolB Topla"
schtasks /Query /TN "TJK KolB Topla"
pause
