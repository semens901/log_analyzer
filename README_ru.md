# LogAnalyzer

LogAnalyzer — локальное приложение на Python для чтения, просмотра, фильтрации
и анализа структурированных JSON-логов (JSONL). Проект рассчитан на **Python 3.8**
и использует **только стандартную библиотеку**.

## Статус

Реализовано:

- Многослойный пакет (Models / Data Access / Core / Application / Presentation).
- **Чтение JSONL** (`data_access/jsonl_reader.py`) и **разбор JSON** (`core/parser.py`).
- Базовая **статистика**: количество записей по уровню логирования
  (`core/statistics.py`, алиасы WARN/ERR/FATAL нормализуются).
- **Динамические колонки**: роли Time/Level/Logger/Message определяются по общим
  алиасам; до четырёх дополнительных ключей добавляются по оценке полезности
  (всего 6–8). Отсутствующие значения показываются как `None`; вложенные объекты
  и массивы занимают одну колонку.
- **Тёмная тема Tkinter**: по умолчанию загружает `examples/sample.jsonl`, другие
  JSONL-файлы открываются через **Open File**.

Пока не реализовано: фильтрация, поиск, сортировка строк (временно отключена в
динамической таблице), расширенная аналитика, live-tail и экспорт.

## Запуск GUI

Требования: Python 3.8+ с Tkinter и графическая сессия.
Tkinter — системный пакет, а не pip-зависимость:

- Debian / Ubuntu / **Astra Linux** (на базе Debian): `sudo apt install python3-tk`
- Arch / **Manjaro**: `sudo pacman -S tk`

Из каталога `src`:

```bash
cd src
python -m loganalyzer
```

По умолчанию приложение загружает `examples/sample.jsonl`; кнопка **Open File**
позволяет открыть другой JSONL-файл.

Откроется окно **LogAnalyzer**. Полное описание интерфейса см. в
[`docs/gui/README_ru.md`](docs/gui/README_ru.md).

## Документация

- [`docs/Architecture_ru.md`](docs/Architecture_ru.md) — структура проекта.
- [`docs/ComponentDiagram_ru.md`](docs/ComponentDiagram_ru.md) — диаграмма компонентов.
- [`docs/Description_of_features_ru.md`](docs/Description_of_features_ru.md) — список функций.
- [`docs/gui/README_ru.md`](docs/gui/README_ru.md) — описание интерфейса GUI.