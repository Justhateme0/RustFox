<p align="center">
  <img src="branding/rustfox.svg" width="112" alt="RustFox">
</p>

<h1 align="center">RustFox</h1>

<p align="center">Firefox с новой айдентикой, Material-палитрой и самостоятельным установщиком для Windows</p>

<p align="center">
  <a href="https://github.com/Justhateme0/RustFox/releases"><img src="https://img.shields.io/github/v/release/Justhateme0/RustFox?include_prereleases&label=релиз" alt="релиз"></a>
  <a href="https://github.com/Justhateme0/RustFox/releases"><img src="https://img.shields.io/github/downloads/Justhateme0/RustFox/total?label=загрузки" alt="загрузки"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MPL--2.0-blue" alt="MPL-2.0"></a>
</p>

<p align="center"><b>Автор и визуальное направление — #liquidated</b></p>

![RustFox tour](assets/rustfox-tour.gif)

## Русский

RustFox — независимая сборка Firefox для Windows x64. В проекте переосмыслены логотип, стартовая страница, цвета интерфейса, окна приватного просмотра и мастер установки. Основа браузера и сторонние компоненты сохраняют свои исходные лицензии.

### Предрелиз v0.1.0-alpha.1

- Material-палитра RustFox для светлой и тёмной темы
- новый логотип и набор иконок
- отдельная страница новой вкладки
- русский установщик без прав администратора
- отдельная папка программы и профиль RustFox
- ярлыки в меню «Пуск» и на рабочем столе
- отдельное приватное окно

[Скачать установщик](https://github.com/Justhateme0/RustFox/releases/download/v0.1.0-alpha.1/RustFox-0.1.0-alpha.1-win64-setup.exe) · [SHA256SUMS.txt](https://github.com/Justhateme0/RustFox/releases/download/v0.1.0-alpha.1/SHA256SUMS.txt) · [все релизы](https://github.com/Justhateme0/RustFox/releases)

### Установка

Скачайте установщик со страницы релиза и запустите его. RustFox ставится в %LOCALAPPDATA%\Programs\RustFox, не требует прав администратора и создаёт отдельный профиль в %APPDATA%\RustFox\Profile.

Удаление доступно через «Параметры Windows» или файл Uninstall.exe. Профиль сохраняется при удалении. Сборка пока не подписана цифровым сертификатом, поэтому SmartScreen может показать предупреждение. Сверяйте SHA-256 с SHA256SUMS.txt.

### Обновления

Автоматическое обновление отключено для этой независимой сборки. Для обновления скачайте новый установщик со страницы GitHub и установите его после удаления предыдущей версии через стандартный деинсталлятор.

## English

RustFox is an independent Firefox build for Windows x64. It gives the browser a new visual identity, start page, light and dark Material-inspired color systems, private browsing artwork, and a dedicated installer. Firefox and third-party components keep their original licenses.

### Pre-release v0.1.0-alpha.1

- RustFox light and dark color systems
- new logo and icon family
- custom new-tab page
- Russian installer with per-user installation
- separate RustFox application folder and profile
- Start menu and desktop shortcuts
- separate private browsing executable

[Download the installer](https://github.com/Justhateme0/RustFox/releases/download/v0.1.0-alpha.1/RustFox-0.1.0-alpha.1-win64-setup.exe) · [SHA256SUMS.txt](https://github.com/Justhateme0/RustFox/releases/download/v0.1.0-alpha.1/SHA256SUMS.txt) · [all releases](https://github.com/Justhateme0/RustFox/releases)

### Installation

Download the installer from the release page and run it. RustFox installs per user under %LOCALAPPDATA%\Programs\RustFox and stores its profile under %APPDATA%\RustFox\Profile.

Use Windows Settings or Uninstall.exe to remove it. The profile is kept during uninstall. The build is currently unsigned, so Windows SmartScreen may show a warning. Verify the SHA-256 value in SHA256SUMS.txt.

### Updates

Automatic updates are disabled for this independent build. Download a newer installer from GitHub and use the existing uninstaller before installing it.

## Build from source

The repository contains the exact branding overlay, build configuration, installer definition, and packaging scripts. You need Windows x64, MozillaBuild, Visual Studio Build Tools with the C++ workload, Windows SDK, and Node.js.

~~~powershell
git clone https://github.com/mozilla-firefox/firefox.git C:\src\firefox
Set-Location C:\src\firefox
git fetch --depth 1 origin (Get-Content D:\rustfox-release\UPSTREAM)
git checkout --detach FETCH_HEAD
Copy-Item D:\rustfox-release\overlay\* . -Recurse -Force
Copy-Item D:\rustfox-release\mozconfig .mozconfig -Force
python3 mach configure
python3 mach build
Set-Location D:\rustfox-release
.\scripts\Package.ps1 -Firefox C:\src\firefox -MozState D:\mozbuild-state
~~~

Package.ps1 validates the pinned revision, stages the browser, adds license files and the Microsoft Visual C++ runtime, creates the NSIS installer, and writes SHA256SUMS.txt. See BUILD.md for the maintainer flow and RELEASE.md for this prerelease.

## License

RustFox changes are distributed under MPL 2.0. Firefox and third-party components retain their own licenses. See LICENSE and SOURCE.txt.

