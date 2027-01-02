.PHONY: setup validate validate-executable-modes validate-kits validate-provider-input-contract refresh-usai-catalog refresh-usai-catalog-check test-kits generate generate-check test coverage security ci clean search install-hooks help

PYTHON ?= python3

help:  ## Show this help message
	@echo "agentic-coding-patterns — Available targets:"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'
	@echo ""
	@echo "Examples:"
	@echo "  make setup         # First-time setup"
	@echo "  make install-hooks # Install pre-commit hooks (opt-in)"
	@echo "  make validate      # Before committing"
	@echo "  make ci            # Full local CI check"

setup:  ## Install dependencies (pip install -e .[dev])
	pip install -e ".[dev]"

install-hooks:  ## Install pre-commit hooks (opt-in for contributors)
	@echo "Installing pre-commit hooks..."
	@if git config --global --get core.hooksPath >/dev/null 2>&1; then \
		echo "⚠️  Detected global core.hooksPath: $$(git config --global --get core.hooksPath)"; \
		echo "    Setting repo-local core.hooksPath to empty to override..."; \
		git config core.hooksPath ""; \
		pre-commit install; \
		echo "✓ Pre-commit hooks installed"; \
		echo "  Note: Repo-local hooksPath set to override global"; \
	else \
		pre-commit install; \
		echo "✓ Pre-commit hooks installed"; \
	fi
	@echo "  Hooks will run automatically on git commit"
	@echo "  To skip hooks: git commit --no-verify"

validate:  ## Run all validators (frontmatter + sensitive terms)
	$(PYTHON) scripts/validate_repo.py
	$(PYTHON) scripts/validate_executable_modes.py

validate-executable-modes:  ## Verify Git-index modes for required executable entrypoints
	$(PYTHON) scripts/validate_executable_modes.py

validate-kits:  ## Validate neutral acq-kits specs against the hybrid/v1 schema (strict: warnings fail)
	$(PYTHON) integrations/isolation/acq-kits/validate-kits.py --strict

validate-provider-input-contract:  ## Validate provider facts, catalogs, and package-to-projection manifests
	$(PYTHON) scripts/validate_provider_input_contract.py

refresh-usai-catalog:  ## Refresh the USAi catalog and its neutral artifacts from one source pull (needs USAI_API_KEY; writes files, never commits)
	node integrations/providers/usai/scripts/refresh.mjs

refresh-usai-catalog-check:  ## Report drift between the USAi catalog artifacts and one fresh source pull (needs USAI_API_KEY; changes no tracked file)
	node integrations/providers/usai/scripts/refresh.mjs --check

test-kits:  ## Install locked linter dependencies, then run kit and adapter tests
	$(PYTHON) -m unittest scripts.tests.test_openchamber_auth
	npm ci --prefix .github/linters --ignore-scripts --no-audit --no-fund --prefer-offline
	node --test .github/linters/tests/*.test.mjs
	node integrations/providers/usai/scripts/build-runtime-artifact.mjs --check
	node --test integrations/isolation/acq-kits/oci-engine/tests/*.test.mjs
	@if command -v node >/dev/null 2>&1; then \
		echo "==> opencode kit tests" && \
		(cd integrations/isolation/acq-kits/opencode && npm test) && \
		echo "==> usai-provider kit tests" && \
		(cd integrations/isolation/acq-kits/usai-provider && node --test 'tests/**/*.test.mjs') && \
		echo "==> paseo kit tests" && \
		(cd "$(CURDIR)/integrations/isolation/acq-kits/paseo" && node --test 'tests/**/*.test.mjs') && \
		echo "==> providers/usai catalog + emitter tests" && \
		(cd "$(CURDIR)/integrations/providers/usai" && node --test 'tests/**/*.test.mjs'); \
	else \
		echo "⚠️  node not installed — skipping acq-kits node tests"; \
	fi

scan-shell:  ## Scan shell scripts + markdown bash blocks for unsafe patterns (#154)
	$(PYTHON) scripts/scan_unsafe_shell.py .

