param(
    # English edition date to shadow; defaults to today in local time.
    [string]$Date = ""
)

# Daily Sinhala shadow run. It writes only under pilots\sinhala_news\runs and never touches
# the English pipeline: it waits while the English daily run holds its lock and runs at
# below-normal priority.

$ErrorActionPreference = "Stop"
$Pilot = Split-Path -Parent $MyInvocation.MyCommand.Path
$Root = Split-Path -Parent (Split-Path -Parent $Pilot)
$Python = Join-Path $Root ".venv\Scripts\python.exe"
$LogRoot = Join-Path $Pilot "runs\logs"
New-Item -ItemType Directory -Path $LogRoot -Force | Out-Null
$Log = Join-Path $LogRoot ("shadow_{0}.log" -f (Get-Date -Format "yyyyMMdd_HHmmss"))

# The English task holds this mutex for its whole run (scripts\run_daily_news_task.ps1).
$English = New-Object System.Threading.Mutex($false, "Global\CBSL_NEWS_INTELLIGENCE_DAILY")
$Waited = 0
while (-not $English.WaitOne(0)) {
    if ($Waited -ge 120) {
        "English daily run still active after 120 minutes; Sinhala shadow run skipped." | Out-File $Log -Encoding utf8
        exit 4
    }
    Start-Sleep -Seconds 300
    $Waited += 5
}
# Release at once: the lock was only checked, so the English task can start at any time.
$English.ReleaseMutex()
$English.Dispose()

$Arguments = @("-B", "-X", "utf8", "-m", "pilots.sinhala_news", "daily", "--direct-http")
if ($Date) { $Arguments += @("--date", $Date) }

Push-Location $Root
try {
    $Process = Start-Process -FilePath $Python -ArgumentList $Arguments -NoNewWindow -PassThru `
        -RedirectStandardOutput $Log -RedirectStandardError "$Log.err"
    $null = $Process.Handle  # PowerShell 5.1 reports no exit code unless the handle is opened early
    try { $Process.PriorityClass = [System.Diagnostics.ProcessPriorityClass]::BelowNormal } catch {}
    $Process.WaitForExit()
    exit $Process.ExitCode
}
finally {
    Pop-Location
}
