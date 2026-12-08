# toss-trader 자동화를 Windows 작업 스케줄러에 등록한다 (macOS launchd 와 같은 시각, KST).
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts\windows\install_tasks.ps1
#   ... -Uninstall   # 세 작업 제거
# 맥 launchd 와 동시에 켜두지 말 것(같은 날 이중 매수 위험) — 맥은 launchctl bootout 으로 내린다.
param([switch]$Uninstall)

$Names = 'TossTrader-DCA', 'TossTrader-Scoreboard', 'TossTrader-AgentLoop'
if ($Uninstall) {
    $Names | ForEach-Object { Unregister-ScheduledTask -TaskName $_ -Confirm:$false -ErrorAction SilentlyContinue }
    'removed: ' + ($Names -join ', '); return
}

$Repo = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$Runner = Join-Path $PSScriptRoot 'run_task.ps1'
function Act($job) {
    New-ScheduledTaskAction -Execute 'powershell.exe' -WorkingDirectory $Repo `
        -Argument "-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File `"$Runner`" -Job $job"
}
# 놓친 실행은 깨어나면 바로(StartWhenAvailable), 절전 중이면 깨워서(WakeToRun), 중복 실행 금지.
function Set-Opts($hours) {
    New-ScheduledTaskSettingsSet -StartWhenAvailable -WakeToRun -AllowStartIfOnBatteries `
        -DontStopIfGoingOnBatteries -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Hours $hours)
}
$Principal = New-ScheduledTaskPrincipal -UserId $env:USERNAME -LogonType Interactive -RunLevel Limited

$dca = '23:35', '00:45', '02:00' | ForEach-Object { New-ScheduledTaskTrigger -Daily -At $_ }
Register-ScheduledTask -TaskName 'TossTrader-DCA' -Force -Action (Act 'dca') -Trigger $dca `
    -Settings (Set-Opts 1) -Principal $Principal -Description 'toss-trader 적립 매수(run_dca.py --auto)' | Out-Null

Register-ScheduledTask -TaskName 'TossTrader-Scoreboard' -Force -Action (Act 'scoreboard') `
    -Trigger (New-ScheduledTaskTrigger -Daily -At '06:25') -Settings (Set-Opts 1) -Principal $Principal `
    -Description 'toss-trader 일일 스코어보드(페이퍼 장부 전진)' | Out-Null

Register-ScheduledTask -TaskName 'TossTrader-AgentLoop' -Force -Action (Act 'agentloop') `
    -Trigger (New-ScheduledTaskTrigger -Weekly -DaysOfWeek Saturday -At '10:00') -Settings (Set-Opts 3) `
    -Principal $Principal -Description 'toss-trader 에이전트 팀 루프(주 1회)' | Out-Null

Get-ScheduledTask -TaskName 'TossTrader-*' | Get-ScheduledTaskInfo | Select-Object TaskName, NextRunTime
