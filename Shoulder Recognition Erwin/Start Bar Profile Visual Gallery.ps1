param(
    [ValidateSet('Desktop','Laptop')][string]$PC = 'Desktop',
    [ValidateRange(1024,65535)][int]$Port = 8899,
    [switch]$NoBrowser,
    [string]$Workbook
)

$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
if ($PC -eq 'Desktop') {
    $research = 'D:\Dropbox\Public Documents\UCLAN\MSc Research'
} else {
    $research = Join-Path $env:USERPROFILE 'Dropbox\Public Documents\UCLAN\MSc Research'
}
$isophotes = Join-Path $research 'Erwin\isophote_output\individual'
if (-not $Workbook) {
    $Workbook = Join-Path $research 'Shoulder_Recognition_Erwin\PE_VPD_galaxy_classifications_with_definitions.xlsx'
}
$Workbook = (Resolve-Path -LiteralPath $Workbook).Path
if (-not (Test-Path -LiteralPath $isophotes -PathType Container)) {
    throw "Bar-profile PDFs folder is unavailable: $isophotes"
}
$url = "http://127.0.0.1:$Port/"

function Get-GalleryHealth {
    try { Invoke-RestMethod -Uri ($url + 'api/health') -TimeoutSec 1 }
    catch { $null }
}

function Show-Gallery {
    if (-not $NoBrowser) { Start-Process $url }
    Write-Output "Bar profile gallery ready: $url"
}

$health = Get-GalleryHealth
if ($health -and $health.app -eq 'erwin_bar_profile_gallery' -and
    $health.workbook -eq $Workbook -and $health.picker -eq 'visual-profile-types-v2') {
    Show-Gallery
    exit 0
}
if (Get-NetTCPConnection -State Listen -LocalPort $Port -ErrorAction SilentlyContinue) {
    throw "Port $Port already has a server. Close the earlier gallery or choose another port with -Port."
}

# Reuse known environments as in the Q1 reviewer.
$candidates = @(
    (Join-Path $root '.venv\Scripts\python.exe'),
    (Join-Path $env:USERPROFILE '.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe')
)
$python = $null
foreach ($candidate in $candidates) {
    if (Test-Path -LiteralPath $candidate -PathType Leaf) {
        try {
            & $candidate -c 'import openpyxl' 2>&1 | Out-Null
            if ($LASTEXITCODE -eq 0) {
                $python = $candidate
                break
            }
        } catch { }
    }
}
if (-not $python) {
    throw 'No configured Python environment can load openpyxl. Check the repository .venv or the bundled Codex Python environment.'
}

$logDir = Join-Path $env:TEMP ('erwin-profile-gallery-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $logDir | Out-Null
$stdout = Join-Path $logDir 'server.log'
$stderr = Join-Path $logDir 'server-error.log'
$script = Join-Path $PSScriptRoot 'Build Bar Profile Visual Gallery.py'
$arguments = @(
    '-u', ('"{0}"' -f $script), '--pc', $PC, '--serve', '--port', "$Port",
    '--workbook', ('"{0}"' -f $Workbook), '--isophote-dir', ('"{0}"' -f $isophotes)
)
$serverOptions = @{
    FilePath = $python
    ArgumentList = $arguments
    WindowStyle = 'Hidden'
    PassThru = $true
    RedirectStandardOutput = $stdout
    RedirectStandardError = $stderr
}
$process = Start-Process @serverOptions
for ($attempt = 0; $attempt -lt 20; $attempt++) {
    if ($process.HasExited) {
        throw ('Gallery server could not start. ' + (Get-Content -LiteralPath $stderr -Raw))
    }
    $health = Get-GalleryHealth
    if ($health -and $health.app -eq 'erwin_bar_profile_gallery' -and
        $health.workbook -eq $Workbook -and $health.picker -eq 'visual-profile-types-v2') {
        Show-Gallery
        exit 0
    }
    Start-Sleep -Milliseconds 250
}
throw "The gallery server did not become ready at $url. Check $stderr"
