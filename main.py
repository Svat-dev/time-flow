"""TimeFlow - Time tracking application entry point."""

from __future__ import annotations

import sys

from app.application import Application, create_app


def main() -> int:
    app = create_app()
    Application(app).run()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
