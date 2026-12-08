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
# 계정 분리: 이 PC 의 gh 기본(active) 계정은 회사 계정이다. toss-trader 작업 프로세스에서만
# mingeonho1 토큰을 GH_TOKEN 으로 넣어 gh(PR 생성 등)가 개인 계정으로 나가게 한다.
# git push 는 레포 로컬 credential helper(gh auth token -u mingeonho1)가 같은 계정을 쓴다.
$tok = & gh auth token -u mingeonho1 2>$null
if ($LASTEXITCODE -eq 0 -and $tok) { $env:GH_TOKEN = "$tok".Trim() }
else { Add-Content 'data\gh_account.err.log' "$(Get-Date -Format o) [$Job] gh mingeonho1 토큰 없음 — gh auth login 필요" -Encoding UTF8 }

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
