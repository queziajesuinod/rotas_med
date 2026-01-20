# 🚚 Sistema de Otimização de Rotas para Distribuição de Medicamentos

> **Transforme suas entregas caóticas em rotas eficientes com inteligência artificial**

![Status](https://img.shields.io/badge/status-ativo-success)
![Python](https://img.shields.io/badge/python-3.8+-blue)
![License](https://img.shields.io/badge/license-MIT-green)

---

## 📖 O que é este projeto?

Imagine que você precisa entregar medicamentos em 12 hospitais diferentes pela cidade de São Paulo. Qual é a melhor ordem para fazer essas entregas? 

Este sistema resolve exatamente esse problema! Ele usa **inteligência artificial** para calcular a rota mais eficiente, economizando tempo, dinheiro e combustível.

### 🎯 O Problema que Resolvemos

**Antes (sem otimização):**
- 🔴 Motorista vai para Zona Norte, depois Zona Sul, volta pra Zona Norte...
- 🔴 Fica horas presos no trânsito
- 🔴 Gasta muito combustível
- 🔴 Custo alto e entregas atrasadas

**Depois (com otimização):**
- ✅ Rota inteligente agrupada por região
- ✅ Menos tempo na estrada
- ✅ Economia de 30-40% em combustível
- ✅ Entregas mais rápidas e pontual

---

## 🌟 Funcionalidades Principais

### 1. **Otimização Automática de Rotas**
O sistema calcula automaticamente a melhor sequência de entregas usando algoritmos genéticos (a mesma tecnologia usada por aplicativos de transporte).

### 2. **Mapas Interativos**
Visualize suas rotas em mapas reais com:
- 📍 Pontos de entrega marcados
- 🛣️ Linhas mostrando o caminho
- 📊 Métricas em tempo real (distância, tempo, custo)

### 3. **Análise Inteligente com IA**
Uma inteligência artificial (ChatGPT) analisa suas rotas e explica:
- Por que uma rota é boa ou ruim
- Quanto dinheiro você está economizando
- Onde estão os problemas

### 4. **Comparação Visual**
Veja lado a lado:
- Rota não otimizada (jeito antigo) ❌
- Rota otimizada (jeito inteligente) ✅

---

## 🎬 Como Funciona?

### Passo 1: Você fornece os dados
```
- Onde fica seu centro de distribuição
- Lista de hospitais/clínicas para entregar
- Tipo de veículo disponível
```

### Passo 2: O sistema calcula
```
- Analisa todas as possibilidades
- Encontra a rota mais curta
- Agrupa entregas por região
```

### Passo 3: Você recebe o resultado
```
- Mapa interativo
- Lista de paradas em ordem
- Economia prevista
- Análise detalhada
```

---

## 💡 Exemplo Prático

### Cenário Real: Distribuição em São Paulo

**Dados de entrada:**
- 1 centro de distribuição (Paço da Luz)
- 12 hospitais/clínicas espalhados pela cidade
- 2 vans de entrega disponíveis

**Resultado:**

| Métrica | Rota Não Otimizada | Rota Otimizada | Economia |
|---------|-------------------|----------------|----------|
| Distância | 145 km | 98 km | **32%** ⬇️ |
| Tempo | 24h 10min | 16h 20min | **7h 50min** ⏱️ |
| Custo | R$ 725,00 | R$ 490,00 | **R$ 235,00** 💰 |

**Impacto anual:** 
- Economia de aproximadamente **R$ 58.750,00** por ano
- Redução de **~12.000 km** rodados
- Menos emissão de CO₂ 🌱

---

## 🚀 Como Usar

### Opção 1: Demonstração Rápida (Iniciantes)

```bash
# 1. Clone o projeto
git clone https://github.com/seu-usuario/medical-route-optimizer.git
cd medical-route-optimizer

# 2. Instale as dependências
pip install -r requirements.txt

# 3. Configure sua chave da OpenAI
export OPENAI_API_KEY="sua-chave-aqui"

# 4. Execute a demonstração
python demo_sao_paulo_refatorado.py

# 5. Abra o arquivo gerado
# output/comparacao_rotas_sao_paulo.html
```

### Opção 2: Usar com Seus Dados

```python
from rotas_med import RouteOptimizer, Location

# 1. Defina seus pontos de entrega
centro = Location(
    name="Jesuino Centro de Distribuição",
    latitude=-23.5505,
    longitude=-46.6361
)

hospital1 = Location(
    name="Hospital ABC",
    latitude=-23.5095,
    longitude=-46.6195
)

# 2. Crie o otimizador
optimizer = RouteOptimizer()

# 3. Calcule a melhor rota
rota_otimizada = optimizer.optimize([centro, hospital1, ...])

# 4. Visualize o resultado
rota_otimizada.show_map()
```

---

## 📊 Tecnologias Utilizadas

Este projeto usa tecnologias modernas e confiáveis:

- **Python 3.8+** - Linguagem de programação principal
- **OpenAI GPT-4** - Inteligência artificial para análises
- **Algoritmos Genéticos** - Otimização de rotas
- **Leaflet.js** - Mapas interativos
- **HTML/CSS/JavaScript** - Interface visual

---

## 📂 Estrutura do Projeto

```
medical-route-optimizer/
├── 📁 rotas_med/    # Código principal
│   ├── models.py                  # Modelos de dados
│   ├── optimizer.py               # Algoritmo de otimização
│   ├── utils.py                   # Funções auxiliares
│   └── visualizer.py              # Geração de mapas
│
├── 📁 examples/                   # Exemplos de uso
│   └── demo_sao_paulo_refatorado.py
│
├── 📁 output/                     # Resultados gerados
│   └── comparacao_rotas_sao_paulo.html
│
├── 📄 README.md                   # Este arquivo
├── 📄 requirements.txt            # Dependências
└── 📄 .env.example               # Exemplo de configuração
```

---

## ⚙️ Configuração Inicial

### 1. Obtenha uma Chave da OpenAI

1. Acesse: https://platform.openai.com/
2. Crie uma conta (gratuita para começar)
3. Vá em "API Keys"
4. Clique em "Create new secret key"
5. Copie a chave gerada

### 2. Configure o Projeto

Crie um arquivo `.env` na raiz do projeto:

```bash
OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxx
```

### 3. Instale as Dependências

```bash
pip install -r requirements.txt
```

---

## 💰 Custos

### Uso da API OpenAI

- **Modelo usado:** GPT-4o-mini
- **Custo por análise:** ~R$ 0,01 a R$ 0,05
- **Custo mensal estimado:** R$ 5 a R$ 20 (uso normal)

### Alternativas Gratuitas

Você pode usar apenas a otimização de rotas **sem** as análises de IA:
```python
optimizer = RouteOptimizer(use_ai_analysis=False)
```

---

## 🎓 Casos de Uso

Este sistema é perfeito para:

✅ **Distribuidoras de Medicamentos**
- Entregas hospitalares
- Farmácias e drogarias
- Suprimentos médicos

✅ **Empresas de Logística**
- E-commerce
- Entregas expressas
- Rotas fixas

✅ **Serviços Públicos**
- Coleta de lixo
- Manutenção urbana
- Serviços de saúde

✅ **Vendedores Externos**
- Representantes comerciais
- Técnicos de manutenção
- Visitas comerciais

---

## 📈 Benefícios Mensuráveis

### 💵 Economia Financeira
- Redução de 30-40% em custos de combustível
- Menos desgaste dos veículos
- Otimização do tempo dos motoristas

### ⏰ Eficiência Operacional
- Entregas mais rápidas
- Mais clientes atendidos por dia
- Menos horas extras

### 🌱 Sustentabilidade
- Redução de emissões de CO₂
- Menor pegada de carbono
- Contribuição ambiental

### 😊 Satisfação do Cliente
- Entregas pontuais
- Prazos confiáveis
- Melhor comunicação

---

## 🔧 Personalizações Disponíveis

### Ajuste os Parâmetros

```python
optimizer = RouteOptimizer(
    max_distance_per_route=200,      # Distância máxima por rota (km)
    vehicle_capacity=500,             # Capacidade do veículo (kg)
    max_stops_per_route=15,          # Máximo de paradas
    optimization_algorithm="genetic"  # genetic, nearest, savings
)
```

### Adicione Restrições

```python
# Janelas de tempo
hospital.set_time_window(
    start="08:00",  # Só aceita depois das 8h
    end="17:00"     # Só aceita até as 17h
)

# Prioridades
hospital.set_priority("critical")  # critical, high, normal, low
```

---

## 🆘 Solução de Problemas

### Problema: "Erro ao gerar explicação"

**Solução:**
```bash
# Verifique se sua chave OpenAI está configurada
echo $OPENAI_API_KEY

# Se não aparecer nada, configure:
export OPENAI_API_KEY="sua-chave-aqui"
```

### Problema: "Mapa não aparece"

**Solução:**
- Verifique sua conexão com a internet (mapas vêm da web)
- Abra o arquivo HTML em um navegador moderno (Chrome, Firefox, Edge)

### Problema: "Rota não otimiza bem"

**Solução:**
```python
# Aumente as iterações do algoritmo
optimizer.set_iterations(1000)  # Padrão é 500
```


## 📞 Contato

- **Desenvolvedor:** Quézia Jesuino
- **Email:** queziajesuino@gmail.com


---

## 🗺️ Roadmap

### Próximas Funcionalidades

- [ ] Suporte a múltiplos veículos simultaneamente
- [ ] Integração com Google Maps API
- [ ] Aplicativo mobile (iOS/Android)
- [ ] Dashboard em tempo real
- [ ] Exportação para Excel/PDF
- [ ] API REST para integração



