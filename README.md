# TimeFlow

TimeFlow is a desktop time-tracking application built with Python and PySide6. It helps users organize activities, track working time, manage categories, and analyze daily productivity.

## Features

- Create, edit, and archive categories with custom colors and icons.
- Track time with an activity timer (start, stop, switch).
- Manually create, edit, and delete activities.
- View activities on a daily timeline with category filtering.
- Analyze daily time usage and category statistics.
- Store data locally using SQLite with WAL mode for performance.
- Dark theme defined in a single QSS file (`resources/styles/app.qss`).

## Requirements

- Python 3.10+
- PySide6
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

## Architecture

The project uses a layered architecture that separates the user interface, business logic, data access, and domain models.

```text
time-flow/
├── app/                  # Application initialization and configuration
│   ├── application.py
│   ├── config.py         # Configuration management
│   └── database.py       # SQLite connection & schema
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
│   └── timer_service.py
│
├── ui/                   # PySide6 graphical interface
│   ├── dialogs/           # Activity and category dialogs (shared FormDialog base)
│   ├── widgets/           # Reusable UI components (TimelineWidget, CategoryRowWidget)
│   └── windows/           # Main application window
│
├── resources/styles/     # app.qss — the application stylesheet
├── utils/                # Utility functions (colors, date/time helpers)
├── data/                 # SQLite database (created at runtime)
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
- Unique partial index to enforce single active timer

The database is automatically initialized when the application starts.
