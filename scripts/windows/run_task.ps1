# Windows 작업 스케줄러가 부르는 실행 래퍼 (macOS launchd plist 3종의 윈도우판).
#   powershell -NoProfile -ExecutionPolicy Bypass -File scripts\windows\run_task.ps1 -Job dca|scoreboard|agentloop
# 로그 경로는 launchd 와 같게 data\*.log 에 이어 쓴다.
param([Parameter(Mandatory)][ValidateSet('dca', 'scoreboard', 'agentloop')][string]$Job)

$ErrorActionPreference = 'Continue'
$Repo = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Set-Location $Repo
$env:PYTHONPATH = Join-Path $Repo 'src'
$env:PYTHONUTF8 = '1'
$env:PYTHONIOENCODING = 'utf-8'
$Py = (Get-Command python).Source

switch ($Job) {
    'dca' {
        $out = 'data\launchd.out.log'; $err = 'data\launchd.err.log'
        $exe = $Py; $argv = @('scripts\run_dca.py', '--auto')
    }
    'scoreboard' {
        $out = 'data\scoreboard.launchd.out.log'; $err = 'data\scoreboard.launchd.err.log'
        $exe = $Py; $argv = @('scripts\daily_scoreboard.py')
    }
    'agentloop' {
        $out = 'data\agentloop.launchd.out.log'; $err = 'data\agentloop.launchd.err.log'
        # run_agent_cycle.sh 의 맥 기본 경로를 윈도우 경로로 덮어쓴다(Git Bash 로 실행).
        $env:AGENTLOOP_MAIN = $Repo -replace '\\', '/'
        $env:AGENTLOOP_WORKTREE = (Join-Path (Split-Path -Parent $Repo) 'toss-trader-loop') -replace '\\', '/'
        $env:LOOP_PYTHON = $Py -replace '\\', '/'
        $env:CLAUDE_BIN = (Get-Command claude).Source -replace '\\', '/'
        $exe = 'C:\Program Files\Git\bin\bash.exe'
        $argv = @('scripts/loop/run_agent_cycle.sh', '--reason', 'weekly-sat')
    }
}

$tmpOut = New-TemporaryFile; $tmpErr = New-TemporaryFile
$p = Start-Process -FilePath $exe -ArgumentList $argv -WorkingDirectory $Repo -NoNewWindow -Wait -PassThru `
    -RedirectStandardOutput $tmpOut -RedirectStandardError $tmpErr
Get-Content $tmpOut -Encoding UTF8 | Add-Content $out -Encoding UTF8
Get-Content $tmpErr -Encoding UTF8 | Add-Content $err -Encoding UTF8
Remove-Item $tmpOut, $tmpErr
exit $p.ExitCode
