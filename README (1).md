# Автотесты The Internet. Вариант № 7

Проект на Python, Selenium WebDriver, pytest и Selene. В наборе десять лабораторных работ, всего 80 кейсов с одним smoke-тестом.

[Отчёт по лабораторным работам](reports/README.md) · [Три полных прогона](reports/README.md#три-полных-прогона)

## Запуск в PowerShell

Нужны Python 3.10+, Chrome или Firefox и доступ к [учебному стенду](https://the-internet.herokuapp.com/). Для итоговой серии нужны оба браузера. Selenium Manager подбирает драйвер при первом запуске.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -v tests/test_smoke.py
.\.venv\Scripts\python.exe -m pytest -v tests/test_lab05.py
.\.venv\Scripts\python.exe -m pytest -v --html=artifacts/report.html --self-contained-html
```

Для воспроизведения итоговой конфигурации и вывода отдельных HTML и XML:

```powershell
.\.venv\Scripts\python.exe run_stability.py --check-mouse-first
```

Скрипт сначала проверяет четыре сценария мыши, затем запускает полный набор три раза. Для основного набора выбран Firefox headless, для перетаскивания — Chrome headless. Новые результаты сохраняются в `artifacts/stability-<дата-время>/`.

## Конфигурация обычного запуска

| Переменная | По умолчанию | Назначение |
| --- | --- | --- |
| `BASE_URL` | `https://the-internet.herokuapp.com` | Адрес стенда |
| `BROWSER` | `chrome` | Chrome или Firefox |
| `HEADLESS` | `0` | Значение `1` включает режим без окна |
| `WAIT_TIMEOUT` | `10` | Таймаут ожидания в секундах |
| `PAGE_TIMEOUT` | `60` | Таймаут загрузки страницы в секундах |
| `DRAG_BROWSER` | Значение `BROWSER` | Браузер для перетаскивания |
| `UPLOAD_ROOT`, `DOWNLOAD_ROOT` | Временная папка ОС | Корни для временных файлов |

Например, для обычного запуска Firefox в PowerShell установите `$env:BROWSER = 'firefox'`.

## Структура проекта

- [tests/](tests/) — тесты работ № 1–10 и smoke-тест.
- [pages/](pages/) — объекты страниц и действия.
- [conftest.py](conftest.py) — фикстуры драйвера, ожиданий, временных каталогов и прикрепление снимков.
- [experiments/](experiments/) — отдельные демонстрации ожиданий и падения Selene.
- [reports/](reports/) — отчёт, снимки, сохранённые результаты HTML и JUnit XML. Чтобы использовать фильтры pytest-html, скачайте HTML и откройте его в браузере.
