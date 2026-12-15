#Requires -Version 7.0
[CmdletBinding()]
param(
    [ValidatePattern('^\d+\.\d+\.\d+(-[a-zA-Z0-9.]+)?$')]
    [string] $Version = '0.2.1',
    [switch] $PreRelease,
    [switch] $VerifyOnly
)

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$root = Split-Path -Parent $PSScriptRoot
$repo = 'Justhateme0/RustFox'
$tag = "v$Version"
$installer = Get-Item -LiteralPath "$root/dist/RustFox-$Version-win64-setup.exe"
$sums = Get-Item -LiteralPath "$root/dist/SHA256SUMS.txt"
$video = Get-Item -LiteralPath "$root/dist/RustFox-$Version-tour.mp4"
$artifacts = @($installer, $video, $sums)
if ($Version.Contains('-') -and !$PreRelease) { throw 'Use -PreRelease for a version with a suffix' }

function Invoke-ReleaseCommand {
    param([string] $Program, [string[]] $Arguments)
    $result = & $Program @Arguments
    if ($LASTEXITCODE -ne 0) { throw "$Program $($Arguments[0]) failed ($LASTEXITCODE)" }
    $result
}

function Get-ReleaseRecord {
    $id = Invoke-ReleaseCommand gh @(
        'api', "repos/$repo/releases?per_page=100", '--paginate',
        '--jq', ".[] | select(.tag_name == `"$tag`") | .id"
    )
    if ($id) {
        if (@($id).Count -ne 1) { throw "Ambiguous releases for $tag" }
        Invoke-ReleaseCommand gh @('api', "repos/$repo/releases/$id") | ConvertFrom-Json
    }
}

function Wait-ReleaseRecord {
    param([bool] $Draft, [int] $MinimumAssets = 0)
    foreach ($delay in 0, 1, 2, 4, 8) {
        if ($delay) { Start-Sleep -Seconds $delay }
        $record = Get-ReleaseRecord
        if ($record -and $record.draft -eq $Draft -and $record.assets.Count -ge $MinimumAssets) {
            return $record
        }
    }
    throw "GitHub has not returned the expected state for $tag. Retry Publish.ps1."
}

function Assert-ReleaseAsset($Asset, $File) {
    $digest = 'sha256:' + (Get-FileHash -LiteralPath $File.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
    if (!$Asset -or $Asset.state -ne 'uploaded' -or $Asset.size -ne $File.Length -or $Asset.digest -ne $digest) {
        throw "Asset mismatch for $($File.Name). Inspect the release before retrying."
    }
}

function Test-ReleaseFiles($Record) {
    if (!$Record -or $Record.prerelease -ne $PreRelease.IsPresent -or $Record.tag_name -ne $tag -or $Record.assets.Count -ne $artifacts.Count) {
        throw "Unexpected release type, tag or asset count for $tag"
    }
    foreach ($file in $artifacts) {
        $asset = $Record.assets | Where-Object name -eq $file.Name
        Assert-ReleaseAsset $asset $file
    }
}

$expected = foreach ($file in $installer, $video) {
    $hash = (Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
    "$hash  $($file.Name)"
}
if (((Get-Content $sums.FullName) -join "`n") -cne ($expected -join "`n")) {
    throw 'Release files and SHA256SUMS.txt differ'
}
if ((Invoke-ReleaseCommand gh @('api', 'user', '--jq', '.login')) -ne 'Justhateme0') {
    throw 'Switch gh to Justhateme0 first'
}

$release = Get-ReleaseRecord
if ($VerifyOnly -or ($release -and !$release.draft)) {
    if (!$release -or $release.draft) { throw "No published release for $tag" }
    Test-ReleaseFiles $release
    Write-Output "Verified $tag (draft=$($release.draft)) $($release.html_url)"
    return
}

Push-Location $root
try {
    if ((Invoke-ReleaseCommand git @('branch', '--show-current')) -ne 'main' -or
        (Invoke-ReleaseCommand git @('status', '--porcelain')) -or
        (Invoke-ReleaseCommand git @('remote', 'get-url', 'origin')) -notin @(
            "https://github.com/$repo.git", "git@github.com:$repo.git"
        )) {
        throw 'Expected a clean main branch on the RustFox repository'
    }
    $commit = Invoke-ReleaseCommand git @('rev-parse', 'HEAD')
    $remoteCommit = Invoke-ReleaseCommand gh @('api', "repos/$repo/commits/main", '--jq', '.sha')
    if ($commit -ne $remoteCommit) { throw 'Push main before publishing' }
    if (!(Invoke-ReleaseCommand git @('tag', '--list', $tag))) {
        Invoke-ReleaseCommand git @('tag', '-a', $tag, '-m', "RustFox $tag", $commit)
    }
    if ((Invoke-ReleaseCommand git @('rev-list', '-n', '1', $tag)) -ne $commit) {
        throw "$tag belongs to a different commit"
    }
    Invoke-ReleaseCommand git @('push', 'origin', "refs/tags/$tag")
    if (!$release) {
        Invoke-ReleaseCommand gh @(
            'release', 'create', $tag, '--repo', $repo, '--verify-tag',
            '--target', $commit, '--title', "RustFox $tag", '--notes-file', "$root/RELEASE.md",
            '--draft', "--prerelease=$($PreRelease.IsPresent.ToString().ToLowerInvariant())"
        )
        $release = Wait-ReleaseRecord -Draft $true
    }
    if (!$release -or !$release.draft -or $release.prerelease -ne $PreRelease.IsPresent) { throw 'Unexpected draft type' }
    foreach ($file in $artifacts) {
        $asset = $release.assets | Where-Object name -eq $file.Name
        if ($asset) {
            Assert-ReleaseAsset $asset $file
        } else {
            Invoke-ReleaseCommand gh @('release', 'upload', $tag, $file.FullName, '--repo', $repo)
        }
    }
    $draft = Wait-ReleaseRecord -Draft $true -MinimumAssets $artifacts.Count
    Test-ReleaseFiles $draft
    if (!$draft.draft -or $draft.id -ne $release.id) { throw 'Draft changed during upload' }
    Invoke-ReleaseCommand gh @(
        'api', '--method', 'PATCH', "repos/$repo/releases/$($draft.id)",
        '-F', 'draft=false', '-F', "prerelease=$($PreRelease.IsPresent.ToString().ToLowerInvariant())",
        '-f', "make_latest=$((!$PreRelease).ToString().ToLowerInvariant())", '--silent'
    )
    $published = Wait-ReleaseRecord -Draft $false -MinimumAssets $artifacts.Count
    Test-ReleaseFiles $published
    if ($published.draft) { throw 'Release is still a draft' }
    Write-Output $published.html_url
} finally {
    Pop-Location
}
