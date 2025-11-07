# PowerShell script to associate .drop files with raindrop-launcher.bat
# This script must be run as Administrator

Write-Host "Setting up .drop file association..." -ForegroundColor Green

# Get the current script directory
$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$launcherPath = Join-Path $scriptDir "raindrop-launcher.bat"

# Check if running as administrator
$isAdmin = ([Security.Principal.WindowsPrincipal] [Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

if (-not $isAdmin) {
    Write-Host "ERROR: This script must be run as Administrator!" -ForegroundColor Red
    Write-Host "Right-click on this script and select 'Run as Administrator'" -ForegroundColor Yellow
    pause
    exit 1
}

# Check if launcher exists
if (-not (Test-Path $launcherPath)) {
    Write-Host "ERROR: raindrop-launcher.bat not found!" -ForegroundColor Red
    Write-Host "Expected location: $launcherPath" -ForegroundColor Yellow
    pause
    exit 1
}

# Convert to absolute path
$launcherPath = (Resolve-Path $launcherPath).Path

Write-Host "Launcher path: $launcherPath" -ForegroundColor Cyan

# Register the file type
$progId = "Raindrop.DropFile"
$extension = ".drop"
$description = "Raindrop Programming Language File"

try {
    # Create ProgID registry entries
    $progIdPath = "Registry::HKEY_CLASSES_ROOT\$progId"
    New-Item -Path $progIdPath -Force | Out-Null
    New-Item -Path "$progIdPath\shell" -Force | Out-Null
    New-Item -Path "$progIdPath\shell\open" -Force | Out-Null
    New-Item -Path "$progIdPath\shell\open\command" -Force | Out-Null
    
    Set-ItemProperty -Path $progIdPath -Name "(Default)" -Value $description
    
    # Set the command to run the launcher with the file path
    $command = "`"$launcherPath`" `"%1`""
    Set-ItemProperty -Path "$progIdPath\shell\open\command" -Name "(Default)" -Value $command
    
    # Associate .drop extension with the ProgID
    $extPath = "Registry::HKEY_CLASSES_ROOT\$extension"
    New-Item -Path $extPath -Force | Out-Null
    Set-ItemProperty -Path $extPath -Name "(Default)" -Value $progId
    
    # Set default icon (optional - you can customize this)
    New-Item -Path "$progIdPath\DefaultIcon" -Force | Out-Null
    Set-ItemProperty -Path "$progIdPath\DefaultIcon" -Name "(Default)" -Value "shell32.dll,1"
    
    Write-Host "`nSuccess! File association has been registered." -ForegroundColor Green
    Write-Host "You can now double-click .drop files to run them." -ForegroundColor Green
    Write-Host "`nNote: You may need to refresh Windows Explorer or log out and back in for the changes to take full effect." -ForegroundColor Yellow
    
} catch {
    Write-Host "ERROR: Failed to register file association: $_" -ForegroundColor Red
    pause
    exit 1
}

Write-Host "`nPress any key to exit..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")

