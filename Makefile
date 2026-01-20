.PHONY: help test test-unit test-integration test-llm test-visualization test-all test-cov test-fast test-slow clean install lint format

help:
	@echo "RotasMed - Comandos Disponíveis"
	@echo "=============================================="
	@echo ""
	@echo "Testes:"
	@echo "  make test              - Executar todos os testes"
	@echo "  make test-unit         - Executar testes unitários"
	@echo "  make test-integration  - Executar testes de integração"
	@echo "  make test-llm          - Executar testes de LLM"
	@echo "  make test-visualization - Executar testes de visualização"
	@echo "  make test-all          - Executar todos os testes com cobertura"
	@echo "  make test-cov          - Executar testes com relatório de cobertura"
	@echo "  make test-fast         - Executar testes rápidos"
	@echo "  make test-slow         - Executar testes lentos"
	@echo ""
	@echo "Desenvolvimento:"
	@echo "  make install           - Instalar dependências"
	@echo "  make lint              - Executar linter (flake8)"
	@echo "  make format            - Formatar código (black)"
	@echo "  make clean             - Limpar arquivos temporários"
	@echo ""

# Testes
test:
	pytest tests/ -v

test-unit:
	pytest tests/ -v -m unit

test-integration:
	pytest tests/ -v -m integration

test-llm:
	pytest tests/ -v -m llm

test-visualization:
	pytest tests/ -v -m visualization

test-all:
	pytest tests/ -v --cov=rotas_med --cov-report=html --cov-report=term-missing

test-cov:
	pytest tests/ -v --cov=rotas_med --cov-report=html
	@echo ""
	@echo "Relatório de cobertura gerado em: htmlcov/index.html"

test-fast:
	pytest tests/ -v -m "not slow"

test-slow:
	pytest tests/ -v -m slow

# Desenvolvimento
install:
	pip install -e .
	pip install pytest pytest-cov pytest-timeout

lint:
	flake8 src/ tests/ --max-line-length=100

format:
	black src/ tests/

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	rm -rf build/ dist/ .pytest_cache/ htmlcov/ .coverage
	@echo "Limpeza concluída"

# Desenvolvimento contínuo
watch:
	pytest-watch tests/ -v

# Documentação
docs:
	@echo "Gerando documentação..."
	@echo "Documentação em: docs/"

# CI/CD
ci: lint test-all
	@echo "CI/CD concluído com sucesso"

# Padrão
.DEFAULT_GOAL := help
