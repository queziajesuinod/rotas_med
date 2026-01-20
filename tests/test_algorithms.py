"""Testes para algoritmos e VRP Solver."""

import pytest
from rotas_med.vrp_solver_advanced import (
    VRPSolverAdvanced, SolverStrategy, SolverConfig
)
from rotas_med.genetic_algorithm import GeneticAlgorithm
from rotas_med.utils import DistanceCalculator


class TestDistanceCalculator:
    """Testes para calculadora de distancias."""
    
    def test_haversine_distance(self):
        """Testar calculo de distancia Haversine."""
        calc = DistanceCalculator()
        
        # Sao Paulo - Rio de Janeiro (aproximadamente 430 km)
        distance = calc.haversine_distance(
            (-23.5505, -46.6333),  # Sao Paulo
            (-22.9068, -43.1729)   # Rio de Janeiro
        )
        
        # Deve estar proximo a 430 km
        assert 400 < distance < 450
    
    def test_euclidean_distance(self):
        """Testar calculo de distancia Euclidiana."""
        calc = DistanceCalculator()
        
        distance = calc.euclidean_distance(
            (0, 0),
            (3, 4)
        )
        
        # Deve ser 5 (3-4-5 triangulo)
        assert distance == pytest.approx(5.0)
    
    def test_distance_matrix(self, sample_locations):
        """Testar geracao de matriz de distancias."""
        calc = DistanceCalculator()
        
        matrix = calc.calculate_distance_matrix(sample_locations)
        
        # Verificar dimensoes
        assert len(matrix) == len(sample_locations)
        assert len(matrix[0]) == len(sample_locations)
        
        # Verificar simetria
        for i in range(len(matrix)):
            for j in range(len(matrix)):
                assert matrix[i][j] == pytest.approx(matrix[j][i])
        
        # Verificar diagonal (distancia de um ponto para si mesmo e 0)
        for i in range(len(matrix)):
            assert matrix[i][i] == pytest.approx(0.0)


class TestGeneticAlgorithm:
    """Testes para algoritmo genetico."""
    
    def test_ga_initialization(self, sample_locations):
        """Testar inicializacao do GA."""
        ga = GeneticAlgorithm(sample_locations, population_size=20, generations=10)
        
        assert ga.population_size == 20
        assert ga.generations == 10
        assert len(ga.locations) == len(sample_locations)
    
    def test_ga_population_generation(self, sample_locations):
        """Testar geracao de populacao inicial."""
        ga = GeneticAlgorithm(sample_locations, population_size=20, generations=10)
        ga.generate_initial_population()
        
        assert len(ga.population) == 20
        assert all(len(individual) == len(sample_locations) for individual in ga.population)
    
    def test_ga_fitness_calculation(self, sample_locations):
        """Testar calculo de fitness."""
        ga = GeneticAlgorithm(sample_locations, population_size=20, generations=10)
        
        # Criar uma rota (permutacao)
        route = list(range(len(sample_locations)))
        fitness = ga.calculate_fitness(route)
        
        # Fitness deve ser um numero positivo
        assert fitness > 0
    
    def test_ga_evolution(self, sample_locations):
        """Testar evolucao do GA."""
        ga = GeneticAlgorithm(sample_locations, population_size=20, generations=5)
        
        best_route, best_fitness = ga.evolve()
        
        # Verificar que retornou uma rota valida
        assert len(best_route) == len(sample_locations)
        assert best_fitness > 0


