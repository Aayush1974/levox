# Levox Makefile
# Common development and deployment tasks

.PHONY: help install install-dev test lint format clean build demo run-cli

# Default target
help:
	@echo "Levox - PII/GDPR Detection CLI"
	@echo "================================"
	@echo ""
	@echo "Available targets:"
	@echo "  install      - Install production dependencies"
	@echo "  install-dev  - Install development dependencies"
	@echo "  test         - Run tests with coverage"
	@echo "  lint         - Run linting and type checking"
	@echo "  format       - Format code with black and isort"
	@echo "  clean        - Clean build artifacts and cache"
	@echo "  build        - Build package distribution"
	@echo "  demo         - Run demonstration script"
	@echo "  run-cli      - Run CLI application"
	@echo "  validate     - Validate configuration and patterns"
	@echo "  docs         - Generate documentation"

# Install production dependencies
install:
	pip install -r requirements.txt

# Install development dependencies
install-dev:
	pip install -r requirements.txt
	pip install -e .
	pip install pytest pytest-cov black isort flake8 mypy

# Run tests
test:
	pytest tests/ -v --cov=levox --cov-report=html --cov-report=term

# Run linting and type checking
lint:
	flake8 levox/ --max-line-length=88 --extend-ignore=E203,W503
	black --check --diff levox/
	isort --check-only --diff levox/
	mypy levox/ --ignore-missing-imports

# Format code
format:
	black levox/
	isort levox/

# Clean build artifacts
clean:
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	rm -rf .pytest_cache/
	rm -rf htmlcov/
	rm -rf .coverage
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

# Build package
build: clean
	python setup.py sdist bdist_wheel

# Run demo
demo:
	python demo.py

# Run CLI
run-cli:
	python -m levox.cli --help

# Validate configuration
validate:
	python -c "from levox.core.config import load_default_config; config = load_default_config(); config.validate(); print('Configuration is valid')"

# Generate documentation
docs:
	@echo "Documentation generation not yet implemented"
	@echo "Use 'make help' to see available targets"

# Quick development setup
dev-setup: install-dev format lint test

# CI/CD pipeline simulation
ci: lint test build

# Install in development mode
dev-install:
	pip install -e .

# Uninstall
uninstall:
	pip uninstall levox -y

# Show project info
info:
	@echo "Project: Levox"
	@echo "Version: $(shell python -c "import levox; print(levox.__version__)")"
	@echo "Python: $(shell python --version)"
	@echo "Pip: $(shell pip --version)"
	@echo "Location: $(shell pwd)"

# Show dependencies
deps:
	pip list | grep -E "(click|pydantic|pyyaml|rich|psutil)"

# Performance test
perf-test:
	python -c "from levox.utils.performance import PerformanceMonitor; pm = PerformanceMonitor(); print('Performance monitor initialized')"

# Security check
security:
	pip install safety
	safety check

# Package check
package-check:
	pip install twine
	twine check dist/*

# Full release process
release: clean lint test build package-check
	@echo "Release build completed successfully!"
	@echo "Distribution files are in dist/ directory"
