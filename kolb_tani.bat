@echo off
REM K179: Kol B tani - gorev tanimini ve toplayici durumunu veri\kolb\tani.txt dosyasina yazar.
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
cd /d "%~dp0"
schtasks /Query /TN "TJK KolB Topla" /V /FO LIST > veri\kolb\tani.txt 2>&1
echo ---- TJK Takip ---- >> veri\kolb\tani.txt
schtasks /Query /TN "TJK Takip" /V /FO LIST >> veri\kolb\tani.txt 2>&1
echo ---- guc ---- >> veri\kolb\tani.txt
powershell -NoProfile -Command "Get-CimInstance Win32_Battery | Select-Object BatteryStatus,EstimatedChargeRemaining | Format-List; foreach ($t in @(TJK KolB Topla,TJK Takip)) { $x = Get-ScheduledTask -TaskName $t; $t + : AllowStartIfOnBatteries= + $x.Settings.DisallowStartIfOnBatteries +  (Disallow) StopIfGoingOnBatteries= + $x.Settings.StopIfGoingOnBatteries +  WakeToRun= + $x.Settings.WakeToRun +  MultipleInstances= + $x.Settings.MultipleInstances }" >> veri\kolb\tani.txt 2>&1
echo ---- durum ---- >> veri\kolb\tani.txt
.venv\Scripts\python.exe kod\kolb_topla.py --durum >> veri\kolb\tani.txt 2>&1
echo ---- cikis kodu %ERRORLEVEL% ---- >> veri\kolb\tani.txt
