**Windows x64 · #liquidated** · [Скачать RustFox / Download](https://github.com/Justhateme0/RustFox/releases/download/v0.2.1/RustFox-0.2.1-win64-setup.exe) · [Видео / Video · 40 s · MP4](https://github.com/Justhateme0/RustFox/releases/download/v0.2.1/RustFox-0.2.1-tour.mp4) · [SHA-256](https://github.com/Justhateme0/RustFox/releases/download/v0.2.1/SHA256SUMS.txt)

[![RustFox 0.2.1](https://raw.githubusercontent.com/Justhateme0/RustFox/v0.2.1/assets/rustfox-tour.gif)](https://github.com/Justhateme0/RustFox/releases/download/v0.2.1/RustFox-0.2.1-tour.mp4)

## Что изменилось

- На странице `about:unloads` теперь видны расход памяти по вкладкам, число процессов и приоритет выгрузки. Режимы Balanced, Eco и Performance переключаются прямо на панели.
- В Balanced браузер освобождает скрытую копию новой вкладки после простоя. При открытии нескольких вкладок подряд он использует предзагрузку. В Eco предзагрузка выключена.
- Обновлены светлая и тёмная темы, приватное окно, поиск и ярлыки. Часы на новой вкладке приостанавливаются в фоне.

В тесте пяти публичных сайтов без выгрузки вкладок расход частной физической памяти снизился с **546,6 до 489,6 МиБ**, число процессов с 12 до 11. В отдельном тесте Eco на пяти локальных страницах через пять минут простоя расход снизился с **665,5 до 330,3 МиБ**. Четыре фоновые страницы загрузились заново при выборе. Измерения выполнены в чистых профилях без видимого окна. [Методика, скорость и ограничения](https://github.com/Justhateme0/RustFox/blob/v0.2.1/MEMORY.md)

## Установка

Сверьте хеш установщика с `SHA256SUMS.txt`. Если уже установлен RustFox, закройте его и удалите предыдущую сборку через параметры Windows. Профиль сохранится. Запустите установщик и откройте RustFox через новый ярлык. Браузер и установщик без цифровой подписи. Интерфейс браузера на английском, установщика на русском.

## English

The new **Memory saver** dashboard at `about:unloads` shows tab estimates and process counts. Switch modes or unload a tab from the same page. Balanced now releases the spare new tab after inactivity. This release also refreshes light, dark and private browsing, with a clock that pauses in the background.

Five public pages stayed loaded while private working set dropped from **546.6 to 489.6 MiB** compared with 0.2.0. A separate five-minute Eco test went from **665.5 to 330.3 MiB** as four of five synthetic pages unloaded. All four reloaded on selection. Clean headless profiles were used. Results vary by workload.

Verify the installer against `SHA256SUMS.txt`. Close and uninstall a previous RustFox build from Windows Settings first. Your profile is retained. The installer uses Russian and the browser UI uses English. Both binaries are unsigned. [Documentation](https://github.com/Justhateme0/RustFox/blob/v0.2.1/README.md) · [Video source](https://github.com/Justhateme0/RustFox/tree/v0.2.1/video)
