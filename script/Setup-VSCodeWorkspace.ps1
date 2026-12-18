
param(
    [string]$RepositoryRoot = (Get-Location).Path,
    [string]$ProfileName,
    [switch]$Force
)

$ErrorActionPreference = "Stop"

# --------------------------------------------------
# 1. Resolve repository paths
# --------------------------------------------------

$RepositoryRoot = (Resolve-Path $RepositoryRoot).Path

$VSCodeDirectory = Join-Path $RepositoryRoot ".vscode"

$WorkspaceName = Split-Path $RepositoryRoot -Leaf
$WorkspaceFile = Join-Path $RepositoryRoot "$WorkspaceName.code-workspace"

$UserDirectory = Join-Path $env:APPDATA "Code\User"
$ProfilesDirectory = Join-Path $UserDirectory "profiles"
$StorageFile = Join-Path $UserDirectory "globalStorage\storage.json"

# --------------------------------------------------
# 2. Find VS Code CLI
# --------------------------------------------------

$CodeCommand = Get-Command code -ErrorAction SilentlyContinue

if (-not $CodeCommand) {
    throw "VS Code CLI 'code' was not found in PATH."
}

# --------------------------------------------------
# 3. Select the VS Code profile
# --------------------------------------------------

if ([string]::IsNullOrWhiteSpace($ProfileName)) {
    $ProfileName = Read-Host "Enter the VS Code profile name"
}

# --------------------------------------------------
# 4. Locate profile settings
# --------------------------------------------------

if ($ProfileName -eq "Default") {

    $SettingsFile = Join-Path $UserDirectory "settings.json"

}
else {

    if (-not (Test-Path $StorageFile)) {
        throw "Could not locate VS Code profile metadata."
    }

    $Storage = Get-Content $StorageFile -Raw | ConvertFrom-Json

    $Profile = $Storage.userDataProfiles |
        Where-Object { $_.name -eq $ProfileName } |
        Select-Object -First 1

    if (-not $Profile) {
        throw "Could not find profile '$ProfileName'."
    }

    $SettingsFile = Join-Path $ProfilesDirectory "$($Profile.location)\settings.json"
}

# --------------------------------------------------
# 5. Extract profile extensions
# --------------------------------------------------

Write-Host ""
Write-Host "Extracting extensions..." -ForegroundColor Cyan

$Extensions = @(
    & code --list-extensions --profile "$ProfileName"
)

if ($LASTEXITCODE -ne 0) {
    throw "Failed to retrieve profile extensions."
}

$Extensions = @(
    $Extensions |
        Where-Object { -not [string]::IsNullOrWhiteSpace($_) } |
        Sort-Object -Unique
)

# Create extension recommendations.
$ExtensionConfig = @{
    recommendations = $Extensions
} | ConvertTo-Json -Depth 10

# --------------------------------------------------
# 6. Extract profile settings
# --------------------------------------------------

Write-Host "Extracting settings..." -ForegroundColor Cyan

if (Test-Path $SettingsFile) {

    $SettingsContent = Get-Content $SettingsFile -Raw

    # Remove the outer JSON braces.
    # This preserves comments and other JSONC content.
    $SettingsContent = $SettingsContent.Trim()

    if ($SettingsContent -notmatch '^\{([\s\S]*)\}$') {
        throw "The profile settings file has an invalid structure."
    }

    $SettingsContent = $Matches[1]

}
else {

    Write-Warning "No profile settings file exists. Using empty settings."

    $SettingsContent = ""

}

# --------------------------------------------------
# 7. Generate workspace configuration
# --------------------------------------------------

$WorkspaceContent = @"
{
    "folders": [
        {
            "path": "."
        }
    ],

    "settings": {
$SettingsContent
    }
}
"@

# --------------------------------------------------
# 8. Create output directory
# --------------------------------------------------

if (-not (Test-Path $VSCodeDirectory)) {
    New-Item -ItemType Directory -Path $VSCodeDirectory | Out-Null
}

# --------------------------------------------------
# 9. Write generated files
# --------------------------------------------------

$Files = @{
    $WorkspaceFile = $WorkspaceContent
    (Join-Path $VSCodeDirectory "extensions.json") = $ExtensionConfig
}

foreach ($FilePath in $Files.Keys) {

    if ((Test-Path $FilePath) -and -not $Force) {

        Write-Host "Skipped existing file: $FilePath" -ForegroundColor Yellow
        continue

    }

    Set-Content -Path $FilePath -Value $Files[$FilePath] -Encoding UTF8

    Write-Host "Created: $FilePath" -ForegroundColor Green

}

# --------------------------------------------------
# 10. Summary
# --------------------------------------------------

Write-Host ""
Write-Host "VS Code workspace generated successfully!" -ForegroundColor Green

Write-Host "Profile: $ProfileName"
Write-Host "Extensions extracted: $($Extensions.Count)"
Write-Host "Workspace: $WorkspaceFile"

Write-Host ""
Write-Host "Open the workspace using:"
Write-Host "code `"$WorkspaceFile`"" -ForegroundColor Cyan
