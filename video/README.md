# RustFox 0.2.1 · видео

[Скачать MP4](https://github.com/Justhateme0/RustFox/releases/download/v0.2.1/RustFox-0.2.1-tour.mp4) · 40 с · 1920 × 1080 · 30 кадров/с · H.264 + AAC

[render.mjs](render.mjs) рисует пейзаж, анимацию логотипа, титры, курсор и диаграммы. На экране показаны снимки настоящей сборки с переходами между состояниями. Время между действиями сокращено. [score.mjs](score.mjs) синтезирует музыку и звуки кликов со скоростью 48 000 отсчётов в секунду. Голосовой дорожки нет.

| Время | Глава |
|---|---|
| 00:00 | RustFox для Windows |
| 00:04 | Светлая и тёмная темы |
| 00:10 | Приватное окно |
| 00:14 | Режимы управления памятью |
| 00:20 | Ручная выгрузка и возврат на сайт |
| 00:26 | Расход RAM на пяти сайтах |
| 00:31 | Пять минут простоя в Eco |
| 00:36 | Ссылка на проект |

## Повторить рендер

Из корня репозитория с Node.js 24 и FFmpeg 8 в PATH

~~~powershell
npm --prefix video ci --ignore-scripts
node video/render.mjs --stills
npm --prefix video run render
~~~

Ключевые кадры появятся в `video/output`, полный ролик в `dist/RustFox-0.2.1-tour.mp4`. Сокращённая GIF для README создаётся из него следующей командой.

~~~powershell
ffmpeg -v error -y -i dist/RustFox-0.2.1-tour.mp4 -an -filter_complex "[0:v]select='between(t,1.8,9.7)+between(t,14.4,19.5)+between(t,27.5,30.5)',setpts=N/(30*TB),fps=9,scale=800:-2:flags=lanczos,split[a][b];[a]palettegen=stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle" -loop 0 assets/rustfox-tour.gif
~~~

Для новых снимков используйте [VisualCheck.py](../scripts/VisualCheck.py) с ключами `--check --tour` и тёмной темой по [инструкции](../tests/README.md). Кадры в [frames](frames) сняты в окне 1360 × 840. Логотип и надпись лежат в [branding](../branding), остальной интерфейс в [assets](../assets). Шрифт Manrope распространяется по SIL OFL 1.1 через @fontsource. Источники чисел для графиков доступны в [отчёте](../MEMORY.md).
