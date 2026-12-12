# Weekly model retrain, after the daily brief run. Deploys only a better model.
$ErrorActionPreference = "Continue"
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$Python = Join-Path $Root ".venv\Scripts\python.exe"
$Log = Join-Path $Root ("data\logs\weekly_retrain_" + (Get-Date -Format "yyyyMMdd_HHmmss") + ".log")
New-Item -ItemType Directory -Path (Split-Path -Parent $Log) -Force | Out-Null
"[$(Get-Date -Format o)] Retrain task started." | Out-File -FilePath $Log -Encoding utf8

function Send-DesktopAlert {
    param([string]$Title, [string]$Text)
    try {
        Add-Type -AssemblyName System.Windows.Forms -ErrorAction Stop
        Add-Type -AssemblyName System.Drawing -ErrorAction Stop
        $Icon = New-Object System.Windows.Forms.NotifyIcon
        $Icon.Icon = [System.Drawing.SystemIcons]::Information
        $Icon.BalloonTipTitle = $Title
        $Icon.BalloonTipText = $Text.Substring(0, [Math]::Min(250, $Text.Length))
        $Icon.Visible = $true
        $Icon.ShowBalloonTip(30000)
        Start-Sleep -Seconds 6
        $Icon.Dispose()
    }
    catch {
    }
}

# Weekly: started by the daily task right after each Monday's run. One retrain a day.
$Done = Get-ChildItem (Split-Path -Parent $Log) -Filter ("weekly_retrain_" + (Get-Date -Format "yyyyMMdd") + "_*.log") -ErrorAction SilentlyContinue |
    Where-Object { $_.FullName -ne $Log -and (Select-String -Path $_.FullName -Pattern "^\[RETRAIN\]" -Quiet) }
# Only a finished retrain counts: one cut off (a closed window, 16 Nov 2026) runs again.
if ($Done) {
    "[$(Get-Date -Format o)] A retrain already ran today ($($Done[0].Name)); nothing to do." | Out-File -FilePath $Log -Encoding utf8 -Append
    exit 0
}

# Never compete with the daily brief for the CPU: wait for the scheduled run and
# for any manual pipeline, final-edition build or release gate still working.
function Test-BriefBusy {
    if ((Get-ScheduledTask -TaskName "CBSL News Intelligence Daily").State -eq "Running") { return $true }
    $busy = Get-CimInstance Win32_Process -Filter "Name='python.exe'" -ErrorAction SilentlyContinue |
        Where-Object { $_.CommandLine -match 'News Scrap' -and $_.CommandLine -match 'run_pipeline|resume_final_edition|run_integrated_release|news_release_gate' }
    return [bool]$busy
}
$Deadline = (Get-Date).AddHours(3)
while ((Test-BriefBusy) -and (Get-Date) -lt $Deadline) {
    "[$(Get-Date -Format o)] Waiting for the daily brief task to finish." | Out-File -FilePath $Log -Encoding utf8 -Append
    Start-Sleep -Seconds 60
}

Push-Location $Root
try {
    "[$(Get-Date -Format o)] Starting model training." | Out-File -FilePath $Log -Encoding utf8 -Append
    # Python runs in its own hidden window, its output in its own files: twice (30 Nov, 7 Dec 2026)
    # it was killed with a console Ctrl+C (0xC000013A) seconds or minutes in while sharing this
    # wrapper's console. Its own console cannot receive that signal. The output is copied into
    # this log as UTF-8 (2 Dec 2026: UTF-16 output hid the [RETRAIN] verdict).
    # Every Python process below, the trainer included, writes its lines at once (12 Dec 2026:
    # the trainer's output sat in a file buffer, so the log showed nothing until it ended).
    $env:PYTHONUNBUFFERED = "1"
    $Out = $Log -replace '\.log$', '.python.txt'
    $Err = $Log -replace '\.log$', '.python.err.txt'
    $Proc = Start-Process -FilePath $Python -WorkingDirectory $Root -WindowStyle Hidden -PassThru `
        -ArgumentList @('-u', ('"' + (Join-Path $Root "scripts\retrain_models.py") + '"')) `
        -RedirectStandardOutput $Out -RedirectStandardError $Err
    $null = $Proc.Handle  # keeps the exit code readable after the process ends (PowerShell 5.1)
    $Proc.WaitForExit()
    $Code = $Proc.ExitCode
    foreach ($Part in @($Out, $Err)) {
        if (Test-Path $Part) { Get-Content -Path $Part -Encoding UTF8 | Out-File -FilePath $Log -Encoding utf8 -Append }
    }
    # Always record how training ended (11 Dec 2026: the 30 Nov and 7 Dec logs stopped with no reason).
    "[$(Get-Date -Format o)] Model training exited $Code (0x$('{0:X8}' -f $Code))." | Out-File -FilePath $Log -Encoding utf8 -Append
}
catch {
    "[$(Get-Date -Format o)] Model training could not start: $($_.Exception.Message)" | Out-File -FilePath $Log -Encoding utf8 -Append
}
finally {
    Pop-Location
}
# The English shadow reviewer (8 Dec 2026) refits on every signed review, in its own hidden
# process. It is shadow only and not frozen, so its outcome never changes the verdict below.
try {
    $ShadowOut = $Log -replace '\.log$', '.shadow.txt'
    $Shadow = Start-Process -FilePath $Python -WorkingDirectory $Root -WindowStyle Hidden -PassThru `
        -ArgumentList @('-u', ('"' + (Join-Path $Root "scripts\auto_review.py") + '"'), 'train') `
        -RedirectStandardOutput $ShadowOut -RedirectStandardError ($ShadowOut -replace '\.txt$', '.err.txt')
    $null = $Shadow.Handle
    $Shadow.WaitForExit()
    "[$(Get-Date -Format o)] Shadow reviewer retrain exited $($Shadow.ExitCode); see $ShadowOut" | Out-File -FilePath $Log -Encoding utf8 -Append
}
catch {
    "[$(Get-Date -Format o)] Shadow reviewer retrain not started: $($_.Exception.Message)" | Out-File -FilePath $Log -Encoding utf8 -Append
}
$Verdict = (Select-String -Path $Log -Pattern "^\[RETRAIN\]" | Select-Object -Last 1).Line
# The verdict is printed only after the report is written and the freeze has run, so it
# is the proof of a finished retrain. 18 Nov 2026: Python exited 1 at shutdown after a
# complete retrain, and a finished run was reported as failed.
if ($Verdict -and $Code -ne 0) {
    "[$(Get-Date -Format o)] Python exited $Code after the verdict; the retrain had finished." | Out-File -FilePath $Log -Encoding utf8 -Append
}
if (-not $Verdict) {
    Send-DesktopAlert -Title "News model retrain FAILED" -Text "The live models are unchanged. See $Log"
    exit 1
}
# A finished retrain clears any request to rerun one that was stopped.
Remove-Item -Path (Join-Path $Root "data\review\model_retrain\pending.json") -ErrorAction SilentlyContinue
Send-DesktopAlert -Title "News model retrain finished" -Text $Verdict
exit 0
