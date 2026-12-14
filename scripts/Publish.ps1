[CmdletBinding()]
param(
    [string]$Version = '0.1.0-alpha.1',
    [string]$Repository = 'Justhateme0/RustFox'
)

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$tag = "v$Version"
$root = Split-Path -Parent $PSScriptRoot
$dist = Join-Path $root 'dist'
$installer = Join-Path $dist "RustFox-$Version-win64-setup.exe"
$sums = Join-Path $dist 'SHA256SUMS.txt'

if (-not (Test-Path -LiteralPath $installer)) { throw "Не найден установщик $installer" }
if (-not (Test-Path -LiteralPath $sums)) { throw "Не найден $sums" }

$expected = ((Get-Content -LiteralPath $sums -Raw) -split '\s+')[0].ToLowerInvariant()
$actual = (Get-FileHash -LiteralPath $installer -Algorithm SHA256).Hash.ToLowerInvariant()
if ($expected -ne $actual) { throw 'SHA256SUMS.txt не соответствует установщику' }

& gh auth status
if ($LASTEXITCODE -ne 0) { throw 'gh не авторизован' }

$branch = (& git branch --show-current).Trim()
if ($branch -ne 'main') { throw "Ожидалась ветка main, получена $branch" }
$status = (& git status --porcelain | Out-String).Trim()
if ($status) { throw 'Рабочее дерево должно быть чистым перед публикацией' }
$commit = (& git rev-parse HEAD).Trim()
$remote = (& git remote get-url origin).Trim()
if ($remote -notmatch 'Justhateme0/RustFox') { throw "Неожиданный origin $remote" }

$tagExists = & git tag --list $tag
if (-not $tagExists) {
    & git tag -a $tag -m "RustFox $tag"
    if ($LASTEXITCODE -ne 0) { throw 'Не удалось создать тег' }
    & git push origin $tag
    if ($LASTEXITCODE -ne 0) { throw 'Не удалось отправить тег' }
} else {
    $tagCommit = (& git rev-list -n 1 $tag).Trim()
    if ($tagCommit -ne $commit) { throw "Тег $tag указывает на другой коммит" }
}

$release = & gh release view $tag --repo $Repository --json isDraft,isPrerelease,url 2>$null
if ($LASTEXITCODE -ne 0) {
    & gh release create $tag --repo $Repository --target $commit --title "RustFox $tag" --notes-file (Join-Path $root 'RELEASE.md') --draft --prerelease --latest=false
    if ($LASTEXITCODE -ne 0) { throw 'Не удалось создать GitHub release' }
}

& gh release upload $tag $installer $sums --repo $Repository --clobber
if ($LASTEXITCODE -ne 0) { throw 'Не удалось загрузить файлы релиза' }

$api = & gh api "repos/$Repository/releases/tags/$tag"
$data = $api | ConvertFrom-Json
if (-not $data.is_draft -or -not $data.prerelease) { throw 'GitHub release имеет неправильный статус' }
$asset = $data.assets | Where-Object { $_.name -eq (Split-Path $installer -Leaf) }
if (-not $asset -or $asset.size -le 0) { throw 'Установщик не найден среди assets' }

& gh release edit $tag --repo $Repository --draft=false --prerelease=true --latest=false
if ($LASTEXITCODE -ne 0) { throw 'Не удалось опубликовать prerelease' }
Write-Output "Опубликован $tag в https://github.com/$Repository/releases/tag/$tag"

