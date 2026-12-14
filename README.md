<p align="center">
  <img src="branding/rustfox.svg" width="108" alt="RustFox">
</p>

<h1 align="center">RustFox</h1>
<p align="center"><b>Windows x64 · 0.2.0 Preview · #liquidated</b></p>
<p align="center">
  <a href="https://github.com/Justhateme0/RustFox/releases/download/v0.2.0/RustFox-0.2.0-win64-setup.exe"><b>Скачать / Download</b></a> ·
  <a href="https://github.com/Justhateme0/RustFox/releases/download/v0.2.0/SHA256SUMS.txt">SHA-256</a> ·
  <a href="#english">English</a> ·
  <a href="MEMORY.md">Тесты / Benchmarks</a>
</p>

![RustFox in light, dark and private browsing modes](assets/rustfox-tour.gif)

## Русский

RustFox — независимая сборка Firefox с темами в стиле Material, собственными страницами новой вкладки и приватного просмотра. В версии 0.2.0 за выбор фоновых страниц для выгрузки отвечает [модуль на Rust](overlay/browser/components/tabbrowser/rustfox_memory/src/lib.rs). Движок Gecko, JavaScript и расширения Firefox остаются на месте.

### Как настроить память

Откройте `about:preferences#tabsBrowsing` и найдите **Performance → Memory saver**.

| Режим | Когда вкладка может выгрузиться |
| --- | --- |
| **Balanced** · по умолчанию | Через 10 минут в фоне, если браузер выделил от 1 ГиБ частной памяти. От 1,5 ГиБ достаточно 5 минут. |
| **Eco** | Через 3 минуты в фоне при расходе от 704 МиБ. Предзагрузка новой вкладки отключена. |
| **Performance** | Остаётся штатная реакция Firefox на нехватку памяти. |

Для почты или редактора выберите **Always keep this tab active** в меню вкладки. RustFox также проверяет ввод, воспроизведение медиа, активные звонки и другие признаки работы страницы. При возврате на выгруженную вкладку сайт загружается заново. Для важных несохранённых данных используйте ручное исключение.

В `about:unloads` видны режим, объём выделенной частной памяти и число выгрузок за сеанс. Этот счётчик памяти отличается от физической RAM в диспетчере задач. [Результаты и методика измерений](MEMORY.md).

### Установка и обновление

1. Скачайте [установщик для Windows x64](https://github.com/Justhateme0/RustFox/releases/download/v0.2.0/RustFox-0.2.0-win64-setup.exe) и сверьте хеш с [SHA256SUMS.txt](https://github.com/Justhateme0/RustFox/releases/download/v0.2.0/SHA256SUMS.txt). Браузер и установщик пока без цифровой подписи. SmartScreen может показать предупреждение.
2. Если уже установили RustFox, закройте его и удалите предыдущую сборку через параметры Windows. Профиль сохранится.
3. Запустите мастер и открывайте RustFox через созданный ярлык. Интерфейс браузера на английском, установщик на русском. Права администратора не нужны.

В **Settings → About** можно проверить релизы GitHub и включить проверку при запуске. По умолчанию она выключена. Обновления устанавливаются вручную.

## English

RustFox is an independent Firefox build for Windows with Material-inspired light and dark themes, a custom new tab page and private browsing artwork. In 0.2.0 a [Rust module](overlay/browser/components/tabbrowser/rustfox_memory/src/lib.rs) ranks idle tabs. Firefox still provides Gecko, JavaScript and extension support.

### Memory saver

Open `about:preferences#tabsBrowsing` and choose **Performance → Memory saver**.

| Mode | When a background tab becomes eligible |
| --- | --- |
| **Balanced** · default | After 10 minutes at 1 GiB of private committed memory or 5 minutes at 1.5 GiB. |
| **Eco** | After 3 minutes at 704 MiB. Skips new tab preloading. |
| **Performance** | Leaves low-memory handling to Firefox. |

Right-click a tab and choose **Always keep this tab active** for mail, editors and important drafts. RustFox checks for edits, playback and active calls. Unloaded pages reload when selected. Keep important unsaved work on a protected tab.

Visit `about:unloads` to see your mode, private committed memory and session unload count. The [benchmark notes](MEMORY.md) distinguish this counter from physical RAM.

### Install and update

Download the [Windows installer](https://github.com/Justhateme0/RustFox/releases/download/v0.2.0/RustFox-0.2.0-win64-setup.exe) and compare its hash with [SHA256SUMS.txt](https://github.com/Justhateme0/RustFox/releases/download/v0.2.0/SHA256SUMS.txt). The browser and installer are unsigned. Windows SmartScreen may show a warning.

Close and uninstall a previous RustFox build from Windows Settings first. The uninstaller keeps your profile. Run the Russian-language setup wizard and launch the English-language browser from its shortcut. No administrator access is required.

**Settings → About** can check GitHub for updates. Startup checks are optional and off by default. Install each update manually.

| Windows | Path |
| --- | --- |
| Application | `%LOCALAPPDATA%\Programs\RustFox` |
| Profile used by shortcuts | `%APPDATA%\RustFox\Profile` |

### Source and license

[Build instructions](BUILD.md) · [Release notes](RELEASE.md) · [Firefox revision](UPSTREAM) · [Source notices](SOURCE.txt) · [MPL 2.0](LICENSE)

Apply `overlay/` to the pinned Firefox source tree. Mozilla and third-party components retain their original licenses. Mozilla does not publish RustFox.
