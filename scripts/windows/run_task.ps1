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

# 자동 갱신: 실행 전에 origin/main 을 fast-forward 로 받아 온다(머지된 코드가 이 PC 에 반영되도록).
# - main 브랜치가 아니거나, reports\ 밖에 손으로 고친 추적 파일이 있으면 건드리지 않고 기록만 남긴다.
# - reports\*.md 는 매 실행이 다시 만드는 산출물이라, 백업 → 원복 → 갱신 → 백업본을 다시 덮어써 최신 결과를 지킨다.
# - 어떤 경우에도 작업 자체는 계속 실행한다(갱신 실패가 스케줄 작업을 막지 않음).
function Update-Repo {
    $log = 'data\auto_update.log'
    function Note($m) { Add-Content $log "$(Get-Date -Format o) [$Job] $m" -Encoding UTF8 }
    $branch = (& git rev-parse --abbrev-ref HEAD 2>$null | Out-String).Trim()
    if ($branch -ne 'main') { Note "skip: 현재 브랜치 '$branch'"; return }
    & git fetch -q origin main 2>$null
    if ($LASTEXITCODE -ne 0) { Note 'skip: git fetch 실패'; return }
    $head = (& git rev-parse HEAD | Out-String).Trim()
    $remote = (& git rev-parse origin/main | Out-String).Trim()
    if ($head -eq $remote) { return }
    $dirty = @(& git status --porcelain --untracked-files=no | ForEach-Object { $_.Substring(3) })
    $manual = @($dirty | Where-Object { $_ -notlike 'reports/*' })
    if ($manual.Count -gt 0) { Note "skip: reports 밖 수정 파일 있음 → $($manual -join ', ')"; return }
    $bk = Join-Path 'data' ("_update_backup\" + (Get-Date -Format 'yyyyMMdd_HHmmss'))
    foreach ($f in $dirty) {
        $dst = Join-Path $bk $f; New-Item -ItemType Directory -Force (Split-Path -Parent $dst) | Out-Null
        Copy-Item $f $dst -Force
    }
    if ($dirty.Count -gt 0) { & git checkout -- reports/ 2>$null }
    & git merge -q --ff-only origin/main 2>$null
    $ok = ($LASTEXITCODE -eq 0)
    foreach ($f in $dirty) { Copy-Item (Join-Path $bk $f) $f -Force }
    if ($ok) { Note "updated: $($head.Substring(0,7)) → $($remote.Substring(0,7)) (산출물 $($dirty.Count)개 보존)" }
    else { Note "fail: ff-only 병합 실패 — 그대로 $($head.Substring(0,7)) 에서 실행" }
}
Update-Repo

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
