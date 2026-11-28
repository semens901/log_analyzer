```mermaid
%%{init: {"flowchart": {"nodeSpacing": 30, "rankSpacing": 55}} }%%
flowchart TB
    User(["Пользователь"])

    subgraph Entry["Точка входа"]
        Main["__main__.py<br/>запуск приложения"]
    end

    subgraph Application["Слой Application"]
        App["application.py<br/>загрузка данных, запуск GUI"]
    end

    subgraph DataAccess["Слой Data Access"]
        Reader["jsonl_reader.py<br/>потоковое чтение строк"]
    end

    subgraph Core["Слой Core"]
        Parser["parser.py<br/>разбор строк JSON"]
        Schema["schema.py<br/>определение колонок таблицы"]
        Stats["statistics.py<br/>подсчёт записей по уровню"]
    end

    subgraph Models["Модели"]
        PResult["ParsingResult<br/>результат разбора строки"]
        LResult["LoadResult<br/>записи + ошибки"]
        Columns["ColumnSpec<br/>описание колонки таблицы"]
    end

    subgraph Presentation["Слой Presentation (Tkinter)"]
        Launch["gui/app.py<br/>создание окна, цикл событий"]
        Window["main_window.py<br/>сборка секций GUI"]
        TopBar["top_bar.py<br/>информация о файле, кнопка Open"]
        Summary["summary_panel.py<br/>панель счётчиков уровней"]
        Table["log_table.py<br/>таблица с динамическими колонками"]
        Details["detail_panel.py<br/>метаданные записи и JSON"]
        Status["status_bar.py<br/>статус файла и записей"]
        Menu["menu_bar.py<br/>меню File, View, Help"]
        Highlighter["json_highlighter.py<br/>форматирование JSON, подсветка"]
        Format["value_format.py<br/>форматирование ячеек"]
        Theme["theme.py<br/>тёмная палитра и шрифты"]
    end

    subgraph Utils["Utils"]
        LevelUtils["level_utils.py<br/>нормализация уровней"]
    end

    subgraph Reserved["Резерв / не реализовано"]
        Filter["filter_engine.py<br/>фильтрация (не реализована)"]
        Sorter["sorter.py<br/>сортировка строк (не подключена)"]
        Config["config.py<br/>конфигурация (резерв)"]
        DateTime["datetime_utils.py<br/>работа со временем (резерв)"]
        Terminal["terminal.py<br/>вывод в консоль (резерв)"]
        Formatter["formatter.py<br/>текстовый вывод (резерв)"]
        LogEntry["log_entry.py<br/>модель записи (резерв)"]
        ReadResult["read_result.py<br/>модель чтения (резерв)"]
        Demo["demo_data.py<br/>старые демо-данные"]
    end

    User --> Main
    Main --> App

    App --> Reader
    App --> Parser
    App --> Schema
    App --> Stats
    App --> LResult
    App --> Launch

    Parser --> PResult
    Schema --> Columns
    Stats --> LevelUtils

    Launch --> Window
    Window --> TopBar
    Window --> Summary
    Window --> Table
    Window --> Details
    Window --> Status
    Window --> Menu
    Window --> LResult
    Window --> Columns
    Details --> Highlighter
    Details --> Columns
    Table --> Columns
    Table --> Format
    Table --> LevelUtils

    TopBar & Summary & Table & Details & Status & Menu & Window & Highlighter & Format --> Theme

    classDef reserved fill:#2b2b2b,stroke:#555,stroke-dasharray:4 3,color:#888
    class Filter,Sorter,Config,DateTime,Terminal,Formatter,LogEntry,ReadResult,Demo reserved
```

## Примечания

- Каждый узел показывает имя модуля и краткое назначение (2–8 слов); расстояние
  между узлами увеличено, чтобы подписи не перекрывались.
- Сплошные стрелки — зависимости времени выполнения / импорта. Диаграмма отражает
  код пакета `src/loganalyzer/` в текущем состоянии.
- **Application** (`application.py`) — композитный корень: читает файл через
  Data Access, разбирает строки в Core, определяет колонки (`core/schema.py`),
  строит `LoadResult` / `ColumnSpec`, считает счётчики и передаёт данные
  в Presentation.
- **Presentation** зависит от **Models**, общих **Utils** и собственных виджетов.
  От **Core** и **Data Access** не зависит: GUI никогда не читает и не разбирает
  файлы.
- **Core** не зависит от Presentation; использует **Models** и общие **Utils**
  (нормализация уровней, работа со временем).
- Резервные модули (пунктир) пока не подключены: фильтрация/поиск
  (`filter_engine.py`), сортировка строк (`sorter.py`, временно отключена),
  конфигурация, работа со временем, консольный вывод, форматирование
  и устаревшие модели.
- `gui/demo_data.py` оставлен только для справки; приложение загружает реальные
  JSONL-данные из `examples/sample.jsonl`.