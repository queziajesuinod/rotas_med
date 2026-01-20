"""VRP Solver Avancado com Multiplas Estrategias de Otimizacao."""

import time
import math
import numpy as np
from typing import List, Dict, Tuple, Optional
from itertools import permutations
from enum import Enum
from dataclasses import dataclass

from rotas_med.models import Location, Delivery, Vehicle, Route
from rotas_med.utils import DistanceCalculator, logger
from rotas_med.genetic_algorithm import GeneticAlgorithm, GAConfig


class SolverStrategy(Enum):
    """Estrategias de otimizacao disponiveis."""
    BRUTE_FORCE = "brute_force"
    NEAREST_NEIGHBOR = "nearest_neighbor"
    GENETIC_ALGORITHM = "genetic_algorithm"
    SIMULATED_ANNEALING = "simulated_annealing"
    TWO_OPT = "two_opt"
    HYBRID = "hybrid"


@dataclass
class SolverConfig:
    """Configuracao do VRP Solver."""
    strategy: SolverStrategy = SolverStrategy.GENETIC_ALGORITHM
    population_size: int = 100
    generations: int = 50
    mutation_rate: float = 0.1
    crossover_rate: float = 0.8
    elite_size: int = 10
    tournament_size: int = 5
    max_time: float = 300.0  # Tempo maximo em segundos
    verbose: bool = True


