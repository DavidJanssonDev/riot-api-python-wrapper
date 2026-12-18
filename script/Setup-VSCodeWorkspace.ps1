param(
    [string]$RepositoryRoot = (Get-Location).Path,
    [string]$ProfileName,
    [switch]$Force
)

$ErrorActionPreference = "Stop"

# Resolve the repostory and VS Code configuration directory.
$RepositoryRoot = (Resolve-Path $RepositoryRoot).Path
$VSCodeDirectory = Join-Path $RepositoryRoot ".vscode"


# Find VS Code CLI.
$CodeCommand = Get-Command code -ErrorAction SilentlyContinue

if (-not $CodeCommand) {
    throw "VS Code CLI 'code' was not found. Ensure it is available in PATH."
}

# Ask which profile to extract.
if ([string]::IsNullOrWhiteSpace($ProfileName)) {
    $ProfileName = Read-Host "Enter the name of the VS Code profile to export"
}

# VS Code user-data paths.
$UserDirectory = Join-Path $env:APPDATA "Code\User"
$ProfileDirectory = Join-Path $UserDirectory "profiles"
$StorageFile = Join-Path $UserDirectory "globalStorage\storage.json"

# Find the profile settings file.
if ($ProfileName -eq "Default") {
    $SettingsFile = Join-Path $UserDirectory "settings.json"
}
else {
    if (-not (Test-Path $StorageFile)) {
        throw "Could not locate VS Code profile metadata: $StorageFile"
    }

    $Storage = Get-Content $StorageFile -Raw | ConvertFrom-Json

    $Profile = $Storage.userDataProfiles |
        Where-Object { $_.name -eq $ProfileName } |
        Select-Object -First 1

    if (-not $Profile) {
        throw "Profile '$ProfileName' was not found."
    }

    $SettingsFile = Join-Path $ProfileDirectory "$($Profile.location)\settings.json"
}

# Extract extensions belonging to the selected profile.
Write-Host "Extracting extensions from '$ProfileName'..."

$Extensions = @(
    & code --list-extensions --profile "$ProfileName"
)

if ($LASTEXITCODE -ne 0) {
    throw "Failed to retrieve VS Code extensions."
}

$Extensions = @(
    $Extensions |
        Where-Object { -not [string]::IsNullOrWhiteSpace($_) } |
        Sort-Object -Unique
)

# Extract profile settings.
if (Test-Path $SettingsFile) {
    $Settings = Get-Content $SettingsFile -Raw

    # Validate that the settings file contains valid JSON/JSONC-compatible
    # content. VS Code settings may contain comments, so preserve the raw file.
    Write-Host "Found profile settings: $SettingsFile"
}
else {
    Write-Warning "No settings.json exists for this profile."
    $Settings = "{}"
}

# Create .vscode directory.
if (-not (Test-Path $VSCodeDirectory)) {
    New-Item -ItemType Directory -Path $VSCodeDirectory | Out-Null
}

# Files to generate.
$ExtensionConfig = @{
    recommendations = $Extensions
} | ConvertTo-Json -Depth 10

$Files = @{
    "extensions.json" = $ExtensionConfig
    "settings.json"   = $Settings
}

foreach ($FileName in $Files.Keys) {
    $FilePath = Join-Path $VSCodeDirectory $FileName

    if ((Test-Path $FilePath) -and -not $Force) {
        Write-Host "Skipped existing file: $FileName" -ForegroundColor Yellow
        continue
    }

    Set-Content -Path $FilePath -Value $Files[$FileName] -Encoding UTF8

    Write-Host "Created: $FileName" -ForegroundColor Green
}

Write-Host ""
Write-Host "VS Code workspace extraction completed." -ForegroundColor Cyan
Write-Host "Profile: $ProfileName"
Write-Host "Extensions extracted: $($Extensions.Count)"
Write-Host "Output: $VSCodeDirectory"