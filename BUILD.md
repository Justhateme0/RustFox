# Сборка RustFox 0.2.0 для Windows x64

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
"$MOZBUILD_STATE_PATH/mozmake/mozmake.exe" -s -C browser/installer stage-package MOZ_PKG_DIR=rustfox-02-final MOZ_PKG_FATAL_WARNINGS=1
~~~

## Проверка и упаковка

Из Developer PowerShell для Visual Studio в корне RustFox можно запустить тесты алгоритма отдельно от браузера.

~~~powershell
New-Item work -ItemType Directory -Force | Out-Null
rustc --edition 2021 --test overlay/browser/components/tabbrowser/rustfox_memory/src/lib.rs -o work/memory-tests.exe
.\work\memory-tests.exe
.\scripts\Package.ps1 -Firefox D:\mozilla-source\firefox -MozState D:\mozbuild-state
Get-FileHash .\dist\RustFox-0.2.0-win64-setup.exe
~~~

Упаковка использует NSIS из `MOZBUILD_STATE_PATH`, x64 runtime из `vs\VC\Redist\MSVC` и плагины из исходников Firefox. Скрипт проверяет ревизию и содержимое overlay. Перед повторным запуском перенесите `dist` и `work\payload` в отдельный архив. Контрольная сумма относится к конкретному установщику.

В браузере проверьте три режима через `about:preferences#tabsBrowsing`, исключение из меню вкладки, возврат на выгруженную страницу и `about:unloads`. [Методика замера](MEMORY.md).

## Предрелиз

Проверьте список файлов и автора коммитов. Опубликуйте проверенный коммит в `main`. Для публикации нужны GitHub CLI и аккаунт владельца проекта.

~~~powershell
git status --short
git log -1 --format=fuller
.\scripts\Publish.ps1
.\scripts\Publish.ps1 -VerifyOnly
~~~

Скрипт находит черновик по тегу и ID, догружает недостающие файлы и сверяет оба SHA-256 перед публикацией. Повторный запуск для опубликованной версии только проверяет файлы. При расхождении сборок проверьте артефакты и выпустите новую версию с новым тегом.
