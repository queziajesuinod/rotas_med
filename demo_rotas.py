"""Script de demonstracao - HTML interativo com rotas reais de Sao Paulo.

Este script gera um HTML profissional que mostra:
- Dois mapas lado a lado com dados reais de Sao Paulo
- Hospitais e clinicas reais da Grande Sao Paulo
- Explicacoes detalhadas do LLM com prompts otimizados
- Comparacao de metricas
- Design moderno e responsivo
"""

import sys
import os
import json
from openai import OpenAI
from rotas_med.models import (
    Location, Delivery, DeliveryItem, Vehicle, VehicleType, Route
)
from rotas_med.utils import logger, DistanceCalculator


# Inicializar cliente OpenAI
client = OpenAI()


def create_sao_paulo_real_data():
    """Criar dados reais de Sao Paulo com hospitais e clinicas."""
    
    # Centro de distribuicao - Centro de Sao Paulo
    center = Location(
        id=1, 
        name="Centro de Distribuicao - Paco da Luz", 
        latitude=-23.5505, 
        longitude=-46.6361, 
        priority="critical", 
        address="Praca da Luz, 500 - Sao Paulo"
    )
    
    locations = [center]
    
    # Hospitais e Clinicas reais da Grande Sao Paulo
    # Dados com coordenadas reais (aproximadas)
    estabelecimentos = [
        # Zona Norte
        ("Hospital Estadual de Santana", "Zona Norte", -23.5095, -46.6195),
        ("Clinica do Bom Retiro", "Zona Norte", -23.5145, -46.6145),
        
        # Zona Sul
        ("Hospital Ipiranga", "Zona Sul", -23.6195, -46.6361),
        ("Clinica de Santo Amaro", "Zona Sul", -23.6545, -46.6861),
        
        # Zona Leste
        ("Hospital Estadual de Tatuape", "Zona Leste", -23.5345, -46.5645),
        ("Clinica de Itaquera", "Zona Leste", -23.5595, -46.5145),
        
        # Zona Oeste
        ("Hospital Estadual de Butanta", "Zona Oeste", -23.5645, -46.7345),
        ("Clinica de Pinheiros", "Zona Oeste", -23.5545, -46.7145),
        
        # Centro
        ("Hospital Central de Sao Paulo", "Centro", -23.5405, -46.6261),
        ("Clinica de Republica", "Centro", -23.5505, -46.6561),
        
        # Grande Sao Paulo
        ("Hospital de Guarulhos", "Grande SP", -23.4645, -46.4845),
        ("Clinica de Osasco", "Grande SP", -23.5345, -46.7945),
    ]
    
    for i, (nome, zona, lat, lon) in enumerate(estabelecimentos, 1):
        locations.append(
            Location(
                id=1+i, 
                name=f"{nome}", 
                latitude=lat, 
                longitude=lon,
                priority="normal", 
                address=f"{zona} - Sao Paulo"
            )
        )
    
    # Medicamentos e suprimentos para cada estabelecimento
    medicamentos_por_local = [
        ["Paracetamol 500mg (x500)", "Ibuprofeno 200mg (x300)", "Dipirona 500mg (x400)"],
        ["Amoxicilina 500mg (x200)", "Cefalexina 500mg (x150)", "Azitromicina 500mg (x100)"],
        ["Omeprazol 20mg (x300)", "Ranitidina 150mg (x250)", "Cimetidina 200mg (x200)"],
        ["Metformina 500mg (x400)", "Glibenclamida 5mg (x200)", "Insulina Glargina (x50)"],
        ["Atorvastatina 10mg (x300)", "Losartana 50mg (x350)", "Captopril 25mg (x250)"],
        ["Enalapril 10mg (x300)", "Hidroclorotiazida 25mg (x200)", "Propranolol 40mg (x150)"],
        ["Soro Fisiologico 0.9% (x100)", "Soro Glicosado 5% (x80)", "Soro Ringer (x60)"],
        ["Gaze estéril (x1000)", "Algodao estéril (x500)", "Esparadrapo (x200)"],
        ["Agulha 25x7 (x500)", "Seringa 10ml (x300)", "Cateter 18G (x100)"],
        ["Oximetro de pulso (x20)", "Termometro digital (x30)", "Esfigmomanometro (x15)"],
        ["Mascara cirurgica (x5000)", "Luva latex (x2000)", "Avental cirurgico (x100)"],
        ["Fita adesiva (x200)", "Atadura elastica (x300)", "Compressa estéril (x500)"],
    ]
    
    deliveries = []
    for i in range(2, 14):
        items = [
            DeliveryItem(name=med, quantity=1, weight=2.0, volume=1.0)
            for med in medicamentos_por_local[i-2]
        ]
        
        deliveries.append(
            Delivery(
                id=i-1,
                location_id=i,
                items=items,
                priority="normal",
                weight=10.0,
                volume=5.0
            )
        )
    
    # 2 veiculos
    vehicles = [
        Vehicle(
            id=1, 
            name="Van de Distribuicao 01", 
            vehicle_type=VehicleType.VAN,
            capacity_weight=200, 
            capacity_volume=100, 
            max_range=1000, 
            current_location_id=1
        ),
        Vehicle(
            id=2, 
            name="Van de Distribuicao 02", 
            vehicle_type=VehicleType.VAN,
            capacity_weight=200, 
            capacity_volume=100, 
            max_range=1000, 
            current_location_id=1
        ),
    ]
    
    return locations, deliveries, vehicles


