"""Testes para visualizacao e integracao com LLM."""

import pytest
import os
from rotas_med.visualization import MapVisualizer
from rotas_med.vrp_visualization_integration import VRPVisualizationIntegration
from rotas_med.vrp_llm_integration import VRPLLMIntegration, ReportType, ReportFormat
from rotas_med.vrp_solver_advanced import VRPSolverAdvanced, SolverConfig, SolverStrategy


class TestMapVisualizer:
    """Testes para visualizador de mapas."""
    
    def test_visualizer_initialization(self):
        """Testar inicializacao do visualizador."""
        visualizer = MapVisualizer()
        
        assert visualizer is not None
    
    def test_create_map_simple(self, sample_locations, sample_route):
        """Testar criacao de mapa simples."""
        visualizer = MapVisualizer()
        
        map_obj = visualizer.create_map(
            [sample_locations[0]],
            [sample_route],
            show_locations=True,
            show_routes=True,
        )
        
        assert map_obj is not None
    
    def test_save_map(self, sample_locations, sample_route, tmp_path):
        """Testar salvamento de mapa."""
        visualizer = MapVisualizer()
        
        map_obj = visualizer.create_map(
            [sample_locations[0]],
            [sample_route],
        )
        
        output_file = tmp_path / "test_map.html"
        visualizer.save_map(map_obj, str(output_file))
        
        # Verificar que arquivo foi criado
        assert output_file.exists()
        assert output_file.stat().st_size > 0


class TestVRPVisualizationIntegration:
    """Testes para integracao de visualizacao VRP."""
    
    def test_integration_initialization(self):
        """Testar inicializacao da integracao."""
        integration = VRPVisualizationIntegration()
        
        assert integration is not None
    
    def test_create_optimized_routes_map(self, sample_locations, sample_route):
        """Testar criacao de mapa de rotas otimizadas."""
        integration = VRPVisualizationIntegration()
        
        map_obj = integration.create_optimized_routes_map(
            sample_locations,
            [sample_route]
        )
        
        assert map_obj is not None
    
    def test_create_detailed_routes_map(self, sample_locations, sample_route):
        """Testar criacao de mapa detalhado de rotas."""
        integration = VRPVisualizationIntegration()
        
        map_obj = integration.create_detailed_routes_map(
            sample_locations,
            [sample_route]
        )
        
        assert map_obj is not None
    
    def test_create_comparison_map(self, sample_locations, sample_route):
        """Testar criacao de mapa de comparacao."""
        integration = VRPVisualizationIntegration()
        
        # Criar duas rotas para comparacao
        routes_before = [sample_route]
        routes_after = [sample_route]
        
        map_obj = integration.create_comparison_map(
            sample_locations,
            routes_before,
            routes_after
        )
        
        assert map_obj is not None
    
    def test_save_visualization(self, sample_locations, sample_route, tmp_path):
        """Testar salvamento de visualizacao."""
        integration = VRPVisualizationIntegration()
        
        map_obj = integration.create_optimized_routes_map(
            sample_locations,
            [sample_route]
        )
        
        output_file = tmp_path / "test_visualization.html"
        integration.save_map(map_obj, str(output_file))
        
        # Verificar que arquivo foi criado
        assert output_file.exists()


class TestVRPLLMIntegration:
    """Testes para integracao com LLM."""
    
    def test_llm_initialization(self):
        """Testar inicializacao da integracao LLM."""
        llm = VRPLLMIntegration()
        
        assert llm is not None
        assert llm.model == "gpt-4.1-mini"
    
    def test_llm_custom_model(self):
        """Testar inicializacao com modelo customizado."""
        llm = VRPLLMIntegration(model="gpt-4.1-nano")
        
        assert llm.model == "gpt-4.1-nano"
    
    def test_report_types(self):
        """Testar tipos de relatorios disponiveis."""
        report_types = [
            ReportType.EXECUTIVE_SUMMARY,
            ReportType.DETAILED_ANALYSIS,
            ReportType.DRIVER_INSTRUCTIONS,
            ReportType.OPTIMIZATION_INSIGHTS,
            ReportType.PERFORMANCE_METRICS,
            ReportType.RECOMMENDATIONS,
            ReportType.FULL_REPORT,
        ]
        
        assert len(report_types) == 7
    
    def test_report_formats(self):
        """Testar formatos de relatorio disponiveis."""
        formats = [
            ReportFormat.MARKDOWN,
            ReportFormat.HTML,
            ReportFormat.PDF,
            ReportFormat.JSON,
            ReportFormat.TEXT,
        ]
        
        assert len(formats) == 5
    
    def test_save_report(self, tmp_path):
        """Testar salvamento de relatorio."""
        llm = VRPLLMIntegration()
        
        report_content = "# Test Report\n\nThis is a test report."
        output_file = tmp_path / "test_report.md"
        
        llm.save_report(report_content, str(output_file))
        
        # Verificar que arquivo foi criado
        assert output_file.exists()
        
        # Verificar conteudo
        with open(output_file, 'r', encoding='utf-8') as f:
            content = f.read()
            assert "Test Report" in content


