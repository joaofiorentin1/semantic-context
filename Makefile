.PHONY: install lint test build check diagrams all

install:
	pip install -r apps/validation/requirements-dev.txt

lint:
	python3 apps/validation/lint.py

test:
	python3 -m pytest apps/validation/tests -q

build:
	python3 apps/skill/render/build.py

check:
	python3 apps/skill/render/build.py --check

diagrams:
	python3 docs/diagrams/generate.py

all: lint test check
