.ONESHELL:
# .SHELLFLAGS := -ec

.PHONY:  format lint

UV := $(shell which uv)

_ := $(shell [ "$$(git config --get core.hooksPath)" = ".githooks" ] || git config core.hooksPath .githooks)

format:
	@${UV} run ruff check --fix .
	@${UV} run ruff format .

lint:
	@${UV} run ruff check .
	@${UV} run ruff format --check .
