<p align="center">
  <img src="branding/rustfox.svg" width="108" alt="RustFox">
</p>

<h1 align="center">RustFox</h1>
<p align="center"><b>Windows x64 · 0.2.1 · #liquidated</b></p>
<p align="center">
  <a href="https://github.com/Justhateme0/RustFox/releases/download/v0.2.1/RustFox-0.2.1-win64-setup.exe"><b>Скачать / Download</b></a> ·
  <a href="https://github.com/Justhateme0/RustFox/releases/download/v0.2.1/SHA256SUMS.txt">SHA-256</a> ·
  <a href="https://github.com/Justhateme0/RustFox/releases/download/v0.2.1/RustFox-0.2.1-tour.mp4"><b>Видео / Video · 40 s</b></a> ·
  <a href="#english">English</a> ·
  <a href="MEMORY.md">Тесты / Benchmarks</a>
</p>

[![RustFox 0.2.1 · интерфейс и экономия памяти / User interface and Memory saver](assets/rustfox-tour.gif)](https://github.com/Justhateme0/RustFox/releases/download/v0.2.1/RustFox-0.2.1-tour.mp4)

## Русский

RustFox — независимая сборка Firefox с темами в стиле Material, собственными страницами новой вкладки и приватного просмотра. За выбор фоновых страниц для выгрузки отвечает [модуль на Rust](overlay/browser/components/tabbrowser/rustfox_memory/src/lib.rs). Движок Gecko, JavaScript и расширения Firefox остаются на месте.

На пяти публичных сайтах RustFox 0.2.1 занял **490 МиБ** против 547 МиБ в 0.2.0. В этом тесте все пять страниц оставались загруженными. Замеры сделаны в чистом профиле без видимого окна. [Результаты и ограничения](MEMORY.md) · [Как сделан ролик](video/README.md)

### Как настроить память

Откройте `about:preferences#tabsBrowsing` и найдите **Performance → Memory saver**.

| Режим | Когда вкладка может выгрузиться |
| --- | --- |
| **Balanced** · по умолчанию | Через 8 минут в фоне при 832 МиБ выделенной частной памяти. От 1 280 МиБ достаточно 5 минут. |
| **Eco** | Через 3 минуты при 576 МиБ или через 2 минуты от 1 280 МиБ. Предзагрузка новой вкладки отключена. |
| **Performance** | Остаётся штатная реакция Firefox на нехватку памяти. |

Для почты или редактора выберите **Always keep this tab active** в меню вкладки. RustFox также проверяет ввод, воспроизведение медиа, активные звонки и другие признаки работы страницы. При возврате на выгруженную вкладку сайт загружается заново. Для важных несохранённых данных используйте ручное исключение.

Откройте **Settings → Tabs and browsing → Performance → View memory usage and unloaded tabs** или введите `about:unloads`. На панели можно переключить режим, посмотреть расход по вкладкам и вручную выгрузить следующую по приоритету страницу. Показатель *Private committed memory* отличается от физической RAM в диспетчере задач.

![Панель памяти RustFox](assets/memory.png)

### Установка и обновление

1. Скачайте [установщик для Windows x64](https://github.com/Justhateme0/RustFox/releases/download/v0.2.1/RustFox-0.2.1-win64-setup.exe) и сверьте хеш с [SHA256SUMS.txt](https://github.com/Justhateme0/RustFox/releases/download/v0.2.1/SHA256SUMS.txt). Браузер и установщик пока без цифровой подписи. SmartScreen может показать предупреждение.
2. Если уже установили RustFox, закройте его и удалите предыдущую сборку через параметры Windows. Профиль сохранится.
3. Запустите мастер и открывайте RustFox через созданный ярлык. Интерфейс браузера на английском, установщик на русском. Права администратора не нужны.

В **Settings → About** можно проверить релизы GitHub и включить проверку при запуске. По умолчанию она выключена. Обновления устанавливаются вручную.

## English

RustFox is an independent Firefox build for Windows with Material-inspired light and dark themes, a custom new tab page and private browsing artwork. A [Rust module](overlay/browser/components/tabbrowser/rustfox_memory/src/lib.rs) ranks idle tabs. Firefox still provides Gecko, JavaScript and extension support.

With five public sites open, RustFox 0.2.1 used **490 MiB**, down from 547 MiB in 0.2.0. All five pages stayed loaded during this clean-profile headless test. [Results and limitations](MEMORY.md) · [Video source](video/)

### Memory saver

Open `about:preferences#tabsBrowsing` and choose **Performance → Memory saver**.

| Mode | When a background tab becomes eligible |
| --- | --- |
| **Balanced** · default | After 8 minutes at 832 MiB of private committed memory or 5 minutes at 1,280 MiB. |
| **Eco** | After 3 minutes at 576 MiB or 2 minutes at 1,280 MiB. Skips new tab preloading. |
| **Performance** | Leaves low-memory handling to Firefox. |

Right-click a tab and choose **Always keep this tab active** for mail, editors and important drafts. RustFox checks for edits, playback and active calls. Unloaded pages reload when selected. Keep important unsaved work on a protected tab.

Open **Settings → Tabs and browsing → Performance → View memory usage and unloaded tabs** or visit `about:unloads` to switch modes, see tab estimates or unload the next eligible page. The [benchmark notes](MEMORY.md) distinguish this counter from physical RAM.

### Install and update

Download the [Windows installer](https://github.com/Justhateme0/RustFox/releases/download/v0.2.1/RustFox-0.2.1-win64-setup.exe) and compare its hash with [SHA256SUMS.txt](https://github.com/Justhateme0/RustFox/releases/download/v0.2.1/SHA256SUMS.txt). The browser and installer are unsigned. Windows SmartScreen may show a warning.

Close and uninstall a previous RustFox build from Windows Settings first. The uninstaller keeps your profile. Run the Russian-language setup wizard and launch the English-language browser from its shortcut. No administrator access is required.

**Settings → About** can check GitHub for updates. Startup checks are optional and off by default. Install each update manually.

| Windows | Path |
| --- | --- |
| Application | `%LOCALAPPDATA%\Programs\RustFox` |
| Profile used by shortcuts | `%APPDATA%\RustFox\Profile` |

### Source and license

[Build instructions](BUILD.md) · [Release notes](RELEASE.md) · [Firefox revision](UPSTREAM) · [Source notices](SOURCE.txt) · [MPL 2.0](LICENSE)

Apply `overlay/` to the pinned Firefox source tree. Mozilla and third-party components retain their original licenses. Mozilla does not publish RustFox.