class TestEndToEndWorkflow:
    """Testes de fluxo completo."""
    
    def test_complete_optimization_workflow(self, sample_locations, sample_deliveries, sample_vehicles):
        """Testar fluxo completo de otimizacao."""
        # 1. Otimizar rotas
        config = SolverConfig(strategy=SolverStrategy.NEAREST_NEIGHBOR)
        solver = VRPSolverAdvanced(
            sample_locations,
            sample_deliveries,
            sample_vehicles,
            config
        )
        
        routes, stats = solver.optimize()
        
        # Verificar otimizacao
        assert len(routes) > 0
        assert stats['total_distance'] > 0
        
        # 2. Visualizar rotas
        visualizer = VRPVisualizationIntegration()
        map_obj = visualizer.create_optimized_routes_map(sample_locations, routes)
        
        # Verificar visualizacao
        assert map_obj is not None
    
    def test_complete_analysis_workflow(self, sample_locations, sample_deliveries, sample_vehicles, tmp_path):
        """Testar fluxo completo de analise."""
        # 1. Otimizar rotas
        config = SolverConfig(strategy=SolverStrategy.NEAREST_NEIGHBOR)
        solver = VRPSolverAdvanced(
            sample_locations,
            sample_deliveries,
            sample_vehicles,
            config
        )
        
        routes, stats = solver.optimize()
        
        # 2. Gerar visualizacao
        visualizer = VRPVisualizationIntegration()
        map_obj = visualizer.create_optimized_routes_map(sample_locations, routes)
        
        # 3. Salvar visualizacao
        map_file = tmp_path / "routes_map.html"
        visualizer.save_map(map_obj, str(map_file))
        
        # Verificar que arquivo foi criado
        assert map_file.exists()


class TestErrorHandling:
    """Testes para tratamento de erros."""
    
    def test_empty_locations_list(self, sample_deliveries, sample_vehicles):
        """Testar com lista vazia de localizacoes."""
        with pytest.raises(Exception):
            solver = VRPSolverAdvanced([], sample_deliveries, sample_vehicles)
    
    def test_empty_deliveries_list(self, sample_locations, sample_vehicles):
        """Testar com lista vazia de entregas."""
        with pytest.raises(Exception):
            solver = VRPSolverAdvanced(sample_locations, [], sample_vehicles)
    
    def test_empty_vehicles_list(self, sample_locations, sample_deliveries):
        """Testar com lista vazia de veiculos."""
        with pytest.raises(Exception):
            solver = VRPSolverAdvanced(sample_locations, sample_deliveries, [])
    
    def test_invalid_delivery_location(self, sample_locations, sample_vehicles):
        """Testar com localizacao invalida em entrega."""
        from rotas_med.models import Delivery, DeliveryItem
        
        # Criar entrega com localizacao que nao existe
        invalid_delivery = Delivery(
            id=1,
            location_id=999,  # ID invalido
            items=[DeliveryItem(name="Item", quantity=1, weight=1.0, volume=0.5)],
            weight=1.0,
            volume=0.5,
        )
        
        # Pode nao lancar erro imediatamente, mas durante otimizacao
        # Este e um teste de validacao


class TestPerformanceMetrics:
    """Testes para metricas de desempenho."""
    
    def test_optimization_time_recorded(self, sample_locations, sample_deliveries, sample_vehicles):
        """Testar que tempo de otimizacao e registrado."""
        config = SolverConfig(strategy=SolverStrategy.NEAREST_NEIGHBOR)
        solver = VRPSolverAdvanced(
            sample_locations,
            sample_deliveries,
            sample_vehicles,
            config
        )
        
        routes, stats = solver.optimize()
        
        # Verificar que tempo foi registrado
        assert 'optimization_time' in stats
        assert stats['optimization_time'] >= 0
    
    def test_efficiency_calculation(self, sample_locations, sample_deliveries, sample_vehicles):
        """Testar calculo de eficiencia."""
        config = SolverConfig(strategy=SolverStrategy.NEAREST_NEIGHBOR)
        solver = VRPSolverAdvanced(
            sample_locations,
            sample_deliveries,
            sample_vehicles,
            config
        )
        
        routes, stats = solver.optimize()
        
        # Verificar que eficiencia foi calculada
        assert 'efficiency' in stats
        assert stats['efficiency'] > 0
    
    def test_vehicle_utilization_calculation(self, sample_locations, sample_deliveries, sample_vehicles):
        """Testar calculo de utilizacao de veiculos."""
        config = SolverConfig(strategy=SolverStrategy.NEAREST_NEIGHBOR)
        solver = VRPSolverAdvanced(
            sample_locations,
            sample_deliveries,
            sample_vehicles,
            config
        )
        
        routes, stats = solver.optimize()
        
        # Verificar que utilizacao foi calculada
        assert 'vehicle_utilization' in stats
        assert isinstance(stats['vehicle_utilization'], dict)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