class VRPSolverAdvanced:
    """Solver avancado para VRP com multiplas estrategias."""
    
    def __init__(
        self,
        locations: List[Location],
        deliveries: List[Delivery],
        vehicles: List[Vehicle],
        config: SolverConfig = None,
    ):
        """Inicializar VRP Solver avancado.
        
        Args:
            locations: Lista de localizacoes
            deliveries: Lista de entregas
            vehicles: Lista de veiculos
            config: Configuracao do solver
        """
        self.locations = locations
        self.deliveries = deliveries
        self.vehicles = vehicles
        self.config = config or SolverConfig()
        
        self.distance_matrix = DistanceCalculator.calculate_distance_matrix(locations)
        self.best_routes = []
        self.optimization_history = []
        
        logger.info(
            f"VRP Solver Avancado inicializado com {len(locations)} localizacoes, "
            f"{len(deliveries)} entregas, {len(vehicles)} veiculos"
        )
    
    def optimize(self) -> Tuple[List[Route], Dict]:
        """Executar otimizacao com estrategia selecionada.
        
        Returns:
            Tupla com (rotas, estatisticas)
        """
        start_time = time.time()
        
        if self.config.strategy == SolverStrategy.BRUTE_FORCE:
            routes = self._optimize_brute_force()
        elif self.config.strategy == SolverStrategy.NEAREST_NEIGHBOR:
            routes = self._optimize_nearest_neighbor()
        elif self.config.strategy == SolverStrategy.GENETIC_ALGORITHM:
            routes = self._optimize_genetic_algorithm()
        elif self.config.strategy == SolverStrategy.SIMULATED_ANNEALING:
            routes = self._optimize_simulated_annealing()
        elif self.config.strategy == SolverStrategy.TWO_OPT:
            routes = self._optimize_two_opt()
        elif self.config.strategy == SolverStrategy.HYBRID:
            routes = self._optimize_hybrid()
        else:
            routes = self._optimize_genetic_algorithm()
        
        elapsed_time = time.time() - start_time
        self.best_routes = routes
        
        stats = self._calculate_statistics(routes, elapsed_time)
        logger.info(f"Otimizacao concluida em {elapsed_time:.2f}s")
        
        return routes, stats
    
    def _optimize_brute_force(self) -> List[Route]:
        """Otimizar usando forca bruta (apenas para problemas pequenos).
        
        Nota: Complexidade O(n!) - apenas para ate 10-12 cidades
        """
        logger.info("Iniciando otimizacao por forca bruta")
        
        if len(self.locations) > 12:
            logger.warning(
                f"Forca bruta com {len(self.locations)} localizacoes pode ser muito lenta. "
                "Considerando usar outra estrategia."
            )
        
        routes = []
        remaining_deliveries = set(range(len(self.deliveries)))
        
        for vehicle_idx, vehicle in enumerate(self.vehicles):
            if not remaining_deliveries:
                break
            
            vehicle_deliveries = self._select_deliveries_for_vehicle(
                vehicle, remaining_deliveries
            )
            
            if not vehicle_deliveries:
                continue
            
            vehicle_locations = self._get_locations_for_deliveries(vehicle_deliveries)
            
            if len(vehicle_locations) <= 1:
                route = self._create_simple_route(
                    vehicle, vehicle_deliveries, vehicle_locations
                )
                routes.append(route)
                for idx in vehicle_deliveries:
                    remaining_deliveries.discard(idx)
                continue
            
            # Executar forca bruta
            best_route, best_distance = self._brute_force_tsp(
                vehicle_locations, vehicle, vehicle_deliveries
            )
            
            if best_route:
                route = self._create_route_from_permutation(
                    best_route, vehicle, vehicle_deliveries, vehicle_locations
                )
                routes.append(route)
                
                for idx in vehicle_deliveries:
                    remaining_deliveries.discard(idx)
        
        return routes
    
    def _optimize_nearest_neighbor(self) -> List[Route]:
        """Otimizar usando heuristica Nearest Neighbor.
        
        Complexidade: O(n^2)
        """
        logger.info("Iniciando otimizacao por Nearest Neighbor")
        
        routes = []
        remaining_deliveries = set(range(len(self.deliveries)))
        
        for vehicle_idx, vehicle in enumerate(self.vehicles):
            if not remaining_deliveries:
                break
            
            vehicle_deliveries = self._select_deliveries_for_vehicle(
                vehicle, remaining_deliveries
            )
            
            if not vehicle_deliveries:
                continue
            
            vehicle_locations = self._get_locations_for_deliveries(vehicle_deliveries)
            
            # Executar Nearest Neighbor
            best_route = self._nearest_neighbor_tsp(vehicle_locations)
            
            if best_route:
                route = self._create_route_from_permutation(
                    best_route, vehicle, vehicle_deliveries, vehicle_locations
                )
                routes.append(route)
                
                for idx in vehicle_deliveries:
                    remaining_deliveries.discard(idx)
        
        return routes
    
    def _optimize_genetic_algorithm(self) -> List[Route]:
        """Otimizar usando Algoritmo Genetico."""
        logger.info("Iniciando otimizacao por Algoritmo Genetico")
        
        routes = []
        remaining_deliveries = set(range(len(self.deliveries)))
        
        for vehicle_idx, vehicle in enumerate(self.vehicles):
            if not remaining_deliveries:
                break
            
            vehicle_deliveries = self._select_deliveries_for_vehicle(
                vehicle, remaining_deliveries
            )
            
            if not vehicle_deliveries:
                continue
            
            vehicle_locations = self._get_locations_for_deliveries(vehicle_deliveries)
            vehicle_delivery_objs = [self.deliveries[i] for i in vehicle_deliveries]
            
            ga_config = GAConfig(
                population_size=self.config.population_size,
                generations=self.config.generations,
                mutation_rate=self.config.mutation_rate,
                crossover_rate=self.config.crossover_rate,
                elite_size=self.config.elite_size,
                tournament_size=self.config.tournament_size,
            )
            
            ga = GeneticAlgorithm(vehicle_locations, vehicle_delivery_objs, vehicle, ga_config)
            best_chromosome, best_fitness = ga.evolve()
            route = ga.create_route(best_chromosome, route_id=vehicle_idx + 1)
            routes.append(route)
            
            for idx in vehicle_deliveries:
                remaining_deliveries.discard(idx)
        
        return routes
    
    def _optimize_simulated_annealing(self) -> List[Route]:
        """Otimizar usando Simulated Annealing."""
        logger.info("Iniciando otimizacao por Simulated Annealing")
        
        routes = []
        remaining_deliveries = set(range(len(self.deliveries)))
        
        for vehicle_idx, vehicle in enumerate(self.vehicles):
            if not remaining_deliveries:
                break
            
            vehicle_deliveries = self._select_deliveries_for_vehicle(
                vehicle, remaining_deliveries
            )
            
            if not vehicle_deliveries:
                continue
            
            vehicle_locations = self._get_locations_for_deliveries(vehicle_deliveries)
            
            # Executar Simulated Annealing
            best_route = self._simulated_annealing_tsp(vehicle_locations)
            
            if best_route:
                route = self._create_route_from_permutation(
                    best_route, vehicle, vehicle_deliveries, vehicle_locations
                )
                routes.append(route)
                
                for idx in vehicle_deliveries:
                    remaining_deliveries.discard(idx)
        
        return routes
    
    def _optimize_two_opt(self) -> List[Route]:
        """Otimizar usando 2-Opt improvement."""
        logger.info("Iniciando otimizacao por 2-Opt")
        
        # Comecar com Nearest Neighbor e melhorar com 2-Opt
        routes = self._optimize_nearest_neighbor()
        
        for route in routes:
            improved_route = self._two_opt_improvement(route)
            route.location_ids = improved_route
            route.fitness_score = self._calculate_route_distance(improved_route)
        
        return routes
    
    def _optimize_hybrid(self) -> List[Route]:
        """Otimizar usando abordagem hibrida.
        
        Combina Nearest Neighbor + Genetic Algorithm
        """
        logger.info("Iniciando otimizacao hibrida")
        
        # Fase 1: Nearest Neighbor para solucao inicial
        routes = self._optimize_nearest_neighbor()
        
        # Fase 2: Genetic Algorithm para melhoria
        improved_routes = self._optimize_genetic_algorithm()
        
        return improved_routes
    
    def _brute_force_tsp(
        self,
        locations: List[Location],
        vehicle: Vehicle,
        delivery_indices: List[int],
    ) -> Tuple[List[int], float]:
        """Resolver TSP usando forca bruta.
        
        Args:
            locations: Localizacoes para a rota
            vehicle: Veiculo
            delivery_indices: Indices das entregas
        
        Returns:
            Tupla com (melhor_rota, melhor_distancia)
        """
        n = len(locations)
        
        if n <= 1:
            return list(range(n)), 0.0
        
        # Gerar indices das localizacoes
        location_indices = list(range(n))
        
        min_distance = float('inf')
        best_permutation = None
        
        # Gerar todas as permutacoes (fixando primeira cidade)
        for perm in permutations(location_indices[1:]):
            route = [0] + list(perm)
            
            # Calcular distancia total
            total_distance = 0.0
            for i in range(len(route) - 1):
                idx1 = route[i]
                idx2 = route[i + 1]
                total_distance += self.distance_matrix[
                    self.locations.index(locations[idx1])
                ][self.locations.index(locations[idx2])]
            
            # Retornar ao ponto de partida
            total_distance += self.distance_matrix[
                self.locations.index(locations[route[-1]])
            ][self.locations.index(locations[route[0]])]
            
            if total_distance < min_distance:
                min_distance = total_distance
                best_permutation = route
        
        return best_permutation, min_distance
    
    def _nearest_neighbor_tsp(self, locations: List[Location]) -> List[int]:
        """Resolver TSP usando Nearest Neighbor.
        
        Complexidade: O(n^2)
        """
        n = len(locations)
        
        if n <= 1:
            return list(range(n))
        
        # Comecando do primeiro local
        unvisited = set(range(1, n))
        current = 0
        route = [current]
        
        while unvisited:
            # Encontrar vizinho mais proximo
            nearest = min(
                unvisited,
                key=lambda x: self.distance_matrix[
                    self.locations.index(locations[current])
                ][self.locations.index(locations[x])]
            )
            route.append(nearest)
            unvisited.remove(nearest)
            current = nearest
        
        return route
    
    def _simulated_annealing_tsp(self, locations: List[Location]) -> List[int]:
        """Resolver TSP usando Simulated Annealing."""
        n = len(locations)
        
        if n <= 1:
            return list(range(n))
        
        # Solucao inicial (Nearest Neighbor)
        current_route = self._nearest_neighbor_tsp(locations)
        current_distance = self._calculate_distance_for_route(current_route, locations)
        
        best_route = current_route.copy()
        best_distance = current_distance
        
        # Parametros de Simulated Annealing
        temperature = 100.0
        cooling_rate = 0.995
        min_temperature = 0.01
        
        while temperature > min_temperature:
            # Gerar vizinho (2-opt swap)
            new_route = current_route.copy()
            i, j = np.random.choice(range(1, n), 2, replace=False)
            if i > j:
                i, j = j, i
            new_route[i:j+1] = reversed(new_route[i:j+1])
            
            new_distance = self._calculate_distance_for_route(new_route, locations)
            
            # Criterio de aceitacao
            delta = new_distance - current_distance
            if delta < 0 or np.random.random() < np.exp(-delta / temperature):
                current_route = new_route
                current_distance = new_distance
                
                if new_distance < best_distance:
                    best_route = new_route.copy()
                    best_distance = new_distance
            
            temperature *= cooling_rate
        
        return best_route
    
    def _two_opt_improvement(self, route: Route) -> List[int]:
        """Melhorar rota usando 2-Opt."""
        location_ids = route.location_ids.copy()
        n = len(location_ids)
        
        if n <= 3:
            return location_ids
        
        improved = True
        max_iterations = 10
        iteration = 0
        
        while improved and iteration < max_iterations:
            improved = False
            iteration += 1
            
            for i in range(n - 2):
                for j in range(i + 2, n):
                    if j >= n - 1:
                        continue
                    
                    before = (
                        self.distance_matrix[location_ids[i]][location_ids[i+1]] +
                        self.distance_matrix[location_ids[j]][location_ids[j+1]]
                    )
                    after = (
                        self.distance_matrix[location_ids[i]][location_ids[j]] +
                        self.distance_matrix[location_ids[i+1]][location_ids[j+1]]
                    )
                    
                    if after < before:
                        location_ids[i+1:j+1] = list(reversed(location_ids[i+1:j+1]))
                        improved = True
                        break
                if improved:
                    break
        
        return location_ids
    
    def _calculate_distance_for_route(
        self,
        route: List[int],
        locations: List[Location],
    ) -> float:
        """Calcular distancia total para uma rota."""
        total = 0.0
        for i in range(len(route) - 1):
            idx1 = self.locations.index(locations[route[i]])
            idx2 = self.locations.index(locations[route[i + 1]])
            total += self.distance_matrix[idx1][idx2]
        
        # Retornar ao ponto de partida
        idx1 = self.locations.index(locations[route[-1]])
        idx2 = self.locations.index(locations[route[0]])
        total += self.distance_matrix[idx1][idx2]
        
        return total
    
    def _calculate_route_distance(self, location_ids: List[int]) -> float:
        """Calcular distancia de uma rota."""
        total = 0.0
        for i in range(len(location_ids) - 1):
            total += self.distance_matrix[location_ids[i]][location_ids[i + 1]]
        total += self.distance_matrix[location_ids[-1]][location_ids[0]]
        return total
    
    def _create_route_from_permutation(
        self,
        permutation: List[int],
        vehicle: Vehicle,
        delivery_indices: List[int],
        locations: List[Location],
    ) -> Route:
        """Criar objeto Route a partir de uma permutacao."""
        location_ids = [locations[idx].id for idx in permutation]
        
        total_distance = self._calculate_distance_for_route(permutation, locations)
        total_weight = sum(self.deliveries[i].weight for i in delivery_indices)
        total_volume = sum(self.deliveries[i].volume for i in delivery_indices)
        
        travel_time = (total_distance / 40) * 60
        delivery_time = len(delivery_indices) * 10
        total_time = travel_time + delivery_time
        
        return Route(
            id=vehicle.id,
            vehicle_id=vehicle.id,
            delivery_ids=delivery_indices,
            location_ids=location_ids,
            total_distance=total_distance,
            total_time=total_time,
            fitness_score=total_distance,
            constraints_met=True,
            total_weight=total_weight,
            total_volume=total_volume,
        )
    
    def _create_simple_route(
        self,
        vehicle: Vehicle,
        delivery_indices: List[int],
        locations: List[Location],
    ) -> Route:
        """Criar rota simples com uma unica localizacao."""
        location_ids = [loc.id for loc in locations]
        total_weight = sum(self.deliveries[i].weight for i in delivery_indices)
        total_volume = sum(self.deliveries[i].volume for i in delivery_indices)
        
        return Route(
            id=vehicle.id,
            vehicle_id=vehicle.id,
            delivery_ids=delivery_indices,
            location_ids=location_ids,
            total_distance=0.0,
            total_time=10.0,
            fitness_score=0.0,
            constraints_met=True,
            total_weight=total_weight,
            total_volume=total_volume,
        )
    
    def _select_deliveries_for_vehicle(
        self,
        vehicle: Vehicle,
        remaining_deliveries: set,
    ) -> List[int]:
        """Selecionar entregas para um veiculo."""
        selected = []
        total_weight = 0.0
        total_volume = 0.0
        
        priority_order = {"critical": 0, "high": 1, "normal": 2, "low": 3}
        sorted_deliveries = sorted(
            remaining_deliveries,
            key=lambda i: priority_order.get(self.deliveries[i].priority, 4),
        )
        
        for delivery_idx in sorted_deliveries:
            delivery = self.deliveries[delivery_idx]
            
            if (
                total_weight + delivery.weight <= vehicle.capacity_weight
                and total_volume + delivery.volume <= vehicle.capacity_volume
            ):
                selected.append(delivery_idx)
                total_weight += delivery.weight
                total_volume += delivery.volume
        
        return selected
    
    def _get_locations_for_deliveries(self, delivery_indices: List[int]) -> List[Location]:
        """Obter localizacoes para entregas."""
        location_ids = set()
        for idx in delivery_indices:
            location_ids.add(self.deliveries[idx].location_id)
        
        locations = []
        for location in self.locations:
            if location.id in location_ids:
                locations.append(location)
        
        return locations
    
    def _calculate_statistics(self, routes: List[Route], elapsed_time: float) -> Dict:
        """Calcular estatisticas das rotas."""
        total_distance = sum(route.total_distance for route in routes)
        total_time = sum(route.total_time for route in routes)
        total_deliveries = sum(route.get_number_of_deliveries() for route in routes)
        avg_fitness = np.mean([route.fitness_score for route in routes]) if routes else 0
        valid_routes = sum(1 for route in routes if route.constraints_met)
        
        return {
            "total_distance": total_distance,
            "total_time": total_time,
            "total_deliveries": total_deliveries,
            "num_routes": len(routes),
            "avg_fitness": avg_fitness,
            "valid_routes": valid_routes,
            "efficiency": total_deliveries / total_distance if total_distance > 0 else 0,
            "elapsed_time": elapsed_time,
            "strategy": self.config.strategy.value,
        }
    
    def compare_strategies(self) -> Dict:
        """Comparar todas as estrategias de otimizacao.
        
        Returns:
            Dicionario com resultados de cada estrategia
        """
        logger.info("Comparando todas as estrategias de otimizacao...")
        
        results = {}
        
        for strategy in SolverStrategy:
            if strategy == SolverStrategy.BRUTE_FORCE and len(self.locations) > 12:
                logger.warning(f"Pulando {strategy.value} (muitas localizacoes)")
                continue
            
            logger.info(f"Testando estrategia: {strategy.value}")
            self.config.strategy = strategy
            
            try:
                routes, stats = self.optimize()
                results[strategy.value] = {
                    "routes": routes,
                    "stats": stats,
                }
            except Exception as e:
                logger.error(f"Erro ao testar {strategy.value}: {e}")
                results[strategy.value] = {"error": str(e)}
        
        return results