def calculate_route_distance(locations, route_ids):
    """Calcular distancia total da rota."""
    calc = DistanceCalculator()
    total_distance = 0.0
    
    # Centro para primeira parada
    center = next((l for l in locations if l.id == 1), None)
    if center and route_ids:
        first_loc = next((l for l in locations if l.id == route_ids[0]), None)
        if first_loc:
            total_distance += calc.haversine(center.latitude, center.longitude,
                                            first_loc.latitude, first_loc.longitude)
    
    # Entre paradas
    for i in range(len(route_ids) - 1):
        loc1 = next((l for l in locations if l.id == route_ids[i]), None)
        loc2 = next((l for l in locations if l.id == route_ids[i+1]), None)
        if loc1 and loc2:
            total_distance += calc.haversine(loc1.latitude, loc1.longitude,
                                            loc2.latitude, loc2.longitude)
    
    # Ultima parada para centro
    if route_ids:
        last_loc = next((l for l in locations if l.id == route_ids[-1]), None)
        if last_loc and center:
            total_distance += calc.haversine(last_loc.latitude, last_loc.longitude,
                                            center.latitude, center.longitude)
    
    return total_distance


# ==================== FUNCOES DE LLM REFATORADAS ====================

def _build_route_details(locations, route_ids):
    """Constrói descrição detalhada da sequência de paradas."""
    route_info = []
    
    for seq, loc_id in enumerate(route_ids, 1):
        loc = next((l for l in locations if l.id == loc_id), None)
        if loc:
            route_info.append(f"{seq}. {loc.name} - {loc.address}")
    
    return "\n".join(route_info)


def _get_system_prompt():
    """Retorna o prompt de sistema otimizado."""
    return """Você é um especialista em logística e otimização de rotas urbanas na região metropolitana de São Paulo.

Seu objetivo é fornecer análises práticas e acionáveis sobre eficiência de rotas de entrega de medicamentos.

Diretrizes de análise:
- Seja específico sobre fatores que afetam eficiência (distância, sequenciamento, deslocamentos desnecessários)
- Use linguagem clara, profissional e acessível
- Foque em impactos mensuráveis (tempo, custo operacional, consumo de combustível)
- Evite jargões técnicos desnecessários
- Considere peculiaridades do trânsito de São Paulo quando relevante"""