class TestVRPSolverAdvanced:
    """Testes para VRP Solver Avancado."""
    
    def test_solver_initialization(self, sample_locations, sample_deliveries, sample_vehicles):
        """Testar inicializacao do solver."""
        solver = VRPSolverAdvanced(
            sample_locations,
            sample_deliveries,
            sample_vehicles
        )
        
        assert len(solver.locations) == len(sample_locations)
        assert len(solver.deliveries) == len(sample_deliveries)
        assert len(solver.vehicles) == len(sample_vehicles)
    
    def test_solver_nearest_neighbor_strategy(self, sample_locations, sample_deliveries, sample_vehicles):
        """Testar estrategia Nearest Neighbor."""
        config = SolverConfig(strategy=SolverStrategy.NEAREST_NEIGHBOR)
        solver = VRPSolverAdvanced(
            sample_locations,
            sample_deliveries,
            sample_vehicles,
            config
        )
        
        routes, stats = solver.optimize()
        
        # Verificar que retornou rotas validas
        assert len(routes) > 0
        assert 'total_distance' in stats
        assert 'total_time' in stats
        assert stats['total_distance'] > 0
    
    def test_solver_genetic_algorithm_strategy(self, sample_locations, sample_deliveries, sample_vehicles):
        """Testar estrategia Algoritmo Genetico."""
        config = SolverConfig(
            strategy=SolverStrategy.GENETIC_ALGORITHM,
            ga_generations=5,
            ga_population_size=10
        )
        solver = VRPSolverAdvanced(
            sample_locations,
            sample_deliveries,
            sample_vehicles,
            config
        )
        
        routes, stats = solver.optimize()
        
        # Verificar que retornou rotas validas
        assert len(routes) > 0
        assert stats['total_distance'] > 0
    
    def test_solver_hybrid_strategy(self, sample_locations, sample_deliveries, sample_vehicles):
        """Testar estrategia Hibrida."""
        config = SolverConfig(strategy=SolverStrategy.HYBRID)
        solver = VRPSolverAdvanced(
            sample_locations,
            sample_deliveries,
            sample_vehicles,
            config
        )
        
        routes, stats = solver.optimize()
        
        # Verificar que retornou rotas validas
        assert len(routes) > 0
        assert stats['total_distance'] > 0
    
    def test_solver_statistics(self, sample_locations, sample_deliveries, sample_vehicles):
        """Testar geracao de estatisticas."""
        config = SolverConfig(strategy=SolverStrategy.NEAREST_NEIGHBOR)
        solver = VRPSolverAdvanced(
            sample_locations,
            sample_deliveries,
            sample_vehicles,
            config
        )
        
        routes, stats = solver.optimize()
        
        # Verificar campos de estatisticas
        assert 'total_distance' in stats
        assert 'total_time' in stats
        assert 'efficiency' in stats
        assert 'vehicle_utilization' in stats
        assert 'optimization_time' in stats
    
    def test_solver_vehicle_capacity_constraint(self, sample_locations, sample_deliveries, sample_vehicles):
        """Testar restricao de capacidade do veiculo."""
        config = SolverConfig(strategy=SolverStrategy.NEAREST_NEIGHBOR)
        solver = VRPSolverAdvanced(
            sample_locations,
            sample_deliveries,
            sample_vehicles,
            config
        )
        
        routes, stats = solver.optimize()
        
        # Verificar que nenhuma rota excede capacidade do veiculo
        for route in routes:
            vehicle = next((v for v in sample_vehicles if v.id == route.vehicle_id), None)
            if vehicle:
                assert route.total_weight <= vehicle.capacity_weight
                assert route.total_volume <= vehicle.capacity_volume
    
    def test_solver_all_deliveries_assigned(self, sample_locations, sample_deliveries, sample_vehicles):
        """Testar que todas as entregas foram atribuidas."""
        config = SolverConfig(strategy=SolverStrategy.NEAREST_NEIGHBOR)
        solver = VRPSolverAdvanced(
            sample_locations,
            sample_deliveries,
            sample_vehicles,
            config
        )
        
        routes, stats = solver.optimize()
        
        # Contar entregas em todas as rotas
        total_deliveries = sum(route.get_number_of_deliveries() for route in routes)
        
        # Deve ser igual ao numero de entregas
        assert total_deliveries == len(sample_deliveries)
    
    def test_solver_performance_comparison(self, sample_locations, sample_deliveries, sample_vehicles):
        """Testar comparacao de performance entre estrategias."""
        strategies = [
            SolverStrategy.NEAREST_NEIGHBOR,
            SolverStrategy.GENETIC_ALGORITHM,
        ]
        
        results = {}
        
        for strategy in strategies:
            config = SolverConfig(strategy=strategy)
            solver = VRPSolverAdvanced(
                sample_locations,
                sample_deliveries,
                sample_vehicles,
                config
            )
            
            routes, stats = solver.optimize()
            results[strategy] = stats['total_distance']
        
        # Ambas as estrategias devem retornar resultados validos
        assert len(results) == len(strategies)
        for distance in results.values():
            assert distance > 0


class TestSolverConfiguration:
    """Testes para configuracao do solver."""
    
    def test_solver_config_creation(self):
        """Testar criacao de configuracao."""
        config = SolverConfig(
            strategy=SolverStrategy.HYBRID,
            ga_generations=50,
            ga_population_size=30,
        )
        
        assert config.strategy == SolverStrategy.HYBRID
        assert config.ga_generations == 50
        assert config.ga_population_size == 30
    
    def test_solver_config_defaults(self):
        """Testar valores padrao da configuracao."""
        config = SolverConfig()
        
        assert config.strategy == SolverStrategy.NEAREST_NEIGHBOR
        assert config.ga_generations > 0
        assert config.ga_population_size > 0


class TestOptimizationQuality:
    """Testes para qualidade de otimizacao."""
    
    def test_optimization_improves_solution(self, sample_locations, sample_deliveries, sample_vehicles):
        """Testar que otimizacao melhora a solucao."""
        # Solucao inicial (Nearest Neighbor)
        config_nn = SolverConfig(strategy=SolverStrategy.NEAREST_NEIGHBOR)
        solver_nn = VRPSolverAdvanced(
            sample_locations,
            sample_deliveries,
            sample_vehicles,
            config_nn
        )
        routes_nn, stats_nn = solver_nn.optimize()
        
        # Solucao otimizada (GA)
        config_ga = SolverConfig(
            strategy=SolverStrategy.GENETIC_ALGORITHM,
            ga_generations=10,
            ga_population_size=20
        )
        solver_ga = VRPSolverAdvanced(
            sample_locations,
            sample_deliveries,
            sample_vehicles,
            config_ga
        )
        routes_ga, stats_ga = solver_ga.optimize()
        
        # GA deve encontrar solucao tao boa quanto NN
        assert stats_ga['total_distance'] <= stats_nn['total_distance'] * 1.1  # Margem de 10%
    
    def test_solution_feasibility(self, sample_locations, sample_deliveries, sample_vehicles):
        """Testar viabilidade da solucao."""
        config = SolverConfig(strategy=SolverStrategy.NEAREST_NEIGHBOR)
        solver = VRPSolverAdvanced(
            sample_locations,
            sample_deliveries,
            sample_vehicles,
            config
        )
        
        routes, stats = solver.optimize()
        
        # Verificar que todas as entregas foram atribuidas
        assigned_deliveries = sum(route.get_number_of_deliveries() for route in routes)
        assert assigned_deliveries == len(sample_deliveries)
        
        # Verificar que nenhuma rota excede capacidade
        for route in routes:
            vehicle = next((v for v in sample_vehicles if v.id == route.vehicle_id), None)
            if vehicle:
                assert route.total_weight <= vehicle.capacity_weight
                assert route.total_volume <= vehicle.capacity_volume


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
