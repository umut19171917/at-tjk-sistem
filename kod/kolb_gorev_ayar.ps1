# K179: "TJK KolB Topla" gorevinin guc ayarlari TJK Takip ile ayni olsun (pilde de calis, pile gecince durma).
$ErrorActionPreference = 'Stop'
$s = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Hours 72)
Set-ScheduledTask -TaskName 'TJK KolB Topla' -Settings $s | Out-Null
$x = Get-ScheduledTask -TaskName 'TJK KolB Topla'
"KolB: DisallowStartIfOnBatteries=$($x.Settings.DisallowStartIfOnBatteries) StopIfGoingOnBatteries=$($x.Settings.StopIfGoingOnBatteries) MultipleInstances=$($x.Settings.MultipleInstances)"
$t = Get-ScheduledTask -TaskName 'TJK Takip'
"Takip: DisallowStartIfOnBatteries=$($t.Settings.DisallowStartIfOnBatteries) StopIfGoingOnBatteries=$($t.Settings.StopIfGoingOnBatteries)"
Get-CimInstance Win32_Battery | ForEach-Object { "Pil: BatteryStatus=$($_.BatteryStatus) (2=prizde) Sarj=%$($_.EstimatedChargeRemaining)" }