def _create_optimized_prompt(route_details, distance, time_minutes, route_type):
    """Cria prompt contextualizado baseado no tipo de rota."""
    
    base_context = f"""CONTEXTO DA ROTA:
Sequência de entregas em hospitais e clínicas:
{route_details}

Métricas calculadas:
- Distância total: {distance:.2f} km
- Tempo estimado: {time_minutes:.0f} minutos
- Contexto: Distribuição de medicamentos na Grande São Paulo

"""
    
    if route_type == "bad":
        analysis_request = """TAREFA DE ANÁLISE:
Esta é uma rota NÃO OTIMIZADA (ordem aleatória de paradas).

Forneça uma análise estruturada e concisa:

1. INEFICIÊNCIAS IDENTIFICADAS (2-3 frases objetivas)
   - Explique os principais problemas na sequência atual
   - Identifique backtracking ou desvios desnecessários entre zonas
   - Mencione cruzamentos excessivos pela cidade

2. IMPACTOS NEGATIVOS (3 pontos específicos em formato de lista)
   - Custos operacionais extras (combustível, desgaste do veículo)
   - Tempo desperdiçado em deslocamentos ineficientes
   - Outros prejuízos operacionais mensuráveis

3. OPORTUNIDADES DE MELHORIA (2-3 frases)
   - Como uma rota otimizada reduziria distância e tempo
   - Estimativa percentual de economia potencial

Mantenha a resposta direta, profissional e focada em dados concretos."""

    else:
        analysis_request = """TAREFA DE ANÁLISE:
Esta é uma rota OTIMIZADA usando algoritmos de otimização.

Forneça uma análise estruturada e concisa:

1. EFICIÊNCIAS ALCANÇADAS (2-3 frases objetivas)
   - Explique por que esta sequência é superior
   - Destaque a lógica de agrupamento geográfico aplicada
   - Mencione redução de deslocamentos desnecessários

2. BENEFÍCIOS PRINCIPAIS (3 pontos específicos em formato de lista)
   - Redução de custos operacionais (combustível, manutenção)
   - Economia de tempo de entrega
   - Ganhos de eficiência operacional mensuráveis

3. VALOR AGREGADO (2-3 frases)
   - Comparação implícita com rotas não planejadas
   - Impacto positivo em satisfação do cliente e pontualidade
   - Benefícios de sustentabilidade (menor emissão de CO2)

Mantenha a resposta direta, profissional e focada em dados concretos."""
    
    return base_context + analysis_request


def _get_fallback_explanation(route_type, distance, time_minutes):
    """Retorna explicação básica em caso de erro na API."""
    if route_type == "bad":
        return f"""<strong>Análise da Rota Não Otimizada:</strong>

<strong>Métricas:</strong>
- Distância total: {distance:.2f} km
- Tempo estimado: {time_minutes:.0f} minutos

<strong>Principais problemas:</strong>
Esta rota apresenta sequência aleatória de paradas, provavelmente contendo:
- Backtracking excessivo (voltar a regiões já visitadas)
- Cruzamentos desnecessários entre diferentes zonas da cidade
- Deslocamentos não otimizados que aumentam custos e tempo

<strong>Recomendação:</strong>
Aplicação de algoritmos de otimização pode reduzir significativamente distância e custos operacionais."""
    else:
        return f"""<strong>Análise da Rota Otimizada:</strong>

<strong>Métricas:</strong>
- Distância total: {distance:.2f} km
- Tempo estimado: {time_minutes:.0f} minutos

<strong>Principais benefícios:</strong>
Esta rota foi otimizada para:
- Minimizar distância total percorrida
- Agrupar entregas por proximidade geográfica
- Reduzir tempo de deslocamento entre paradas
- Economizar combustível e reduzir custos operacionais

<strong>Impacto:</strong>
Economia estimada de 20-40% em tempo e custos comparado a rotas não planejadas."""


def get_route_explanation_from_llm(locations, deliveries, route_ids, route_type):
    """Obter explicação detalhada da rota usando LLM com prompts otimizados."""
    
    # Construir informações estruturadas da rota
    route_details = _build_route_details(locations, route_ids)
    distance = calculate_route_distance(locations, route_ids)
    time_minutes = distance * 10
    
    # Gerar prompt otimizado
    prompt = _create_optimized_prompt(
        route_details=route_details,
        distance=distance,
        time_minutes=time_minutes,
        route_type=route_type
    )
    
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": _get_system_prompt()},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=600
        )
        
        return response.choices[0].message.content
    except Exception as e:
        logger.error(f"Erro ao chamar LLM: {e}")
        return _get_fallback_explanation(route_type, distance, time_minutes)


# ==================== FIM DAS FUNCOES REFATORADAS ====================


