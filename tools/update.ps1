# Updates the Prism instance and/or the local test server from this pack.
#
#   tools\update.cmd                                  Prism instance, from the files in this folder
#   tools\update.cmd -Ref prototype/shared-ages       Prism instance, from a git branch or commit
#   tools\update.cmd -Target both -Ref main           instance and test server
#
# Only files that belong to the pack change. Worlds, options and mods you added yourself stay.
# Pack files you edited inside the instance are overwritten when the pack's version changes.
param(
    [ValidateSet('client', 'server', 'both')] [string]$Target = 'client',
    [string]$Ref,
    [string]$Instance = 'E:\Programms\Portable\Prism\instances\Create_Server_26-0.1.0',
    [string]$Packwiz = 'E:\Programms\Portable\packwiz\packwiz.exe',
    [string]$Java = 'E:\Programms\Portable\Prism\java\java-runtime-delta\bin\java.exe'
)
$ErrorActionPreference = 'Stop'

$repo = Split-Path $PSScriptRoot -Parent
$build = Join-Path $repo 'build'
$server = Join-Path $build 'test-server'
$installer = Join-Path $build 'tools\packwiz-installer-bootstrap.jar'
$installerMain = Join-Path $build 'tools\packwiz-installer.jar'
$installerUrl = 'https://github.com/packwiz/packwiz-installer-bootstrap/releases/download/v0.0.3/packwiz-installer-bootstrap.jar'

if (-not (Test-Path $installer)) {
    New-Item -ItemType Directory -Force (Split-Path $installer) | Out-Null
    Invoke-WebRequest $installerUrl -OutFile $installer -UseBasicParsing
}

# Jars are locked while the game or server runs, which would leave a half-finished update.
function Assert-NotRunning([string]$Folder) {
    $forms = @($Folder, $Folder.Replace('\', '/'))
    $running = Get-CimInstance Win32_Process -Filter "Name='java.exe' OR Name='javaw.exe'" | Where-Object {
        $line = [string]$_.CommandLine
        $forms | Where-Object { $line.IndexOf($_, [StringComparison]::OrdinalIgnoreCase) -ge 0 }
    }
    if ($running) { throw "Close the game or server that uses $Folder first." }
}

function Install-Pack([string]$PackToml, [string]$Side, [string]$Folder, [string]$Parent) {
    if (-not (Test-Path $Folder)) { throw "Folder not found: $Folder" }
    Write-Host "== Updating $Side in $Folder"
    Push-Location $Folder
    try {
        & $Java -jar $installer --bootstrap-main-jar $installerMain --no-gui --side $Side --pack-folder $Folder --multimc-folder $Parent $PackToml
        if ($LASTEXITCODE -ne 0) { throw "packwiz-installer failed with exit code $LASTEXITCODE" }
    } finally { Pop-Location }
}

$client = Join-Path $Instance 'minecraft'
if ($Target -ne 'server') { Assert-NotRunning $Instance }
if ($Target -ne 'client') { Assert-NotRunning $server }

if ($Ref) {
    $source = Join-Path $build 'deploy'
    $zip = Join-Path $build 'deploy.zip'
    git -C $repo archive --format=zip -o $zip $Ref
    if ($LASTEXITCODE -ne 0) { throw "Unknown branch or commit: $Ref" }
    if (Test-Path $source) { Remove-Item -Recurse -Force $source }
    Expand-Archive $zip $source
    Remove-Item $zip
} else {
    $source = $repo
    Push-Location $repo
    try { & $Packwiz refresh; if ($LASTEXITCODE -ne 0) { throw 'packwiz refresh failed' } } finally { Pop-Location }
}
$packToml = Join-Path $source 'pack.toml'

if ($Target -ne 'server') { Install-Pack $packToml 'client' $client $Instance }
if ($Target -ne 'client') { Install-Pack $packToml 'server' $server $build }
Write-Host 'Done.'
