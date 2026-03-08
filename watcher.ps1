# Watcher - detects new screenshots and opens annotator
# Usage: powershell -ExecutionPolicy Bypass -File watcher.ps1

$WatchDir = "$env:USERPROFILE\Pictures\Screenshots"
$Annotate = "$env:USERPROFILE\playground\annotate.py"
$LogFile = "$env:USERPROFILE\playground\watcher.log"

New-Item -ItemType Directory -Force -Path $WatchDir | Out-Null

$Watcher = New-Object System.IO.FileSystemWatcher
$Watcher.Path = $WatchDir
$Watcher.Filter = "*.png"
$Watcher.EnableRaisingEvents = $true

"[watcher] Started at $(Get-Date)" | Add-Content $LogFile

Register-ObjectEvent $Watcher Created -Action {
    $file = $Event.SourceEventArgs.FullPath
    Start-Sleep -Milliseconds 500
    "[watcher] Detected: $file" | Add-Content $using:LogFile
    Start-Process python -ArgumentList "`"$using:Annotate`" `"$file`"" -WindowStyle Hidden
}

Write-Host "Watcher running on $WatchDir — press Ctrl+C to stop"

while ($true) { Start-Sleep -Seconds 5 }