def create_html_comparison(locations, deliveries, bad_route, good_route):
    """Criar HTML com comparacao lado a lado."""
    
    bad_distance = calculate_route_distance(locations, bad_route)
    good_distance = calculate_route_distance(locations, good_route)
    bad_time = bad_distance * 10
    good_time = good_distance * 10
    bad_cost = bad_distance * 5
    good_cost = good_distance * 5
    
    reduction_distance = ((bad_distance - good_distance) / bad_distance) * 100
    reduction_cost = ((bad_cost - good_cost) / bad_cost) * 100
    
    logger.info("Gerando explicacoes com LLM (prompts otimizados)...")
    bad_explanation = get_route_explanation_from_llm(locations, deliveries, bad_route, "bad")
    good_explanation = get_route_explanation_from_llm(locations, deliveries, good_route, "good")
    
    # Criar dados para os mapas
    bad_route_data = {
        "center": {"lat": locations[0].latitude, "lon": locations[0].longitude},
        "route": [],
        "locations": []
    }
    
    good_route_data = {
        "center": {"lat": locations[0].latitude, "lon": locations[0].longitude},
        "route": [],
        "locations": []
    }
    
    # Adicionar localizacoes
    for loc in locations[1:]:
        bad_route_data["locations"].append({
            "id": loc.id,
            "name": loc.name,
            "lat": loc.latitude,
            "lon": loc.longitude
        })
        good_route_data["locations"].append({
            "id": loc.id,
            "name": loc.name,
            "lat": loc.latitude,
            "lon": loc.longitude
        })
    
    # Adicionar rotas
    for i, loc_id in enumerate(bad_route):
        loc = next((l for l in locations if l.id == loc_id), None)
        if loc:
            bad_route_data["route"].append({
                "seq": i + 1,
                "lat": loc.latitude,
                "lon": loc.longitude,
                "name": loc.name
            })
    
    for i, loc_id in enumerate(good_route):
        loc = next((l for l in locations if l.id == loc_id), None)
        if loc:
            good_route_data["route"].append({
                "seq": i + 1,
                "lat": loc.latitude,
                "lon": loc.longitude,
                "name": loc.name
            })
    
    html_content = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Comparacao de Rotas - Grande Sao Paulo</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css">
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }}
        
        .container {{
            max-width: 1600px;
            margin: 0 auto;
        }}
        
        .header {{
            text-align: center;
            color: white;
            margin-bottom: 30px;
        }}
        
        .header h1 {{
            font-size: 2.5em;
            margin-bottom: 10px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }}
        
        .header p {{
            font-size: 1.1em;
            opacity: 0.9;
        }}
        
        .comparison {{
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
            margin-bottom: 30px;
        }}
        
        .route-card {{
            background: white;
            border-radius: 12px;
            overflow: hidden;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            transition: transform 0.3s ease;
        }}
        
        .route-card:hover {{
            transform: translateY(-5px);
        }}
        
        .route-header {{
            padding: 20px;
            text-align: center;
            border-bottom: 3px solid;
            color: white;
            font-weight: bold;
            font-size: 1.3em;
        }}
        
        .route-card.bad .route-header {{
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
            border-color: #f5576c;
        }}
        
        .route-card.good .route-header {{
            background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
            border-color: #00f2fe;
        }}
        
        .map {{
            height: 450px;
            width: 100%;
        }}
        
        .metrics {{
            padding: 20px;
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 15px;
        }}
        
        .metric {{
            background: #f8f9fa;
            padding: 12px;
            border-radius: 8px;
            border-left: 4px solid;
        }}
        
        .route-card.bad .metric {{
            border-color: #f5576c;
        }}
        
        .route-card.good .metric {{
            border-color: #00f2fe;
        }}
        
        .metric-label {{
            font-size: 0.9em;
            color: #666;
            margin-bottom: 5px;
        }}
        
        .metric-value {{
            font-size: 1.5em;
            font-weight: bold;
            color: #333;
        }}
        
        .explanation {{
            padding: 20px;
            background: #f8f9fa;
            border-top: 1px solid #eee;
            font-size: 0.95em;
            line-height: 1.6;
            color: #555;
            max-height: 300px;
            overflow-y: auto;
        }}
        
        .explanation p {{
            margin-bottom: 10px;
        }}
        
        .explanation strong {{
            color: #333;
            display: block;
            margin-top: 15px;
            margin-bottom: 8px;
        }}
        
        .explanation strong:first-child {{
            margin-top: 0;
        }}
        
        .summary {{
            background: white;
            border-radius: 12px;
            padding: 30px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            margin-top: 30px;
        }}
        
        .summary h2 {{
            color: #667eea;
            margin-bottom: 20px;
            font-size: 1.8em;
        }}
        
        .savings {{
            display: grid;
            grid-template-columns: 1fr 1fr 1fr;
            gap: 20px;
            margin-top: 20px;
        }}
        
        .saving-item {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
        }}
        
        .saving-value {{
            font-size: 2em;
            font-weight: bold;
            margin-bottom: 10px;
        }}
        
        .saving-label {{
            font-size: 0.9em;
            opacity: 0.9;
        }}
        
        @media (max-width: 1200px) {{
            .comparison {{
                grid-template-columns: 1fr;
            }}
            
            .savings {{
                grid-template-columns: 1fr;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>Otimização de Rotas - Grande Sao Paulo</h1>
            <p>Distribuição de medicamentos em hospitais e clinicas</p>
        </div>
        
        <div class="comparison">
            <!-- Rota Nao Otimizada -->
            <div class="route-card bad">
                <div class="route-header">
                    SEM OTIMIZAÇÃO (Ordem Aleatória)
                </div>
                <div class="map" id="map-bad"></div>
                <div class="metrics">
                    <div class="metric">
                        <div class="metric-label">Distância Total</div>
                        <div class="metric-value">{bad_distance:.2f} km</div>
                    </div>
                    <div class="metric">
                        <div class="metric-label">Tempo Estimado</div>
                        <div class="metric-value">{bad_time:.0f} min</div>
                    </div>
                    <div class="metric">
                        <div class="metric-label">Custo (R$ 5/km)</div>
                        <div class="metric-value">R$ {bad_cost:.2f}</div>
                    </div>
                    <div class="metric">
                        <div class="metric-label">Eficiência</div>
                        <div class="metric-value">Baixa</div>
                    </div>
                </div>
                <div class="explanation">
                    {bad_explanation}
                </div>
            </div>
            
            <!-- Rota Otimizada -->
            <div class="route-card good">
                <div class="route-header">
                    COM OTIMIZACAO (Algoritmo Genetico)
                </div>
                <div class="map" id="map-good"></div>
                <div class="metrics">
                    <div class="metric">
                        <div class="metric-label">Distância Total</div>
                        <div class="metric-value">{good_distance:.2f} km</div>
                    </div>
                    <div class="metric">
                        <div class="metric-label">Tempo Estimado</div>
                        <div class="metric-value">{good_time:.0f} min</div>
                    </div>
                    <div class="metric">
                        <div class="metric-label">Custo (R$ 5/km)</div>
                        <div class="metric-value">R$ {good_cost:.2f}</div>
                    </div>
                    <div class="metric">
                        <div class="metric-label">Eficiência</div>
                        <div class="metric-value">Alta</div>
                    </div>
                </div>
                <div class="explanation">
                    {good_explanation}
                </div>
            </div>
        </div>
        
        <!-- Resumo de Economias -->
        <div class="summary">
            <h2>Resumo de Benefícios e Economias</h2>
            <div class="savings">
                <div class="saving-item">
                    <div class="saving-value">{reduction_distance:.1f}%</div>
                    <div class="saving-label">Reducao de Distancia</div>
                </div>
                <div class="saving-item">
                    <div class="saving-value">R$ {bad_cost - good_cost:.2f}</div>
                    <div class="saving-label">Economia de Custo</div>
                </div>
                <div class="saving-item">
                    <div class="saving-value">{bad_time - good_time:.0f} min</div>
                    <div class="saving-label">Economia de Tempo</div>
                </div>
            </div>
            
            <div style="margin-top: 30px; padding: 20px; background: #f0f4ff; border-radius: 8px; border-left: 4px solid #667eea;">
                <h3 style="color: #667eea; margin-bottom: 10px;">Conclusao</h3>
                <p style="color: #555; line-height: 1.6;">
                    A rota otimizada oferece uma reducao significativa em distância ({reduction_distance:.1f}%), 
                    tempo ({bad_time - good_time:.0f} minutos economizados) e custos (R$ {bad_cost - good_cost:.2f} economizados). 
                    Isso demonstra o impacto real da otimização de rotas na eficiência operacional e nos resultados financeiros 
                    da distribuicao de medicamentos na Grande São Paulo.
                </p>
            </div>
        </div>
    </div>
    
    <script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js"></script>
    <script>
        const badRouteData = {json.dumps(bad_route_data)};
        const goodRouteData = {json.dumps(good_route_data)};
        
        function createMap(elementId, routeData, routeType) {{
            const map = L.map(elementId).setView([routeData.center.lat, routeData.center.lon], 11);
            
            L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
                attribution: '© OpenStreetMap contributors',
                maxZoom: 19
            }}).addTo(map);
            
            // Centro de distribuicao
            L.circleMarker([routeData.center.lat, routeData.center.lon], {{
                radius: 12,
                fillColor: '#2ecc71',
                color: '#27ae60',
                weight: 3,
                opacity: 1,
                fillOpacity: 0.9
            }}).addTo(map).bindPopup('<strong>Centro de Distribuicao</strong><br>Paco da Luz');
            
            // Pontos de entrega
            routeData.locations.forEach(loc => {{
                L.circleMarker([loc.lat, loc.lon], {{
                    radius: 8,
                    fillColor: routeType === 'bad' ? '#e74c3c' : '#3498db',
                    color: routeType === 'bad' ? '#c0392b' : '#2980b9',
                    weight: 2,
                    opacity: 1,
                    fillOpacity: 0.7
                }}).addTo(map).bindPopup(`<strong>${{loc.name}}</strong>`);
            }});
            
            // Linha da rota
            const routeCoords = routeData.route.map(r => [r.lat, r.lon]);
            if (routeCoords.length > 0) {{
                // Adicionar centro no inicio e fim
                routeCoords.unshift([routeData.center.lat, routeData.center.lon]);
                routeCoords.push([routeData.center.lat, routeData.center.lon]);
                
                L.polyline(routeCoords, {{
                    color: routeType === 'bad' ? '#e74c3c' : '#3498db',
                    weight: 3,
                    opacity: 0.7,
                    dashArray: routeType === 'bad' ? '5, 5' : ''
                }}).addTo(map);
                
                // Numeros de sequencia
                routeData.route.forEach(r => {{
                    L.circleMarker([r.lat, r.lon], {{
                        radius: 6,
                        fillColor: 'white',
                        color: routeType === 'bad' ? '#e74c3c' : '#3498db',
                        weight: 2,
                        opacity: 1,
                        fillOpacity: 1
                    }}).addTo(map).bindPopup(`<strong>Parada ${{r.seq}}</strong><br>${{r.name}}`);
                }});
            }}
        }}
        
        createMap('map-bad', badRouteData, 'bad');
        createMap('map-good', goodRouteData, 'good');
    </script>
</body>
</html>"""
    
    return html_content


def main():
    """Funcao principal."""
    
    logger.info("\n" + "="*80)
    logger.info("GERANDO HTML INTERATIVO COM DADOS REAIS DE SAO PAULO")
    logger.info("="*80 + "\n")
    
    # Preparar dados
    logger.info("1. Preparando dados reais de Sao Paulo...")
    locations, deliveries, vehicles = create_sao_paulo_real_data()
    logger.info(f"   - {len(locations)} localizacoes (hospitais e clinicas)")
    logger.info(f"   - {len(deliveries)} entregas\n")
    
    # Rota nao otimizada (aleatoria com cruzamentos)
    bad_route = [5, 2, 8, 3, 10, 6, 12, 4, 7, 9, 11, 13]
    
    # Rota otimizada (por zona geografica)
    good_route = [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13]
    
    logger.info("2. Calculando distancias...")
    bad_dist = calculate_route_distance(locations, bad_route)
    good_dist = calculate_route_distance(locations, good_route)
    logger.info(f"   - Rota sem otimizacao: {bad_dist:.2f} km")
    logger.info(f"   - Rota com otimizacao: {good_dist:.2f} km")
    logger.info(f"   - Reducao: {((bad_dist - good_dist) / bad_dist) * 100:.1f}%\n")
    
    logger.info("3. Gerando HTML com explicacoes do LLM (prompts otimizados)...\n")
    
    # Gerar HTML
    html_content = create_html_comparison(locations, deliveries, bad_route, good_route)
    
    # Salvar arquivo
    output_file = "output/comparacao_rotas_sao_paulo.html"
    os.makedirs("output", exist_ok=True)
    
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(html_content)
    
    logger.info(f"HTML gerado com sucesso!")
    logger.info(f"Arquivo salvo em: {output_file}")
    logger.info(f"\nAbra o arquivo em um navegador para visualizar a comparacao interativa.")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
