PYTHON ?= python3
VENV_PYTHON := .venv/bin/python
VPK := dist/steam_group_server_filter.vpk

.PHONY: all build vpk test clean

all: build

vpk: build

build: .venv/.requirements-installed
	$(VENV_PYTHON) build.py
	@echo "VPK generado en $(VPK)"

test: build
	$(VENV_PYTHON) test.py

.venv/.requirements-installed: requirements.txt
	@test -x $(VENV_PYTHON) || $(PYTHON) -m venv .venv
	$(VENV_PYTHON) -m pip install -r requirements.txt
	@touch $@

clean:
	$(RM) $(VPK) dist/sgsf_evidencia.json