generate:  ## Generate INDEX.yaml from patterns
	$(PYTHON) scripts/generate_index.py
	$(PYTHON) scripts/generate_catalog.py

generate-check:  ## Verify INDEX.yaml is up to date (used in pre-commit)
	$(PYTHON) scripts/generate_index.py --check
	$(PYTHON) scripts/generate_catalog.py --check

search:  ## Search patterns (e.g., make search TAG=security)
	@if [ -z "$(QUERY)" ] && [ -z "$(TAG)" ] && [ -z "$(STATUS)" ] && [ -z "$(PERSONA)" ] && [ -z "$(TOOL)" ]; then \
		echo "Usage: make search [QUERY=text] [TAG=tag] [STATUS=status] [PERSONA=persona] [TOOL=tool]"; \
		echo ""; \
		echo "Examples:"; \
		echo "  make search TAG=security"; \
		echo "  make search STATUS=recommended"; \
		echo "  make search QUERY='code review' TOOL=cursor"; \
	else \
		$(PYTHON) scripts/search_patterns.py $(if $(QUERY),--query "$(QUERY)") $(if $(TAG),--tag $(TAG)) $(if $(STATUS),--status $(STATUS)) $(if $(PERSONA),--persona $(PERSONA)) $(if $(TOOL),--tool $(TOOL)); \
	fi

security:  ## Run security audit (pip-audit for CVEs)
	pip-audit --skip-editable

test:  ## Run pytest test suite
	@if [ -d "scripts/tests" ] && [ "$$(ls -A scripts/tests/*.py 2>/dev/null)" ]; then \
		PYTHONPATH=scripts pytest scripts/tests/ -v; \
	else \
		echo "⚠️  No tests found in scripts/tests/"; \
		echo "    Create tests to enable this check (see issue #16)"; \
	fi

test-cases:  ## Run pattern test cases (test-cases.yml validation)
	python scripts/run_test_cases.py --verbose

coverage:  ## Run tests with coverage report
	PYTHONPATH=scripts python3 -m pytest scripts/tests/ \
		--cov=scripts \
		--cov-report=html \
		--cov-report=term
ci:  ## Full CI check (validate + security + test + pre-commit checks)
	@echo "==> Running pre-commit checks (duplicates pre-commit hooks)..."
	@if command -v pre-commit >/dev/null 2>&1; then \
		pre-commit run --all-files; \
	else \
		echo "⚠️  pre-commit not installed, skipping hook checks"; \
		echo "    Install with: pip install pre-commit"; \
	fi
	@echo ""
	@echo "==> Running validators..."
	@$(MAKE) --no-print-directory validate
	@echo ""
	@echo "==> Scanning for unsafe shell patterns..."
	$(PYTHON) scripts/scan_unsafe_shell.py .
	@echo ""
	@echo "==> Validating acq-kits (hybrid/v1 schema)..."
	$(PYTHON) integrations/isolation/acq-kits/validate-kits.py --strict
	@echo ""
	@echo "==> Validating provider input contract..."
	$(PYTHON) scripts/validate_provider_input_contract.py
	@echo ""
	@echo "==> Running security audit..."
	pip-audit --skip-editable
	@echo ""
	@echo "==> Running tests..."
	@if [ -d "scripts/tests" ] && [ "$$(ls -A scripts/tests/*.py 2>/dev/null)" ]; then \
		PYTHONPATH=scripts pytest scripts/tests/ -v; \
	else \
		echo "⚠️  No tests found — skipping"; \
	fi
	@echo ""
	@echo "==> Running acq-kits node tests..."
	@$(MAKE) --no-print-directory test-kits
	@echo ""
	@echo "==> Running pattern test cases..."
	@$(MAKE) --no-print-directory test-cases
	@echo ""
	@echo "✓ All checks passed"

clean:  ## Remove generated files and caches
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	rm -rf .pytest_cache/ .ruff_cache/
