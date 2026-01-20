"""Solver para VRP - Problema de Roteamento de Multiplos Veiculos."""

from typing import List, Dict
import numpy as np

from rotas_med.models import Location, Delivery, Vehicle, Route
from rotas_med.genetic_algorithm import GeneticAlgorithm, GAConfig
from rotas_med.utils import logger


class VRPSolver:
    """Solver para multiplos veiculos."""
    
    def __init__(
        self,
        locations: List[Location],
        deliveries: List[Delivery],
        vehicles: List[Vehicle],
    ):
        """Inicializar VRP solver."""
        self.locations = locations
        self.deliveries = deliveries
        self.vehicles = vehicles
        
        logger.info(
            f"VRP Solver inicializado com {len(locations)} localizacoes, "
            f"{len(deliveries)} entregas e {len(vehicles)} veiculos"
        )
    
    def optimize(
        self,
        population_size: int = 100,
        generations: int = 50,
        mutation_rate: float = 0.1,
        crossover_rate: float = 0.8,
    ) -> List[Route]:
        """Otimizar rotas para multiplos veiculos."""
        routes = []
        remaining_deliveries = set(range(len(self.deliveries)))
        
        logger.info(f"Iniciando otimizacao de rotas para {len(self.vehicles)} veiculos")
        
        for vehicle_idx, vehicle in enumerate(self.vehicles):
            if not remaining_deliveries:
                logger.info("Todas as entregas foram atribuidas")
                break
            
            logger.info(
                f"Otimizando rota para veiculo {vehicle_idx + 1}/{len(self.vehicles)} "
                f"({len(remaining_deliveries)} entregas restantes)"
            )
            
            vehicle_deliveries = self._select_deliveries_for_vehicle(
                vehicle, remaining_deliveries
            )
            
            if not vehicle_deliveries:
                logger.warning(f"Nenhuma entrega atribuida ao veiculo {vehicle.name}")
                continue
            
            vehicle_locations = self._get_locations_for_deliveries(vehicle_deliveries)
            vehicle_delivery_objs = [self.deliveries[i] for i in vehicle_deliveries]
            
            ga_config = GAConfig(
                population_size=population_size,
                generations=generations,
                mutation_rate=mutation_rate,
                crossover_rate=crossover_rate,
            )
            
            ga = GeneticAlgorithm(
                vehicle_locations,
                vehicle_delivery_objs,
                vehicle,
                ga_config,
            )
            
            best_chromosome, best_fitness = ga.evolve()
            route = ga.create_route(best_chromosome, route_id=vehicle_idx + 1)
            routes.append(route)
            
            for delivery_idx in vehicle_deliveries:
                remaining_deliveries.discard(delivery_idx)
            
            logger.info(
                f"Rota criada: {route.total_distance:.2f} km, "
                f"fitness={route.fitness_score:.2f}"
            )
        
        if remaining_deliveries:
            logger.warning(
                f"{len(remaining_deliveries)} entregas nao foram atribuidas"
            )
        
        return routes
    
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
    
    def get_statistics(self, routes: List[Route]) -> Dict:
        """Obter estatisticas das rotas."""
        total_distance = sum(route.total_distance for route in routes)
        total_time = sum(route.total_time for route in routes)
        total_deliveries = sum(route.get_number_of_deliveries() for route in routes)
        avg_fitness = np.mean([route.fitness_score for route in routes])
        valid_routes = sum(1 for route in routes if route.constraints_met)
        
        return {
            "total_distance": total_distance,
            "total_time": total_time,
            "total_deliveries": total_deliveries,
            "num_routes": len(routes),
            "avg_fitness": avg_fitness,
            "valid_routes": valid_routes,
            "efficiency": total_deliveries / total_distance if total_distance > 0 else 0,
        }
