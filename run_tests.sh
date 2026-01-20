#!/bin/bash

# Script para executar testes automatizados

set -e

echo "=================================================="
echo "RotasMed - Suite de Testes"
echo "=================================================="
echo ""

# Cores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Função para imprimir títulos
print_title() {
    echo -e "${YELLOW}$1${NC}"
    echo "=================================================="
}

# Função para imprimir sucesso
print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

# Função para imprimir erro
print_error() {
    echo -e "${RED}✗ $1${NC}"
}

# Verificar se pytest está instalado
if ! command -v pytest &> /dev/null; then
    print_error "pytest não está instalado"
    echo "Instale com: pip install pytest pytest-cov pytest-timeout"
    exit 1
fi

print_success "pytest encontrado"
echo ""

# Opções de teste
VERBOSE="-v"
COVERAGE="--cov=rotas_med --cov-report=html --cov-report=term-missing"
MARKERS=""
SPECIFIC_TEST=""

# Processar argumentos
while [[ $# -gt 0 ]]; do
    case $1 in
        --unit)
            MARKERS="-m unit"
            shift
            ;;
        --integration)
            MARKERS="-m integration"
            shift
            ;;
        --llm)
            MARKERS="-m llm"
            shift
            ;;
        --visualization)
            MARKERS="-m visualization"
            shift
            ;;
        --performance)
            MARKERS="-m performance"
            shift
            ;;
        --no-cov)
            COVERAGE=""
            shift
            ;;
        --quiet)
            VERBOSE=""
            shift
            ;;
        --test)
            SPECIFIC_TEST="$2"
            shift 2
            ;;
        --help)
            echo "Uso: ./run_tests.sh [opções]"
            echo ""
            echo "Opções:"
            echo "  --unit              Executar apenas testes unitários"
            echo "  --integration       Executar apenas testes de integração"
            echo "  --llm               Executar apenas testes de LLM"
            echo "  --visualization     Executar apenas testes de visualização"
            echo "  --performance       Executar apenas testes de performance"
            echo "  --no-cov            Não gerar relatório de cobertura"
            echo "  --quiet             Modo silencioso"
            echo "  --test <arquivo>    Executar teste específico"
            echo "  --help              Mostrar esta ajuda"
            exit 0
            ;;
        *)
            print_error "Opção desconhecida: $1"
            exit 1
            ;;
    esac
done

# Executar testes
print_title "1. Executando Testes"
echo ""

if [ -z "$SPECIFIC_TEST" ]; then
    pytest tests/ $VERBOSE $MARKERS $COVERAGE
else
    pytest "$SPECIFIC_TEST" $VERBOSE $MARKERS $COVERAGE
fi

TEST_RESULT=$?

echo ""
print_title "2. Resumo dos Testes"
echo ""

if [ $TEST_RESULT -eq 0 ]; then
    print_success "Todos os testes passaram!"
else
    print_error "Alguns testes falharam"
fi

echo ""

# Verificar se cobertura foi gerada
if [ -d "htmlcov" ]; then
    print_title "3. Relatório de Cobertura"
    echo ""
    print_success "Relatório de cobertura gerado em: htmlcov/index.html"
    echo "Abra em um navegador para visualizar"
fi

echo ""
print_title "Testes Concluídos"
echo ""

exit $TEST_RESULT
