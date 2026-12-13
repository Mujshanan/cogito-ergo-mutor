PYTHON ?= python3

.PHONY: build test clean

build:
	$(PYTHON) scripts/build.py --mode frozen

test:
	$(PYTHON) -m pytest -q

clean:
	rm -rf build/* output/*
