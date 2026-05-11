DC = docker compose
EXEC = docker exec
ENV = --env-file .env
APP_FILE = docker-compose.yml
TEST_FILE = docker-compose.test.yml
APP_CONTAINER = api

.PHONY: app
app:
	${DC} -f ${APP_FILE} ${ENV} up --build -d

.PHONY: app-down
app-down:
	${DC} -f ${APP_FILE} down

.PHONY: app-logs
app-logs:
	${DC} -f ${APP_FILE} ${ENV} logs -f

.PHONY: app-shell
app-shell:
	${EXEC} -it ${APP_CONTAINER} bash

.PHONY: worker-logs
worker-logs:
	${DC} -f ${APP_FILE} ${ENV} logs -f worker

.PHONY: restart-worker
restart-worker:
	${DC} -f ${APP_FILE} restart worker

.PHONY: ps
ps:
	${DC} -f ${APP_FILE} ps

.PHONY: clean
clean:
	${DC} -f ${APP_FILE} down --remove-orphans -v

.PHONY: migration
migration:
	${EXEC} ${ENV} ${APP_CONTAINER} uv run alembic revision --autogenerate -m "${MESSAGE}"

.PHONY: migrate
migrate:
	${EXEC} ${ENV} ${APP_CONTAINER} uv run alembic upgrade head

.PHONY: rollback
rollback:
	${EXEC} ${ENV} ${APP_CONTAINER} uv run alembic downgrade -1

.PHONY: install
install:
	uv sync

.PHONY: lock
lock:
	uv lock

.PHONY: lint
lint:
	uv run ruff check .

.PHONY: format
format:
	uv run ruff format .

.PHONY: test
test: test-unit test-integration

.PHONY: test-unit
test-unit:
	uv run pytest -m "unit" -v --disable-warnings

.PHONY: test-integration
test-integration:
	$(MAKE) test-down || true
	trap '$(MAKE) test-down' EXIT; \
	$(MAKE) test-up && \
	${DC} -f ${TEST_FILE} ${ENV} run --rm --build tests

.PHONY: test-up
test-up:
	${DC} -f ${TEST_FILE} ${ENV} up -d --build --force-recreate db-test

.PHONY: test-down
test-down:
	${DC} -f ${TEST_FILE} ${ENV} down --remove-orphans -v

.PHONY: coverage
coverage:
	rm -rf .coverage htmlcov/
	uv run pytest --cov --cov-report=term-missing --cov-report=html --disable-warnings
