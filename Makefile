UI_DIR = ui/windows

.PHONY: app-run ui-generate icons test build clean

app-run:
	@python main.py

ui-generate:
	@pyside6-uic $(UI_DIR)/main_window.ui -o $(UI_DIR)/ui_main_window.py

build:
	@python packaging/build.py

clean:
	@rm -rf build dist
