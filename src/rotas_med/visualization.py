"""Modulo de visualizacao de rotas usando Folium."""

from typing import List, Optional, Tuple, Dict
import folium
from folium import plugins
import json
from pathlib import Path

from rotas_med.models import Location, Route
from rotas_med.utils import logger, DistanceCalculator
from rotas_med.config import MAP_CENTER, MAP_ZOOM, MAP_TILE


class MapVisualizer:
    """Visualiza rotas em mapas interativos usando Folium."""
    
    # Cores para diferentes prioridades
    PRIORITY_COLORS = {
        "critical": "#FF0000",
        "high": "#FF6600",
        "normal": "#0066CC",
        "low": "#00CC00",
    }
    
    # Cores para diferentes rotas
    ROUTE_COLORS = [
        "#FF0000",  # Vermelho
        "#0000FF",  # Azul
        "#00AA00",  # Verde
        "#FFAA00",  # Laranja
        "#FF00FF",  # Magenta
        "#00FFFF",  # Ciano
        "#FF6600",  # Laranja escuro
        "#6600FF",  # Roxo
        "#FF0066",  # Rosa
        "#00FF99",  # Verde claro
    ]
    
    def __init__(
        self,
        center: Optional[List[float]] = None,
        zoom: int = MAP_ZOOM,
        tile: str = MAP_TILE,
    ):
        """Inicializar visualizador de mapas.
        
        Args:
            center: Centro do mapa [latitude, longitude]
            zoom: Nivel de zoom
            tile: Tipo de mapa (OpenStreetMap, CartoDB, etc)
        """
        self.center = center or MAP_CENTER
        self.zoom = zoom
        self.tile = tile
        logger.info(f"MapVisualizer inicializado com centro {self.center}")
    
    def create_map(
        self,
        locations: List[Location],
        routes: List[Route],
        show_locations: bool = True,
        show_routes: bool = True,
        show_heatmap: bool = False,
    ) -> folium.Map:
        """Criar mapa com rotas.
        
        Args:
            locations: Lista de localizacoes
            routes: Lista de rotas
            show_locations: Mostrar marcadores de localizacao
            show_routes: Mostrar linhas de rota
            show_heatmap: Mostrar mapa de calor
        
        Returns:
            Objeto folium.Map
        """
        # Criar mapa base
        map_obj = folium.Map(
            location=self.center,
            zoom_start=self.zoom,
            tiles=self.tile,
        )
        
        # Adicionar localizacoes
        if show_locations:
            self._add_locations(map_obj, locations)
        
        # Adicionar rotas
        if show_routes:
            self._add_routes(map_obj, locations, routes)
        
        # Adicionar mapa de calor
        if show_heatmap and routes:
            self._add_heatmap(map_obj, locations, routes)
        
        # Adicionar controle de camadas
        folium.LayerControl().add_to(map_obj)
        
        logger.info("Mapa criado com sucesso")
        return map_obj
    
    def _add_locations(self, map_obj: folium.Map, locations: List[Location]):
        """Adicionar marcadores de localizacao ao mapa."""
        location_group = folium.FeatureGroup(name="Localizacoes")
        
        for location in locations:
            color = self.PRIORITY_COLORS.get(location.priority, "#808080")
            
            # Criar popup com informacoes
            popup_html = f"""
            <div style="font-family: Arial; width: 250px;">
                <h4 style="margin: 0 0 10px 0; color: {color};">{location.name}</h4>
                <table style="width: 100%; border-collapse: collapse;">
                    <tr>
                        <td style="padding: 5px;"><b>ID:</b></td>
                        <td style="padding: 5px;">{location.id}</td>
                    </tr>
                    <tr>
                        <td style="padding: 5px;"><b>Prioridade:</b></td>
                        <td style="padding: 5px;"><span style="color: {color};">{location.priority.upper()}</span></td>
                    </tr>
                    <tr>
                        <td style="padding: 5px;"><b>Coordenadas:</b></td>
                        <td style="padding: 5px;">{location.latitude:.4f}, {location.longitude:.4f}</td>
                    </tr>
                    {f'<tr><td style="padding: 5px;"><b>Endereco:</b></td><td style="padding: 5px;">{location.address}</td></tr>' if location.address else ''}
                    {f'<tr><td style="padding: 5px;"><b>Telefone:</b></td><td style="padding: 5px;">{location.phone}</td></tr>' if location.phone else ''}
                </table>
            </div>
            """
            
            # Adicionar marcador
            folium.Marker(
                location=[location.latitude, location.longitude],
                popup=folium.Popup(popup_html, max_width=300),
                icon=folium.Icon(
                    color=self._get_icon_color(color),
                    icon="info-sign",
                    prefix="glyphicon"
                ),
                tooltip=location.name,
            ).add_to(location_group)
        
        location_group.add_to(map_obj)
    
    def _add_routes(self, map_obj: folium.Map, locations: List[Location], routes: List[Route]):
        """Adicionar linhas de rota ao mapa."""
        for route_idx, route in enumerate(routes):
            color = self.ROUTE_COLORS[route_idx % len(self.ROUTE_COLORS)]
            route_group = folium.FeatureGroup(name=f"Rota {route.id}")
            
            # Criar lista de coordenadas para a rota
            coordinates = []
            location_names = []
            
            for location_id in route.location_ids:
                location = next(
                    (loc for loc in locations if loc.id == location_id),
                    None,
                )
                if location:
                    coordinates.append([location.latitude, location.longitude])
                    location_names.append(location.name)
            
            # Fechar a rota (retornar ao ponto de partida)
            if coordinates:
                coordinates.append(coordinates[0])
                
                # Adicionar linha da rota
                folium.PolyLine(
                    coordinates,
                    color=color,
                    weight=3,
                    opacity=0.8,
                    popup=f"Rota {route.id}",
                ).add_to(route_group)
                
                # Adicionar numeros de sequencia
                for idx, coord in enumerate(coordinates[:-1]):
                    # Criar popup com informacoes da parada
                    popup_html = f"""
                    <div style="font-family: Arial; width: 200px;">
                        <h4 style="margin: 0 0 10px 0;">Parada {idx + 1}</h4>
                        <table style="width: 100%; border-collapse: collapse;">
                            <tr>
                                <td style="padding: 5px;"><b>Local:</b></td>
                                <td style="padding: 5px;">{location_names[idx]}</td>
                            </tr>
                            <tr>
                                <td style="padding: 5px;"><b>Rota:</b></td>
                                <td style="padding: 5px;">{route.id}</td>
                            </tr>
                            <tr>
                                <td style="padding: 5px;"><b>Sequencia:</b></td>
                                <td style="padding: 5px;">{idx + 1} de {len(coordinates) - 1}</td>
                            </tr>
                        </table>
                    </div>
                    """
                    
                    folium.CircleMarker(
                        location=coord,
                        radius=12,
                        popup=folium.Popup(popup_html, max_width=250),
                        color=color,
                        fill=True,
                        fillColor=color,
                        fillOpacity=0.8,
                        weight=2,
                        tooltip=f"Parada {idx + 1}",
                    ).add_to(route_group)
                    
                    # Adicionar numero de sequencia
                    folium.Marker(
                        location=coord,
                        icon=folium.DivIcon(
                            html=f"""
                            <div style="
                                font-size: 14px;
                                font-weight: bold;
                                color: white;
                                text-align: center;
                                width: 24px;
                                height: 24px;
                                background-color: {color};
                                border-radius: 50%;
                                display: flex;
                                align-items: center;
                                justify-content: center;
                                border: 2px solid white;
                            ">{idx + 1}</div>
                            """
                        ),
                    ).add_to(route_group)
            
            # Adicionar informacoes da rota
            route_info = f"""
            <div style="font-family: Arial; width: 250px;">
                <h4 style="margin: 0 0 10px 0; color: {color};">Rota {route.id}</h4>
                <table style="width: 100%; border-collapse: collapse;">
                    <tr>
                        <td style="padding: 5px;"><b>Distancia:</b></td>
                        <td style="padding: 5px; text-align: right;">{route.total_distance:.2f} km</td>
                    </tr>
                    <tr>
                        <td style="padding: 5px;"><b>Tempo:</b></td>
                        <td style="padding: 5px; text-align: right;">{route.total_time:.0f} min</td>
                    </tr>
                    <tr>
                        <td style="padding: 5px;"><b>Entregas:</b></td>
                        <td style="padding: 5px; text-align: right;">{route.get_number_of_deliveries()}</td>
                    </tr>
                    <tr>
                        <td style="padding: 5px;"><b>Peso:</b></td>
                        <td style="padding: 5px; text-align: right;">{route.total_weight:.1f} kg</td>
                    </tr>
                    <tr>
                        <td style="padding: 5px;"><b>Volume:</b></td>
                        <td style="padding: 5px; text-align: right;">{route.total_volume:.1f} L</td>
                    </tr>
                    <tr>
                        <td style="padding: 5px;"><b>Eficiencia:</b></td>
                        <td style="padding: 5px; text-align: right;">{route.get_efficiency_ratio():.2f}</td>
                    </tr>
                </table>
            </div>
            """
            
            # Adicionar um marcador no inicio da rota com as informacoes
            if coordinates:
                folium.Marker(
                    location=coordinates[0],
                    icon=folium.Icon(color="gray", icon="info-sign", prefix="glyphicon"),
                    popup=folium.Popup(route_info, max_width=300),
                    tooltip=f"Rota {route.id} - Info",
                ).add_to(route_group)
            
            route_group.add_to(map_obj)
    
    def _add_heatmap(self, map_obj: folium.Map, locations: List[Location], routes: List[Route]):
        """Adicionar mapa de calor ao mapa."""
        heat_data = []
        
        for route in routes:
            for location_id in route.location_ids:
                location = next(
                    (loc for loc in locations if loc.id == location_id),
                    None,
                )
                if location:
                    # Usar a eficiencia da rota como intensidade
                    intensity = route.get_efficiency_ratio()
                    heat_data.append([location.latitude, location.longitude, intensity])
        
        if heat_data:
            plugins.HeatMap(heat_data, name="Mapa de Calor").add_to(map_obj)
    
    def save_map(
        self,
        map_obj: folium.Map,
        filename: str = "routes_map.html",
    ) -> str:
        """Salvar mapa em arquivo HTML.
        
        Args:
            map_obj: Objeto do mapa
            filename: Nome do arquivo
        
        Returns:
            Caminho do arquivo salvo
        """
        Path(filename).parent.mkdir(parents=True, exist_ok=True)
        map_obj.save(filename)
        logger.info(f"Mapa salvo em {filename}")
        return filename
    
    def create_comparison_map(
        self,
        locations: List[Location],
        routes_before: List[Route],
        routes_after: List[Route],
    ) -> Tuple[folium.Map, folium.Map]:
        """Criar mapas de comparacao antes/depois.
        
        Args:
            locations: Lista de localizacoes
            routes_before: Rotas antes da otimizacao
            routes_after: Rotas apos otimizacao
        
        Returns:
            Tupla com dois mapas
        """
        map_before = self.create_map(locations, routes_before)
        map_after = self.create_map(locations, routes_after)
        
        return map_before, map_after
    
    def create_side_by_side_comparison(
        self,
        locations: List[Location],
        routes_before: List[Route],
        routes_after: List[Route],
        filename: str = "comparison_map.html",
    ) -> str:
        """Criar mapa de comparacao lado a lado.
        
        Args:
            locations: Lista de localizacoes
            routes_before: Rotas antes
            routes_after: Rotas apos
            filename: Nome do arquivo
        
        Returns:
            Caminho do arquivo salvo
        """
        # Calcular estatisticas
        stats_before = self._calculate_stats(routes_before)
        stats_after = self._calculate_stats(routes_after)
        
        # Criar HTML com dois mapas lado a lado
        map_before = self.create_map(locations, routes_before)
        map_after = self.create_map(locations, routes_after)
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Comparacao de Rotas - Antes vs Depois</title>
            <meta charset="utf-8" />
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/leaflet.min.css" />
            <style>
                * {{
                    margin: 0;
                    padding: 0;
                    box-sizing: border-box;
                }}
                body {{
                    font-family: Arial, sans-serif;
                    background-color: #f5f5f5;
                }}
                .container {{
                    max-width: 1400px;
                    margin: 0 auto;
                    padding: 20px;
                }}
                h1 {{
                    text-align: center;
                    color: #333;
                    margin-bottom: 30px;
                    font-size: 28px;
                }}
                .comparison {{
                    display: grid;
                    grid-template-columns: 1fr 1fr;
                    gap: 20px;
                    margin-bottom: 30px;
                }}
                .map-container {{
                    background: white;
                    border-radius: 8px;
                    overflow: hidden;
                    box-shadow: 0 2px 8px rgba(0,0,0,0.1);
                }}
                .map-title {{
                    background-color: #2c3e50;
                    color: white;
                    padding: 15px;
                    font-size: 18px;
                    font-weight: bold;
                }}
                .map {{
                    width: 100%;
                    height: 500px;
                }}
                .stats {{
                    display: grid;
                    grid-template-columns: 1fr 1fr;
                    gap: 20px;
                    margin-top: 30px;
                }}
                .stat-card {{
                    background: white;
                    border-radius: 8px;
                    padding: 20px;
                    box-shadow: 0 2px 8px rgba(0,0,0,0.1);
                }}
                .stat-card h3 {{
                    color: #2c3e50;
                    margin-bottom: 15px;
                    font-size: 16px;
                    border-bottom: 2px solid #3498db;
                    padding-bottom: 10px;
                }}
                .stat-row {{
                    display: flex;
                    justify-content: space-between;
                    padding: 10px 0;
                    border-bottom: 1px solid #ecf0f1;
                }}
                .stat-row:last-child {{
                    border-bottom: none;
                }}
                .stat-label {{
                    font-weight: bold;
                    color: #555;
                }}
                .stat-value {{
                    color: #2c3e50;
                    font-weight: bold;
                }}
                .improvement {{
                    color: #27ae60;
                    font-weight: bold;
                }}
                .summary {{
                    background: white;
                    border-radius: 8px;
                    padding: 20px;
                    box-shadow: 0 2px 8px rgba(0,0,0,0.1);
                    margin-top: 30px;
                }}
                .summary h2 {{
                    color: #2c3e50;
                    margin-bottom: 15px;
                }}
                .summary-row {{
                    display: flex;
                    justify-content: space-between;
                    padding: 10px 0;
                    font-size: 16px;
                }}
                .summary-row .label {{
                    font-weight: bold;
                }}
                .summary-row .value {{
                    color: #27ae60;
                    font-weight: bold;
                }}
                @media (max-width: 1024px) {{
                    .comparison {{
                        grid-template-columns: 1fr;
                    }}
                    .stats {{
                        grid-template-columns: 1fr;
                    }}
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1>Comparacao de Rotas - Antes vs Depois da Otimizacao</h1>
                
                <div class="comparison">
                    <div class="map-container">
                        <div class="map-title">ANTES DA OTIMIZACAO</div>
                        <div class="map" id="map-before"></div>
                    </div>
                    <div class="map-container">
                        <div class="map-title">APOS OTIMIZACAO</div>
                        <div class="map" id="map-after"></div>
                    </div>
                </div>
                
                <div class="stats">
                    <div class="stat-card">
                        <h3>Estatisticas - Antes</h3>
                        <div class="stat-row">
                            <span class="stat-label">Rotas:</span>
                            <span class="stat-value">{stats_before['num_routes']}</span>
                        </div>
                        <div class="stat-row">
                            <span class="stat-label">Distancia Total:</span>
                            <span class="stat-value">{stats_before['total_distance']:.2f} km</span>
                        </div>
                        <div class="stat-row">
                            <span class="stat-label">Tempo Total:</span>
                            <span class="stat-value">{stats_before['total_time']:.0f} min</span>
                        </div>
                        <div class="stat-row">
                            <span class="stat-label">Entregas:</span>
                            <span class="stat-value">{stats_before['total_deliveries']}</span>
                        </div>
                        <div class="stat-row">
                            <span class="stat-label">Eficiencia:</span>
                            <span class="stat-value">{stats_before['efficiency']:.2f}</span>
                        </div>
                    </div>
                    
                    <div class="stat-card">
                        <h3>Estatisticas - Depois</h3>
                        <div class="stat-row">
                            <span class="stat-label">Rotas:</span>
                            <span class="stat-value">{stats_after['num_routes']}</span>
                        </div>
                        <div class="stat-row">
                            <span class="stat-label">Distancia Total:</span>
                            <span class="stat-value">{stats_after['total_distance']:.2f} km</span>
                        </div>
                        <div class="stat-row">
                            <span class="stat-label">Tempo Total:</span>
                            <span class="stat-value">{stats_after['total_time']:.0f} min</span>
                        </div>
                        <div class="stat-row">
                            <span class="stat-label">Entregas:</span>
                            <span class="stat-value">{stats_after['total_deliveries']}</span>
                        </div>
                        <div class="stat-row">
                            <span class="stat-label">Eficiencia:</span>
                            <span class="stat-value">{stats_after['efficiency']:.2f}</span>
                        </div>
                    </div>
                </div>
                
                <div class="summary">
                    <h2>Resumo de Melhorias</h2>
                    <div class="summary-row">
                        <span class="label">Reducao de Distancia:</span>
                        <span class="value">{stats_before['total_distance'] - stats_after['total_distance']:.2f} km ({((stats_before['total_distance'] - stats_after['total_distance']) / stats_before['total_distance'] * 100):.1f}%)</span>
                    </div>
                    <div class="summary-row">
                        <span class="label">Reducao de Tempo:</span>
                        <span class="value">{stats_before['total_time'] - stats_after['total_time']:.0f} min ({((stats_before['total_time'] - stats_after['total_time']) / stats_before['total_time'] * 100):.1f}%)</span>
                    </div>
                    <div class="summary-row">
                        <span class="label">Melhoria de Eficiencia:</span>
                        <span class="value">{((stats_after['efficiency'] - stats_before['efficiency']) / stats_before['efficiency'] * 100):.1f}%</span>
                    </div>
                </div>
            </div>
            
            <script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.7.1/leaflet.min.js"></script>
            <script>
                // Inserir mapas
                document.getElementById('map-before').innerHTML = `{map_before._repr_html_()}`;
                document.getElementById('map-after').innerHTML = `{map_after._repr_html_()}`;
            </script>
        </body>
        </html>
        """
        
        Path(filename).parent.mkdir(parents=True, exist_ok=True)
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(html)
        
        logger.info(f"Mapa de comparacao salvo em {filename}")
        return filename
    
    def _calculate_stats(self, routes: List[Route]) -> Dict:
        """Calcular estatisticas das rotas."""
        total_distance = sum(route.total_distance for route in routes)
        total_time = sum(route.total_time for route in routes)
        total_deliveries = sum(route.get_number_of_deliveries() for route in routes)
        
        return {
            "num_routes": len(routes),
            "total_distance": total_distance,
            "total_time": total_time,
            "total_deliveries": total_deliveries,
            "efficiency": total_deliveries / total_distance if total_distance > 0 else 0,
        }
    
    @staticmethod
    def _get_icon_color(hex_color: str) -> str:
        """Converter cor hex para cor de icone Folium."""
        color_map = {
            "#FF0000": "red",
            "#FF6600": "orange",
            "#0066CC": "blue",
            "#00CC00": "green",
            "#808080": "gray",
        }
        return color_map.get(hex_color, "blue")
