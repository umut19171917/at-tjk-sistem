@echo off
REM K179: "TJK KolB Topla" gorevini DURDURUR (silmez). Yeniden acmak: schtasks /Change /TN "TJK KolB Topla" /ENABLE
chcp 65001 >nul
cd /d "%~dp0"
schtasks /Change /TN "TJK KolB Topla" /DISABLE > veri\kolb\tani.txt 2>&1
schtasks /Query /TN "TJK KolB Topla" >> veri\kolb\tani.txt 2>&1
