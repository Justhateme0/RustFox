# Как повторить проверку RustFox 0.2.1

Запускайте команды в MozillaBuild из корня Firefox на Windows x64. Нужны PowerShell 7, собранный Firefox и окружение mach desktop-theme. Используется временный профиль Marionette для каждого запуска. Для внешних сайтов требуется интернет. Для сравнения версий подготовьте дополнительно распакованный пакет v0.2.0 по пути из переменной `old`. Если проверяете одну версию, уберите `"$old"` из цикла.

~~~bash
export MOZBUILD_STATE_PATH=/d/mozbuild-state
export PYTHONDONTWRITEBYTECODE=1
cd /d/mozilla-source/firefox
scripts=D:/rustfox-release/scripts
old=obj-firefox/dist/rustfox-02-final/firefox.exe
new=D:/rustfox-release/work/021/payload/firefox.exe

function run_probe() {
  local bin="$1"
  local testfile="$2"
  shift 2
  python3 mach python --virtualenv desktop-theme -- "$scripts/$testfile.py" \
    --binary "$bin" --setpref browser.privacySegmentation.createdShortcut=true \
    --setpref browser.newtabpage.activity-stream.testing.shouldInitializeFeeds=true "$@"
}

for bin in "$old" "$new"; do
  run_probe "$bin" LiveSites
  run_probe "$bin" MemoryBench --size 32 --detail
  run_probe "$bin" MemoryBench --size 64 --detail
  run_probe "$bin" MemoryBench --size 360
  run_probe "$bin" MemoryBench --size 8 --speed
done

run_probe "$new" MemoryBench --size 64 --mode eco --real-wait 295 --detail
run_probe "$new" MemoryBench --size 16 --cycles 25 --detail
run_probe "$new" MemoryGuards
run_probe "$new" PreloadCheck
run_probe "$new" SharedCheck
run_probe "$new" PrivateCheck
run_probe "$new" RetentionCheck --size 16 --cycles 30 --detail
run_probe "$new" VisualCheck --check --prefix rustfox-light --setpref ui.systemUsesDarkTheme=0
run_probe "$new" VisualCheck --check --prefix rustfox-dark --setpref ui.systemUsesDarkTheme=1
run_probe "$new" VisualCheck --check --prefix rustfox-small --compact --setpref ui.systemUsesDarkTheme=0
~~~

`--size` задаёт объём тестового массива на странице в МиБ. Ограничений памяти процессам не выставляется. Для проверки на слабой системе начните с 32. Вариант 360 удерживает не менее 1 800 МиБ только в пяти JS-массивах.

`ACTIVE`, `IDLE`, `LIVE`, `CYCLE` и `AFTER_CLOSE` содержат четыре числа в порядке «процессы, частная физическая память в МиБ, private commit в МиБ, потоки». Измеритель берёт PID у запущенного тестового браузера через ChromeUtils.requestProcInfo и сверяет весь набор с Win32_PerfFormattedData_PerfProc_Process. При изменении набора запрашивается новая выборка. CPU_ms суммируется только по ещё работающим процессам и не подходит для сравнения до и после выгрузки.

`SWITCH` и `NAV` показывают число измерений, медиану, 95-й перцентиль и максимум в миллисекундах. Переключение измеряется до TabSwitchDone. Загрузка измеряется до loadEventEnd в Navigation Timing после пяти разогревочных переходов. `RESTORED` включает переключение, загрузку и проверку DOM на локальном сервере. Реальные сайты могут восстанавливаться дольше и требуют доступа к сети.

Тест сайтов для отчёта включал example.com. Визуальный тест для ролика открывает Rust, Python и Mozilla. Артефакты предыдущих замеров сохранены как текстовые файлы. Контрольные суммы в `payload.sha256` относятся к публичному установщику. От тестового пакета отличается только файл `SOURCE.txt` со ссылкой на опубликованные исходники.

`MemoryGuards` использует синтетическое соединение WebRTC, поток, форму, редактируемую область и beforeunload. Проверки вручную на личных данных не проводились. `VisualCheck` сохраняет снимки в каталог artifacts дерева Firefox. Автоматизация временно скрывает служебную маркировку удалённого управления только на время снимка окна.

Тест на повторное открытие и закрытие вкладок не подменяет многочасовое профилирование. Для более долгой проверки предусмотрен параметр `--cycles`.
