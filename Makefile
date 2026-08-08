.PHONY: dev api web test lint typecheck i18n-extract i18n-compile

dev:
	@echo "Starting API on :8000 and web on :5173"
	@$(MAKE) -j2 api web

api:
	uvicorn tessellator.api.main:app --reload --port 8000

web:
	cd web && npm run dev

test:
	pytest

lint:
	ruff check .
	cd web && npm run lint

typecheck:
	mypy tessellator

# Re-extract translatable strings from the Python source into the template.
i18n-extract:
	pybabel extract -F babel.cfg -o tessellator/locales/messages.pot tessellator

# Compile .po catalogs to .mo for runtime use.
i18n-compile:
	pybabel compile -d tessellator/locales -D messages
