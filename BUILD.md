# Сборка и публикация

## Подготовка

1. Установите MozillaBuild, Visual Studio Build Tools с workload Desktop development with C++, Windows SDK и Node.js.
2. Создайте чистую копию Firefox на ревизии из UPSTREAM.
3. Скопируйте содержимое overlay поверх исходников и положите mozconfig как .mozconfig.
4. Задайте одинаковый путь MOZBUILD_STATE_PATH для всех запусков MozillaBuild.

Не собирайте поверх рабочей копии с незакоммиченными изменениями. Нативная сборка использует много места и времени.

## Сборка

В окне MozillaBuild:

~~~bash
export MOZBUILD_STATE_PATH=/d/mozbuild-state
cd /d/mozilla-source/firefox
python3 mach configure
python3 mach build
cd obj-firefox
"$MOZBUILD_STATE_PATH/mozmake/mozmake.exe" -s -C browser/installer stage-package MOZ_PKG_DIR=rustfox-release MOZ_PKG_FATAL_WARNINGS=1
~~~

Затем в PowerShell:

~~~powershell
Set-Location D:\rustfox-release
.\scripts\Package.ps1 -Firefox D:\mozilla-source\firefox -MozState D:\mozbuild-state
~~~

Готовые файлы появятся в dist. Скрипт не перезаписывает существующую папку work\payload или установщик, чтобы случайная повторная упаковка не скрыла результат. Перед новым запуском перенесите старый dist и work\payload в архивную папку.

## Публикация

Проверьте git diff --cached, git diff --cached --check, имя автора и контрольную сумму. Коммит должен содержать только изменения RustFox и автора Justhateme0.

~~~powershell
git add .
git diff --cached --check
git commit -m "Release RustFox v0.1.0-alpha.1"
git push -u origin main
.\scripts\Publish.ps1
~~~

Publish.ps1 создаёт тег и GitHub prerelease, загружает установщик и контрольную сумму, сверяет SHA-256 через GitHub API и публикует релиз. Для работы нужен gh auth login в аккаунте Justhateme0.

