# Installation Playground Annotate - Windows
# Usage: powershell -ExecutionPolicy Bypass -File install.ps1

Write-Host "Installation Playground Annotate..." -ForegroundColor Green

# 1. Python packages
pip install pillow pyautogui pywin32 tkinterdnd2

# 2. Create directories
New-Item -ItemType Directory -Force -Path "$env:USERPROFILE\playground" | Out-Null
New-Item -ItemType Directory -Force -Path "$env:USERPROFILE\.claude\hooks" | Out-Null
New-Item -ItemType Directory -Force -Path "$env:USERPROFILE\Pictures\Screenshots" | Out-Null

# 3. Copy files
Copy-Item "annotate.py" "$env:USERPROFILE\playground\annotate.py" -Force
Copy-Item "hooks\prompt-image-intercept.py" "$env:USERPROFILE\.claude\hooks\" -Force
Copy-Item "watcher.ps1" "$env:USERPROFILE\playground\" -Force

# 4. Configure Claude Code settings.json hook
$settingsPath = "$env:USERPROFILE\.claude\settings.json"
$settings = @{}

if (Test-Path $settingsPath) {
    $settings = Get-Content $settingsPath -Raw | ConvertFrom-Json -AsHashtable
}

$hookCmd = "python `"$env:USERPROFILE\.claude\hooks\prompt-image-intercept.py`""

$settings["hooks"] = @{
    "UserPromptSubmit" = @(
        @{
            hooks = @(
                @{
                    type    = "command"
                    command = $hookCmd
                }
            )
        }
    )
}

$settings | ConvertTo-Json -Depth 10 | Set-Content $settingsPath -Encoding UTF8

Write-Host ""
Write-Host "Installation complete!" -ForegroundColor Green
Write-Host "Usage: Win+Shift+S -> drag into Claude Code + Enter"
