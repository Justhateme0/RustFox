#Requires -Version 7.0
param(
    [Parameter(Mandatory)][string]$Firefox,
    [Parameter(Mandatory)][string]$MozState
)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
$stage = Join-Path $Firefox 'obj-firefox/dist/rustfox-021'
$work = Join-Path $root 'work/021'
$payload = Join-Path $work 'payload'
$dist = Join-Path $root 'dist'
$tag = 'RustFox-0.2.1-win64'
$exe = Join-Path $dist "$tag-setup.exe"
$plugins = Join-Path (Resolve-Path $Firefox) 'other-licenses/nsis/Plugins'
$nsis = Join-Path $MozState 'nsis/makensis.exe'
if ((git -C $Firefox rev-parse HEAD) -ne (Get-Content "$root/UPSTREAM" -Raw).Trim()) { throw 'Unexpected Firefox revision' }
if (Test-Path $payload) { throw 'Move the previous work/021/payload directory before rebuilding.' }
if (Test-Path $exe) { throw 'Archive the previous installer before rebuilding.' }
foreach ($name in 'firefox.exe','xul.dll','omni.ja','browser/omni.ja','application.ini','platform.ini') {
    if (!(Test-Path "$stage/$name" -PathType Leaf)) { throw "Missing $name in staged build" }
}
$meta = (Get-Item "$stage/firefox.exe").VersionInfo
if ($meta.ProductName -ne 'RustFox' -or $meta.CompanyName -ne '#liquidated') { throw 'Unbranded application' }
if (!(Select-String -Quiet -Path "$stage/application.ini" -Pattern '^CodeName=RustFox$')) { throw 'Unexpected package' }
foreach ($file in Get-ChildItem "$root/overlay" -Recurse -File) {
    $relative = [IO.Path]::GetRelativePath("$root/overlay", $file.FullName)
    if ((Get-FileHash $file.FullName).Hash -ne (Get-FileHash -LiteralPath (Join-Path $Firefox $relative)).Hash) {
        throw "Source mismatch: $relative"
    }
}
New-Item $dist, $work -ItemType Directory -Force | Out-Null
Copy-Item -LiteralPath $stage -Destination $payload -Recurse
Copy-Item "$root/LICENSE","$root/SOURCE.txt" -Destination $payload
$crt = Get-ChildItem "$MozState/vs/VC/Redist/MSVC/*/x64/*CRT/vcruntime140.dll" | Sort-Object FullName -Descending | Select-Object -First 1
if (!$crt) { throw 'Missing x64 Visual C++ redistributable' }
foreach ($dll in 'vcruntime140.dll','vcruntime140_1.dll','msvcp140.dll','msvcp140_1.dll','msvcp140_atomic_wait.dll') {
    Copy-Item (Join-Path $crt.DirectoryName $dll) $payload
}
$files = Get-ChildItem -LiteralPath $payload -Recurse -File -Force
$remove = foreach ($file in $files) {
    $relative = [IO.Path]::GetRelativePath($payload, $file.FullName)
    if ($relative -notmatch '^[a-zA-Z0-9._\\ -]+$' -or $relative -match '\.(sqlite|pdb|log|key|pem)$|^(profiles?|user\.js|prefs\.js)') { throw "Unexpected file $relative" }
    if ($relative -ne 'firefox.exe') { 'Delete "$INSTDIR\' + $relative + '"' }
}
$remove += 'IfErrors locked'
$remove += Get-ChildItem -LiteralPath $payload -Recurse -Directory | Sort-Object { $_.FullName.Length } -Descending | ForEach-Object {
    'RMDir "$INSTDIR\' + [IO.Path]::GetRelativePath($payload,$_.FullName) + '"'
}
$remove | Set-Content "$work/remove-files.nsh" -Encoding utf8NoBOM
& $nsis /V3 /INPUTCHARSET UTF8 "/DPLUGIN_DIR=$plugins" "$root/installer/RustFox.nsi"
if ($LASTEXITCODE -ne 0 -or !(Test-Path $exe)) { throw 'NSIS failed' }
$hash = (Get-FileHash $exe -Algorithm SHA256).Hash.ToLowerInvariant()
"$hash  $tag-setup.exe" | Set-Content "$dist/SHA256SUMS.txt" -Encoding ascii
Write-Output $exe
Write-Output $hash
