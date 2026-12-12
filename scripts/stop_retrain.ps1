# Stop a running weekly retrain and have it run again after the next daily brief.
# Training cannot resume mid-way, so the next run starts from the beginning.
# Nothing is stopped once fine-tuning has finished: scoring, deployment and the
# freeze then take minutes, and cutting them off could leave a half-made switch.
$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$Marker = Join-Path $Root "data\review\model_retrain\pending.json"
$Log = Get-ChildItem (Join-Path $Root "data\logs") -Filter "weekly_retrain_*.log" -ErrorAction SilentlyContinue |
    Sort-Object LastWriteTime -Descending | Select-Object -First 1

$Runner = Get-CimInstance Win32_Process -Filter "Name='powershell.exe'" -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -match 'run_weekly_retrain\.ps1' }
$Trainer = Get-CimInstance Win32_Process -Filter "Name='python.exe'" -ErrorAction SilentlyContinue |
    Where-Object { $_.CommandLine -match 'News Scrap' -and $_.CommandLine -match 'retrain_models\.py' }
if (-not $Runner -and -not $Trainer) {
    Write-Output "No retrain is running."
    exit 0
}
if ($Log -and (Select-String -Path $Log.FullName -Pattern "FINETUNE COMPLETE|^\[RETRAIN\]" -Quiet)) {
    Write-Output "Fine-tuning has finished; letting the retrain complete (see $($Log.Name))."
    exit 0
}

foreach ($Process in @($Runner) + @($Trainer)) {
    if ($Process) { & taskkill.exe /PID $Process.ProcessId /T /F | Out-Null }
}
New-Item -ItemType Directory -Path (Split-Path -Parent $Marker) -Force | Out-Null
@{ stopped_at = (Get-Date -Format o); log = $(if ($Log) { $Log.Name } else { $null });
   reason = "stopped before finishing; run again after the next daily brief" } |
    ConvertTo-Json | Out-File -FilePath $Marker -Encoding utf8
if ($Log) {
    "[$(Get-Date -Format o)] Retrain stopped on request; it runs again after the next daily brief." |
        Out-File -FilePath $Log.FullName -Encoding utf8 -Append
}
Write-Output "Retrain stopped; it will run again after the next daily brief."
