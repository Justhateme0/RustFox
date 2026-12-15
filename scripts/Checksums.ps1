#Requires -Version 7.0
param([ValidatePattern('^\d+\.\d+\.\d+(-[a-zA-Z0-9.]+)?$')][string] $Version = '0.2.1')
$ErrorActionPreference = 'Stop'
$dist = Join-Path (Split-Path -Parent $PSScriptRoot) 'dist'
$lines = foreach ($name in "RustFox-$Version-win64-setup.exe","RustFox-$Version-tour.mp4") {
    $file = Get-Item -LiteralPath (Join-Path $dist $name)
    if (!$file.Length) { throw "Empty file $name" }
    $hash = (Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
    "$hash  $name"
}
$lines | Set-Content -LiteralPath "$dist/SHA256SUMS.txt" -Encoding ascii
$lines
