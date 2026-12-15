# Сборка RustFox 0.2.1 для Windows x64

Для сборки нужны PowerShell 7, MozillaBuild, Rust, инструменты C++ и Windows SDK. В примерах RustFox находится в `D:\rustfox-release`, а отдельная чистая копия Firefox — в `D:\mozilla-source\firefox`. Версию Firefox задаёт файл [UPSTREAM](UPSTREAM).

## Исходники

Выполните из корня RustFox в PowerShell. Укажите свободный путь для Firefox.

~~~powershell
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
$src = 'D:\mozilla-source\firefox'
if (Test-Path -LiteralPath $src) { throw "Choose a new directory" }
git init $src
git -C $src config core.autocrlf false
git -C $src fetch --depth 1 https://github.com/mozilla-firefox/firefox.git (Get-Content UPSTREAM)
git -C $src checkout --detach FETCH_HEAD
Copy-Item -Path .\overlay\* -Recurse -Destination $src -Force
Copy-Item -LiteralPath .\mozconfig -Destination "$src\mozconfig"
~~~

В MozillaBuild задайте один каталог инструментов для всех шагов. При первой сборке выполните `python3 mach bootstrap --application-choice browser` из каталога Firefox. Проверьте, что bootstrap сохранил параметры `mozconfig`.

~~~bash
export MOZBUILD_STATE_PATH=/d/mozbuild-state
cd /d/mozilla-source/firefox
python3 mach configure
python3 mach build
cd obj-firefox
"$MOZBUILD_STATE_PATH/mozmake/mozmake.exe" -s -C browser/installer stage-package MOZ_PKG_DIR=rustfox-021 MOZ_PKG_FATAL_WARNINGS=1
~~~

## Проверка и упаковка

Из Developer PowerShell для Visual Studio в корне RustFox можно запустить тесты алгоритма отдельно от браузера.

~~~powershell
New-Item work -ItemType Directory -Force | Out-Null
rustc --edition 2021 --test overlay/browser/components/tabbrowser/rustfox_memory/src/lib.rs -o work/memory-tests.exe
.\work\memory-tests.exe
.\scripts\Package.ps1 -Firefox D:\mozilla-source\firefox -MozState D:\mozbuild-state
Get-FileHash .\dist\RustFox-0.2.1-win64-setup.exe
~~~

Упаковка использует NSIS из `MOZBUILD_STATE_PATH`, x64 runtime из `vs\VC\Redist\MSVC` и плагины из исходников Firefox. Скрипт проверяет ревизию и содержимое overlay. Перед повторным запуском перенесите `dist` и `work\021\payload` в отдельный архив. Контрольная сумма относится к конкретному установщику.

В браузере проверьте три режима через `about:preferences#tabsBrowsing`, исключение из меню вкладки, возврат на выгруженную страницу и `about:unloads`. [Методика замера](MEMORY.md).

## Ролик и релиз

После упаковки соберите [видеопрезентацию](video/README.md). Для неё нужны Node.js, npm и FFmpeg с libx264. Запустите из корня репозитория в PowerShell 7.

~~~powershell
npm --prefix video ci --ignore-scripts
npm --prefix video run render
.\scripts\Checksums.ps1
~~~

Проверьте автора коммита, скриншоты, ролик, содержимое установщика и текст RELEASE.md. Для публикации из чистой ветки `main`, которая уже отправлена в Justhateme0/RustFox, владелец репозитория использует GitHub CLI.

~~~powershell
.\scripts\Publish.ps1
.\scripts\Publish.ps1 -VerifyOnly
~~~

Скрипт загружает установщик, MP4 и SHA256SUMS.txt в черновик. После сверки размеров и SHA-256 обычный релиз получает отметку Latest. Для тестовой версии укажите `-PreRelease` и её номер во всех шагах сборки. Скрипт не перезаписывает готовый релиз.
