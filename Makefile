SANDBOX ?= $${TMPDIR:-/tmp}/factotum-dev
CLIENT ?= demo
CMD ?=
T ?=

.PHONY: help check test lowercase docs sandbox preview sandbox-reset dev-tap dev-tap-clean

help:
	@echo "make check          run every CI check locally"
	@echo "make test [T=mod]   run the tests, or one module (T=tests.test_core)"
	@echo "make lowercase      lowercase the docs prose"
	@echo "make docs           preview the docs site with zensical"
	@echo "make sandbox        shell (or CMD=...) in the fake-claude sandbox (SANDBOX=dir)"
	@echo "make preview        preview the launch argv for CLIENT (default demo)"
	@echo "make sandbox-reset  rebuild the sandbox from scratch"
	@echo "make dev-tap        build and install a local homebrew tap from the working tree"
	@echo "make dev-tap-clean  remove the local homebrew tap"

check:
	python3 scripts/package.py --check
	python3 -m unittest discover -s tests -p 'test_*.py'
	bash -n install.sh uninstall.sh bin/factotum hooks/factotum-hook.sh scripts/new_release_tag.sh scripts/sync_beta.sh scripts/branch-protection.sh scripts/dev/sandbox
	python3 -c 'import json, pathlib; [json.loads(p.read_text()) for p in pathlib.Path(".").rglob("*.json") if ".git" not in p.parts]'
	python3 scripts/lowercase_docs.py --check

test:
ifeq ($(T),)
	python3 -m unittest discover -s tests -p 'test_*.py'
else
	python3 -m unittest $(T)
endif

lowercase:
	python3 scripts/lowercase_docs.py

docs:
	@if [ -x ~/.venvs/zensical/bin/zensical ]; then ~/.venvs/zensical/bin/zensical serve -o; \
	else echo 'zensical is not installed. Run:'; \
	echo '  python3 -m venv ~/.venvs/zensical'; \
	echo '  ~/.venvs/zensical/bin/pip install "zensical==0.1.8"'; exit 1; fi

sandbox:
	scripts/dev/sandbox --dir "$(SANDBOX)" $(CMD)

preview:
	scripts/dev/sandbox --dir "$(SANDBOX)" fct $(CLIENT)

sandbox-reset:
	scripts/dev/sandbox --dir "$(SANDBOX)" --reset true

dev-tap:
	scripts/dev/tap --dir "$(SANDBOX)"

dev-tap-clean:
	scripts/dev/tap --dir "$(SANDBOX)" --clean
