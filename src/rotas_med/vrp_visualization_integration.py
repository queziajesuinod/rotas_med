"""Integracao entre VRP Solver Avancado e Visualizacao Folium."""

import folium
from folium import plugins
import numpy as np
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass

from rotas_med.models import Location, Route
from rotas_med.utils import logger


@dataclass
class VisualizationConfig:
    """Configuracao de visualizacao."""
    center: Tuple[float, float] = (-23.5505, -46.6333)
    zoom: int = 13
    tile: str = "OpenStreetMap"
    show_locations: bool = True
    show_routes: bool = True
    show_heatmap: bool = True
    show_statistics: bool = True
    show_route_labels: bool = True
    show_delivery_numbers: bool = True


class VRPVisualizationIntegration:
    """Integracao VRP Solver + Visualizacao Folium."""
    
    # Cores para rotas
    ROUTE_COLORS = [
        '#FF0000',  # Vermelho
        '#0000FF',  # Azul
        '#00AA00',  # Verde
        '#FF8800',  # Laranja
        '#FF00FF',  # Magenta
        '#00FFFF',  # Ciano
        '#AA00FF',  # Roxo
        '#FF00AA',  # Rosa
        '#00FF88',  # Verde Claro
        '#FFFF00',  # Amarelo
    ]
    
    # Cores por prioridade
    PRIORITY_COLORS = {
        'critical': '#FF0000',    # Vermelho
        'high': '#FF8800',        # Laranja
        'normal': '#0000FF',      # Azul
        'low': '#00AA00',         # Verde
    }
    
    def __init__(self, config: VisualizationConfig = None):
        """Inicializar integracao.
        
        Args:
            config: Configuracao de visualizacao
        """
        self.config = config or VisualizationConfig()
        logger.info("VRP Visualization Integration inicializado")
    
    def create_optimized_routes_map(
        self,
        locations: List[Location],
        routes: List[Route],
        output_file: str = "optimized_routes.html",
    ) -> folium.Map:
        """Criar mapa com rotas otimizadas.
        
        Args:
            locations: Lista de localizacoes
            routes: Lista de rotas otimizadas
            output_file: Arquivo de saida
        
        Returns:
            Mapa Folium
        """
        logger.info(f"Criando mapa com {len(routes)} rotas otimizadas")
        
        # Criar mapa base
        map_obj = folium.Map(
            location=self.config.center,
            zoom_start=self.config.zoom,
            tiles=self.config.tile,
        )
        
        # Adicionar localizacoes
        if self.config.show_locations:
            self._add_locations_to_map(map_obj, locations)
        
        # Adicionar rotas
        if self.config.show_routes:
            self._add_routes_to_map(map_obj, locations, routes)
        
        # Adicionar mapa de calor
        if self.config.show_heatmap and len(routes) > 1:
            self._add_heatmap_to_map(map_obj, locations, routes)
        
        # Adicionar estatisticas
        if self.config.show_statistics:
            self._add_statistics_to_map(map_obj, routes)
        
        # Adicionar controle de camadas
        folium.LayerControl().add_to(map_obj)
        
        # Salvar mapa
        map_obj.save(output_file)
        logger.info(f"Mapa salvo em {output_file}")
        
        return map_obj
    
    def create_comparison_map(
        self,
        locations: List[Location],
        routes_before: List[Route],
        routes_after: List[Route],
        output_file: str = "comparison_routes.html",
    ) -> folium.Map:
        """Criar mapa de comparacao antes/depois.
        
        Args:
            locations: Lista de localizacoes
            routes_before: Rotas antes da otimizacao
            routes_after: Rotas apos otimizacao
            output_file: Arquivo de saida
        
        Returns:
            Mapa Folium
        """
        logger.info("Criando mapa de comparacao antes/depois")
        
        # Calcular estatisticas
        stats_before = self._calculate_route_statistics(routes_before)
        stats_after = self._calculate_route_statistics(routes_after)
        improvement = self._calculate_improvement(stats_before, stats_after)
        
        # Criar mapa com dois paineis
        map_obj = folium.Map(
            location=self.config.center,
            zoom_start=self.config.zoom,
            tiles=self.config.tile,
        )
        
        # Adicionar rotas antes (com transparencia)
        self._add_routes_to_map(
            map_obj, locations, routes_before,
            name="Rotas Antes",
            opacity=0.4,
        )
        
        # Adicionar rotas depois
        self._add_routes_to_map(
            map_obj, locations, routes_after,
            name="Rotas Depois",
            opacity=0.8,
        )
        
        # Adicionar localizacoes
        self._add_locations_to_map(map_obj, locations)
        
        # Adicionar tabela de comparacao
        self._add_comparison_table_to_map(map_obj, stats_before, stats_after, improvement)
        
        # Adicionar controle de camadas
        folium.LayerControl().add_to(map_obj)
        
        # Salvar mapa
        map_obj.save(output_file)
        logger.info(f"Mapa de comparacao salvo em {output_file}")
        
        return map_obj
    
    def create_detailed_routes_map(
        self,
        locations: List[Location],
        routes: List[Route],
        output_file: str = "detailed_routes.html",
    ) -> folium.Map:
        """Criar mapa detalhado com informacoes de cada rota.
        
        Args:
            locations: Lista de localizacoes
            routes: Lista de rotas
            output_file: Arquivo de saida
        
        Returns:
            Mapa Folium
        """
        logger.info(f"Criando mapa detalhado com {len(routes)} rotas")
        
        # Criar mapa base
        map_obj = folium.Map(
            location=self.config.center,
            zoom_start=self.config.zoom,
            tiles=self.config.tile,
        )
        
        # Adicionar cada rota com detalhes
        for route_idx, route in enumerate(routes):
            color = self.ROUTE_COLORS[route_idx % len(self.ROUTE_COLORS)]
            self._add_detailed_route_to_map(map_obj, locations, route, color, route_idx)
        
        # Adicionar localizacoes
        self._add_locations_to_map(map_obj, locations)
        
        # Adicionar legenda
        self._add_legend_to_map(map_obj, routes)
        
        # Adicionar controle de camadas
        folium.LayerControl().add_to(map_obj)
        
        # Salvar mapa
        map_obj.save(output_file)
        logger.info(f"Mapa detalhado salvo em {output_file}")
        
        return map_obj
    
    def _add_locations_to_map(
        self,
        map_obj: folium.Map,
        locations: List[Location],
    ) -> None:
        """Adicionar marcadores de localizacoes ao mapa."""
        for location in locations:
            color = self.PRIORITY_COLORS.get(location.priority, '#0000FF')
            
            # Criar popup com informacoes
            popup_text = f"""
            <b>{location.name}</b><br>
            ID: {location.id}<br>
            Prioridade: {location.priority}<br>
            Lat: {location.latitude:.4f}<br>
            Lon: {location.longitude:.4f}
            """
            
            folium.CircleMarker(
                location=[location.latitude, location.longitude],
                radius=8,
                popup=folium.Popup(popup_text, max_width=250),
                color=color,
                fill=True,
                fillColor=color,
                fillOpacity=0.7,
                weight=2,
            ).add_to(map_obj)
    
    def _add_routes_to_map(
        self,
        map_obj: folium.Map,
        locations: List[Location],
        routes: List[Route],
        name: str = "Rotas",
        opacity: float = 0.8,
    ) -> None:
        """Adicionar linhas de rotas ao mapa."""
        feature_group = folium.FeatureGroup(name=name)
        
        for route_idx, route in enumerate(routes):
            color = self.ROUTE_COLORS[route_idx % len(self.ROUTE_COLORS)]
            
            # Obter coordenadas da rota
            coordinates = self._get_route_coordinates(locations, route)
            
            if len(coordinates) < 2:
                continue
            
            # Adicionar linha da rota
            folium.PolyLine(
                coordinates,
                color=color,
                weight=3,
                opacity=opacity,
                popup=f"Rota {route.id}",
            ).add_to(feature_group)
            
            # Adicionar numeros de sequencia
            if self.config.show_delivery_numbers:
                for seq_idx, coord in enumerate(coordinates):
                    folium.CircleMarker(
                        location=coord,
                        radius=5,
                        popup=f"Parada {seq_idx + 1}",
                        color=color,
                        fill=True,
                        fillColor='white',
                        fillOpacity=0.8,
                        weight=2,
                    ).add_to(feature_group)
                    
                    # Adicionar numero
                    folium.Marker(
                        location=coord,
                        icon=folium.DivIcon(
                            html=f"""
                            <div style="font-size: 12px; color: {color}; 
                                     font-weight: bold; text-align: center;">
                                {seq_idx + 1}
                            </div>
                            """
                        ),
                    ).add_to(feature_group)
        
        feature_group.add_to(map_obj)
    
    def _add_detailed_route_to_map(
        self,
        map_obj: folium.Map,
        locations: List[Location],
        route: Route,
        color: str,
        route_idx: int,
    ) -> None:
        """Adicionar rota detalhada ao mapa."""
        feature_group = folium.FeatureGroup(name=f"Rota {route.id}")
        
        # Obter coordenadas
        coordinates = self._get_route_coordinates(locations, route)
        
        if len(coordinates) < 2:
            return
        
        # Adicionar linha
        folium.PolyLine(
            coordinates,
            color=color,
            weight=3,
            opacity=0.8,
        ).add_to(feature_group)
        
        # Adicionar paradas com popups detalhados
        for seq_idx, (location_id, coord) in enumerate(zip(route.location_ids, coordinates)):
            location = next((loc for loc in locations if loc.id == location_id), None)
            
            if location:
                popup_text = f"""
                <b>Parada {seq_idx + 1}</b><br>
                Local: {location.name}<br>
                ID: {location.id}<br>
                Prioridade: {location.priority}
                """
                
                folium.CircleMarker(
                    location=coord,
                    radius=6,
                    popup=folium.Popup(popup_text, max_width=250),
                    color=color,
                    fill=True,
                    fillColor=color,
                    fillOpacity=0.7,
                    weight=2,
                ).add_to(feature_group)
        
        # Adicionar informacoes da rota
        route_info = f"""
        <b>Rota {route.id}</b><br>
        Distancia: {route.total_distance:.2f} km<br>
        Tempo: {route.total_time:.0f} min<br>
        Entregas: {route.get_number_of_deliveries()}<br>
        Peso: {route.total_weight:.1f} kg<br>
        Volume: {route.total_volume:.1f} L
        """
        
        # Adicionar marcador no inicio da rota
        if coordinates:
            folium.Marker(
                location=coordinates[0],
                popup=folium.Popup(route_info, max_width=250),
                icon=folium.Icon(color=self._get_icon_color(color), icon='info-sign'),
            ).add_to(feature_group)
        
        feature_group.add_to(map_obj)
    
    def _add_heatmap_to_map(
        self,
        map_obj: folium.Map,
        locations: List[Location],
        routes: List[Route],
    ) -> None:
        """Adicionar mapa de calor ao mapa."""
        # Preparar dados para mapa de calor
        heatmap_data = []
        
        for location in locations:
            # Contar quantas vezes a localizacao aparece
            count = sum(1 for route in routes if location.id in route.location_ids)
            if count > 0:
                heatmap_data.append([location.latitude, location.longitude, count])
        
        if heatmap_data:
            plugins.HeatMap(
                heatmap_data,
                name="Mapa de Calor",
                radius=20,
                blur=15,
                max_zoom=1,
            ).add_to(map_obj)
    
    def _add_statistics_to_map(
        self,
        map_obj: folium.Map,
        routes: List[Route],
    ) -> None:
        """Adicionar estatisticas ao mapa."""
        stats = self._calculate_route_statistics(routes)
        
        # Criar HTML com estatisticas
        html = f"""
        <div style="position: fixed; 
                    bottom: 50px; right: 50px; width: 250px; 
                    background-color: white; border:2px solid grey; 
                    z-index:9999; font-size:14px; padding: 10px;
                    border-radius: 5px; box-shadow: 2px 2px 6px rgba(0,0,0,0.3);">
            <b>Estatisticas das Rotas</b><br>
            <hr style="margin: 5px 0;">
            Total de Rotas: {stats['num_routes']}<br>
            Total de Entregas: {stats['total_deliveries']}<br>
            Distancia Total: {stats['total_distance']:.2f} km<br>
            Tempo Total: {stats['total_time']:.0f} min<br>
            Eficiencia: {stats['efficiency']:.2f} entregas/km<br>
            Peso Total: {stats['total_weight']:.1f} kg<br>
            Volume Total: {stats['total_volume']:.1f} L
        </div>
        """
        
        map_obj.get_root().html.add_child(folium.Element(html))
    
    def _add_comparison_table_to_map(
        self,
        map_obj: folium.Map,
        stats_before: Dict,
        stats_after: Dict,
        improvement: Dict,
    ) -> None:
        """Adicionar tabela de comparacao ao mapa."""
        html = f"""
        <div style="position: fixed; 
                    bottom: 50px; right: 50px; width: 350px; 
                    background-color: white; border:2px solid grey; 
                    z-index:9999; font-size:12px; padding: 10px;
                    border-radius: 5px; box-shadow: 2px 2px 6px rgba(0,0,0,0.3);
                    font-family: monospace;">
            <b>Comparacao Antes/Depois</b><br>
            <hr style="margin: 5px 0;">
            <table style="width: 100%; border-collapse: collapse;">
                <tr style="background-color: #f0f0f0;">
                    <th style="border: 1px solid #ddd; padding: 5px;">Metrica</th>
                    <th style="border: 1px solid #ddd; padding: 5px;">Antes</th>
                    <th style="border: 1px solid #ddd; padding: 5px;">Depois</th>
                    <th style="border: 1px solid #ddd; padding: 5px;">Melhoria</th>
                </tr>
                <tr>
                    <td style="border: 1px solid #ddd; padding: 5px;"><b>Distancia</b></td>
                    <td style="border: 1px solid #ddd; padding: 5px;">{stats_before['total_distance']:.2f} km</td>
                    <td style="border: 1px solid #ddd; padding: 5px;">{stats_after['total_distance']:.2f} km</td>
                    <td style="border: 1px solid #ddd; padding: 5px; color: green;"><b>{improvement['distance_pct']:.1f}%</b></td>
                </tr>
                <tr style="background-color: #f9f9f9;">
                    <td style="border: 1px solid #ddd; padding: 5px;"><b>Tempo</b></td>
                    <td style="border: 1px solid #ddd; padding: 5px;">{stats_before['total_time']:.0f} min</td>
                    <td style="border: 1px solid #ddd; padding: 5px;">{stats_after['total_time']:.0f} min</td>
                    <td style="border: 1px solid #ddd; padding: 5px; color: green;"><b>{improvement['time_pct']:.1f}%</b></td>
                </tr>
                <tr>
                    <td style="border: 1px solid #ddd; padding: 5px;"><b>Eficiencia</b></td>
                    <td style="border: 1px solid #ddd; padding: 5px;">{stats_before['efficiency']:.2f}</td>
                    <td style="border: 1px solid #ddd; padding: 5px;">{stats_after['efficiency']:.2f}</td>
                    <td style="border: 1px solid #ddd; padding: 5px; color: green;"><b>{improvement['efficiency_pct']:.1f}%</b></td>
                </tr>
            </table>
        </div>
        """
        
        map_obj.get_root().html.add_child(folium.Element(html))
    
    def _add_legend_to_map(
        self,
        map_obj: folium.Map,
        routes: List[Route],
    ) -> None:
        """Adicionar legenda ao mapa."""
        html = f"""
        <div style="position: fixed; 
                    top: 10px; right: 10px; width: 200px; 
                    background-color: white; border:2px solid grey; 
                    z-index:9999; font-size:12px; padding: 10px;
                    border-radius: 5px; box-shadow: 2px 2px 6px rgba(0,0,0,0.3);">
            <b>Legenda</b><br>
            <hr style="margin: 5px 0;">
        """
        
        for route_idx, route in enumerate(routes):
            color = self.ROUTE_COLORS[route_idx % len(self.ROUTE_COLORS)]
            html += f"""
            <div style="margin: 5px 0;">
                <span style="display: inline-block; width: 15px; height: 15px; 
                           background-color: {color}; border-radius: 50%;"></span>
                Rota {route.id} ({route.get_number_of_deliveries()} entregas)
            </div>
            """
        
        html += """
        <hr style="margin: 5px 0;">
        <b>Prioridades:</b><br>
        <span style="color: #FF0000;">●</span> Critica<br>
        <span style="color: #FF8800;">●</span> Alta<br>
        <span style="color: #0000FF;">●</span> Normal<br>
        <span style="color: #00AA00;">●</span> Baixa
        </div>
        """
        
        map_obj.get_root().html.add_child(folium.Element(html))
    
    def _get_route_coordinates(
        self,
        locations: List[Location],
        route: Route,
    ) -> List[Tuple[float, float]]:
        """Obter coordenadas de uma rota."""
        coordinates = []
        
        for location_id in route.location_ids:
            location = next((loc for loc in locations if loc.id == location_id), None)
            if location:
                coordinates.append((location.latitude, location.longitude))
        
        # Fechar o loop (retornar ao ponto de partida)
        if coordinates:
            coordinates.append(coordinates[0])
        
        return coordinates
    
    def _calculate_route_statistics(self, routes: List[Route]) -> Dict:
        """Calcular estatisticas das rotas."""
        total_distance = sum(route.total_distance for route in routes)
        total_time = sum(route.total_time for route in routes)
        total_deliveries = sum(route.get_number_of_deliveries() for route in routes)
        total_weight = sum(route.total_weight for route in routes)
        total_volume = sum(route.total_volume for route in routes)
        
        efficiency = total_deliveries / total_distance if total_distance > 0 else 0
        
        return {
            'num_routes': len(routes),
            'total_distance': total_distance,
            'total_time': total_time,
            'total_deliveries': total_deliveries,
            'total_weight': total_weight,
            'total_volume': total_volume,
            'efficiency': efficiency,
        }
    
    def _calculate_improvement(
        self,
        stats_before: Dict,
        stats_after: Dict,
    ) -> Dict:
        """Calcular melhoria entre antes e depois."""
        distance_improvement = stats_before['total_distance'] - stats_after['total_distance']
        distance_pct = (distance_improvement / stats_before['total_distance'] * 100) if stats_before['total_distance'] > 0 else 0
        
        time_improvement = stats_before['total_time'] - stats_after['total_time']
        time_pct = (time_improvement / stats_before['total_time'] * 100) if stats_before['total_time'] > 0 else 0
        
        efficiency_improvement = stats_after['efficiency'] - stats_before['efficiency']
        efficiency_pct = (efficiency_improvement / stats_before['efficiency'] * 100) if stats_before['efficiency'] > 0 else 0
        
        return {
            'distance_km': distance_improvement,
            'distance_pct': distance_pct,
            'time_min': time_improvement,
            'time_pct': time_pct,
            'efficiency_pct': efficiency_pct,
        }
    
    def _get_icon_color(self, hex_color: str) -> str:
        """Converter cor hex para nome de cor Folium."""
        color_map = {
            '#FF0000': 'red',
            '#0000FF': 'blue',
            '#00AA00': 'green',
            '#FF8800': 'orange',
            '#FF00FF': 'purple',
            '#00FFFF': 'darkblue',
            '#AA00FF': 'darkpurple',
            '#FF00AA': 'pink',
            '#00FF88': 'darkgreen',
            '#FFFF00': 'yellow',
        }
        return color_map.get(hex_color, 'blue')
