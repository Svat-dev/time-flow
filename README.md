# TimeFlow

TimeFlow is a desktop time-tracking application built with Python and PySide6. It helps users organize activities, track working time, manage categories, and analyze daily productivity.

## Features

- Create, edit, and archive categories with custom colors (names are unique regardless of letter case, including Cyrillic).
- Track time with an activity timer (start, stop, switch).
- Manually create, edit, and delete activities; overlapping and future entries are rejected with a clear message.
- View activities on a daily timeline with category filtering; browse any past day with the ‹ › buttons, the date picker, or the «История» calendar.
- Analyze time usage and category statistics for a day, a week, or a month.
- Store data locally using SQLite with WAL mode for performance.
- Dark theme defined in a single QSS file (`resources/styles/app.qss`).

## Requirements

- Python 3.10+ (CI builds use 3.14)
- PySide6 (`PySide6_Essentials`)
- Linux, Windows, or macOS

## Installation

Clone the repository:

```bash
git clone https://github.com/Svat-dev/time-flow.git
cd time-flow
```

Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate
```

On Windows:

```powershell
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Generate UI Python files:

```bash
make ui-generate
```

Run the application:

```bash
make app-run
```

Alternatively:

```bash
python main.py
```

## Сборка (exe и pkg)

Сборка выполняется на той ОС, для которой нужен результат: PyInstaller не собирает кросс-платформенно.

```bash
pip install -r requirements-dev.txt
python packaging/build.py        # или: make build
```

| ОС      | Результат                                              |
|---------|--------------------------------------------------------|
| Windows | `dist/TimeFlow.exe` — один файл, без консоли           |
| macOS   | `dist/TimeFlow.app` и `dist/TimeFlow-<версия>.pkg`     |

- Версия и идентификатор пакета — в `app/version.py`.
- Иконки (`resources/icons/app.{png,ico,icns}`) генерируются скриптом `packaging/make_icons.py`; можно заменить своими файлами с теми же именами.
- Собранное приложение хранит базу в папке пользователя: `%APPDATA%\TimeFlow` на Windows, `~/Library/Application Support/TimeFlow` на macOS. При запуске из исходников база по-прежнему лежит в `data/`. Путь можно задать переменной `TIMEFLOW_DB_PATH`.
- Подпись на macOS необязательна: задайте `MACOS_CODESIGN_IDENTITY` (для `.app`) и `MACOS_INSTALLER_IDENTITY` (для `.pkg`). Без подписи Windows SmartScreen и macOS Gatekeeper покажут предупреждение при первом запуске.
- Сборка обоих вариантов без своих машин: workflow `.github/workflows/build.yml` (запуск вручную или по тегу `v*`), готовые файлы появятся в Artifacts.

## Architecture

The project uses a layered architecture that separates the user interface, business logic, data access, and domain models.

```text
time-flow/
├── app/                  # Application initialization and configuration
│   ├── application.py
│   ├── config.py         # Configuration management
│   ├── database.py       # SQLite connection & versioned schema migrations
│   ├── logging_setup.py  # Log file and global error handler
│   ├── paths.py          # Resource and data paths (source and packaged app)
│   └── version.py        # Name, version, bundle id
│
├── models/               # Application data models (dataclasses)
│   ├── activity.py
│   ├── analytics.py
│   └── category.py
│
├── repositories/         # SQLite data access layer
│   ├── category_repository.py
│   └── time_entry_repository.py
│
├── services/             # Business logic
│   ├── activity_service.py
│   ├── analytics_service.py
│   ├── category_service.py
│   ├── timer_service.py
│   └── validation.py     # Shared limits and cleaning rules
│
├── ui/                   # PySide6 graphical interface
│   ├── dialogs/           # Activity and category dialogs (shared FormDialog base)
│   ├── widgets/           # Reusable UI components (TimelineWidget, CategoryRowWidget)
│   └── windows/           # Main application window
│
├── resources/styles/     # app.qss — the application stylesheet
├── utils/                # Colors, date/time helpers, Qt-free timeline layout
├── packaging/            # Build scripts for exe and pkg
├── tests/                # Tests for models, repositories, services, layout
├── data/                 # SQLite database and log (created at runtime, source runs only)
│
├── main.py               # Application entry point
├── Makefile              # Development commands
└── requirements.txt      # Python dependencies
```

### Main Components

- **Models** — define application entities using frozen Python dataclasses with slots for memory efficiency.
- **Repositories** — handle database queries and persistence with type-safe methods.
- **Services** — implement activity management, time tracking, and analytics with validation.
- **UI** — handles user interaction; loads each day's entries once for both the timeline and analytics, and polls only while a timer is running; styled by `resources/styles/app.qss`; only dynamic colors (category colors) are set from code.
- **App** — initializes the application, database, and stylesheet with dependency injection.
- **Utils** — provides reusable helper functions.

## Database

TimeFlow uses SQLite for local data storage with the following optimizations:

- WAL (Write-Ahead Logging) mode for better concurrency
- Foreign key constraints enabled
- Indexes on frequently queried columns
- Trigger for automatic `updated_at` timestamp updates
- Unique index on a constant expression (`ON time_entries((1)) WHERE ended_at IS NULL`) so the database itself allows only one running entry
- Schema version in `PRAGMA user_version`; migrations run once at startup (older databases with several running entries are repaired automatically)
The database is automatically initialized when the application starts.

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest
```

The tests cover models, repositories, services, schema migrations and the timeline layout. They run without Qt. The window itself is checked manually.

## Logs and errors

Unexpected errors are written to `timeflow.log` next to the database (`data/` when running from source, the user data folder in the packaged app) and shown in a message box, so a windowed build never fails silently.

## Known limitations

- Times are stored as local time without a time zone, so on a daylight-saving change a duration can be off by an hour.
- The «Сегодня» view does not advance by itself at midnight; press the button again.
- The window layer is not covered by automated tests.
