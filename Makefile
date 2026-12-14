.PHONY: all build check serve preview browser-check

PORT ?= 8765

all: build check

build:
	python3 scripts/build.py

check:
	python3 scripts/check.py

serve:
	python3 scripts/serve.py --port $(PORT)

preview: all
	python3 scripts/preview.py

browser-check:
	SITE_QA_PLAYWRIGHT_MODULE="$(PLAYWRIGHT_MODULE)" SITE_QA_BROWSER="$(BROWSER_EXECUTABLE)" SITE_QA_BASE_URL="http://127.0.0.1:$(PORT)" node scripts/browser-check.cjs
