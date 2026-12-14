<p align="center">
  <img src="branding/rustfox.svg" width="96" alt="RustFox">
</p>

<h1 align="center">RustFox</h1>

<p align="center">Браузер на базе Firefox с визуальным стилем RustFox</p>

<p align="center">
  <a href="https://github.com/Justhateme0/RustFox/releases"><img src="https://img.shields.io/github/v/release/Justhateme0/RustFox?include_prereleases&label=релиз" alt="релиз"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MPL--2.0-blue" alt="MPL-2.0"></a>
</p>

RustFox — самостоятельная сборка Firefox с новой айдентикой, тёмной и светлой темами и установщиком для Windows x64. Проект выпускается под авторством **#liquidated**.

## Предрелиз v0.1.0-alpha.1

- Windows x64, установщик с русским мастером установки
- интерфейс браузера остаётся на языке официальной сборки Firefox
- отдельная папка программы и профиль RustFox
- ярлыки в меню «Пуск» и на рабочем столе
- Material-палитра RustFox для светлой и тёмной темы
- приватное окно с отдельным исполняемым файлом
- обновление вручную через страницу релизов GitHub

[Скачать установщик](https://github.com/Justhateme0/RustFox/releases/download/v0.1.0-alpha.1/RustFox-0.1.0-alpha.1-win64-setup.exe) · [SHA256SUMS.txt](https://github.com/Justhateme0/RustFox/releases/download/v0.1.0-alpha.1/SHA256SUMS.txt) · [все релизы](https://github.com/Justhateme0/RustFox/releases)

![Светлая тема](assets/light.png)
![Тёмная тема](assets/dark.png)

## Установка

Скачайте RustFox-0.1.0-alpha.1-win64-setup.exe со страницы релиза и запустите его. Установщик не требует прав администратора и ставит программу в %LOCALAPPDATA%\Programs\RustFox.

Удаление доступно через «Параметры Windows» или файл Uninstall.exe в папке программы. Профиль %APPDATA%\RustFox\Profile сохраняется при удалении.

Сборка пока не подписана цифровым сертификатом. Windows SmartScreen может показать предупреждение. Проверяйте контрольную сумму по SHA256SUMS.txt.

## Сборка из исходников

Для сборки нужен Windows x64, MozillaBuild, Visual Studio Build Tools и Node.js. Сначала подготовьте чистую копию Firefox нужной ревизии из UPSTREAM.

~~~powershell
git clone https://github.com/mozilla-firefox/firefox.git C:\src\firefox
Set-Location C:\src\firefox
git fetch --depth 1 origin (Get-Content D:\rustfox-release\UPSTREAM)
git checkout --detach FETCH_HEAD
Copy-Item D:\rustfox-release\overlay\* . -Recurse -Force
Copy-Item D:\rustfox-release\mozconfig .mozconfig -Force
~~~

После установки зависимостей MozillaBuild выполните mach configure и mach build. Для упаковки используйте:

~~~powershell
Set-Location D:\rustfox-release
.\scripts\Package.ps1 -Firefox C:\src\firefox -MozState D:\mozbuild-state
~~~

Скрипт проверяет ревизию, собирает пакет, добавляет лицензии и Microsoft Visual C++ runtime, создаёт NSIS-установщик и файл SHA256SUMS.txt. Утилиты обновления Firefox отключены для этой независимой сборки. Обновление выполняется скачиванием нового установщика с GitHub.

## Лицензия

Изменения RustFox распространяются по MPL 2.0. Firefox и его компоненты сохраняют лицензии Mozilla и сторонних авторов. Полный текст лицензии находится в [LICENSE](LICENSE), сведения об исходниках — в [SOURCE.txt](SOURCE.txt).

[Список изменений](RELEASE.md) · [Инструкция для сопровождающего](BUILD.md)

