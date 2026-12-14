# RustFox 0.2.0 · Windows x64

**Предварительный релиз от #liquidated** · [Русский и English](https://github.com/Justhateme0/RustFox/blob/v0.2.0/README.md) · [Замеры памяти](https://github.com/Justhateme0/RustFox/blob/v0.2.0/MEMORY.md)

## Что изменилось

- Модуль на Rust выбирает фоновую вкладку с учётом времени простоя, активности и памяти общих процессов. Экономия работает и при пяти вкладках.
- В `about:preferences#tabsBrowsing` появились Balanced, Eco и Performance. В `about:unloads` можно посмотреть расход выделенной памяти и число выгрузок.
- Пункт **Always keep this tab active** защищает выбранную вкладку. Дополнительные проверки учитывают черновики, звонки, редакторы, видео, приватные окна и обработчики закрытия страницы.
- В **Settings → About** можно проверить обновления на GitHub. Автоматическую проверку при запуске можно включить отдельно. Установка остаётся ручной.

В тесте пяти публичных страниц расход составил **528 МиБ** против 551 МиБ у предыдущей тестовой сборки. На пяти синтетических страницах по 360 МиБ после имитации простоя и выгрузки четырёх страниц получилось **652 МиБ** против 2 196 МиБ. При активной работе со всеми пятью тяжёлыми страницами расход оставался выше 2 ГиБ. При возврате на выгруженную вкладку её содержимое загружается заново.

## Установка

Сверьте SHA-256 файла `RustFox-0.2.0-win64-setup.exe` с `SHA256SUMS.txt`. Если уже установили RustFox, закройте его и удалите предыдущую сборку через параметры Windows. Профиль сохранится. Запустите установщик и открывайте браузер через новый ярлык. Браузер и установщик пока без цифровой подписи.

## English

This preview adds Rust-based tab ranking, three memory modes, a per-tab **Always keep this tab active** option, an unload counter and optional GitHub release checks. Balanced is the default. Site isolation remains enabled. Unloaded tabs reload on selection.

Five public pages used **528 MiB** in a clean headless profile, down from 551 MiB in the earlier test build. Five synthetic 360 MiB pages used **652 MiB** after simulated inactivity and four unloads. All five heavy pages together still needed over 2 GiB. See the [method and limits](https://github.com/Justhateme0/RustFox/blob/v0.2.0/MEMORY.md).

Verify the installer against `SHA256SUMS.txt`. Close and uninstall any previous RustFox build first. Your profile is retained. The installer uses Russian and the browser UI uses English. Both binaries are unsigned. Updates require manual installation.
