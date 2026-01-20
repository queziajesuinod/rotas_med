"""Algoritmo Genetico para TSP."""

import random
import numpy as np
from typing import List, Tuple
from dataclasses import dataclass

from rotas_med.models import Location, Delivery, Vehicle, Route
from rotas_med.utils import DistanceCalculator, logger
from rotas_med.config import RANDOM_SEED


@dataclass
class GAConfig:
    """Configuracao do Algoritmo Genetico."""
    population_size: int = 100
    generations: int = 50
    mutation_rate: float = 0.1
    crossover_rate: float = 0.8
    elite_size: int = 10
    tournament_size: int = 5
    seed: int = RANDOM_SEED


class GeneticAlgorithm:
    """Algoritmo Genetico para TSP."""
    
    def __init__(
        self,
        locations: List[Location],
        deliveries: List[Delivery],
        vehicle: Vehicle,
        config: GAConfig = None,
    ):
        """Inicializar GA."""
        self.locations = locations
        self.deliveries = deliveries
        self.vehicle = vehicle
        self.config = config or GAConfig()
        
        random.seed(self.config.seed)
        np.random.seed(self.config.seed)
        
        self.distance_matrix = DistanceCalculator.calculate_distance_matrix(locations)
        self.best_fitness_history = []
        self.avg_fitness_history = []
        
        logger.info(f"GA inicializado com {len(locations)} localizacoes")
    
    def initialize_population(self) -> List[List[int]]:
        """Inicializar populacao."""
        population = []
        indices = list(range(len(self.locations)))
        
        for _ in range(self.config.population_size):
            chromosome = indices.copy()
            random.shuffle(chromosome)
            population.append(chromosome)
        
        return population
    
    def calculate_fitness(self, chromosome: List[int]) -> float:
        """Calcular fitness de um cromossomo."""
        if len(chromosome) < 2:
            return float('inf')
        
        total_distance = 0.0
        for i in range(len(chromosome) - 1):
            total_distance += self.distance_matrix[chromosome[i]][chromosome[i + 1]]
        
        total_distance += self.distance_matrix[chromosome[-1]][chromosome[0]]
        
        return total_distance
    
    def evaluate_population(self, population: List[List[int]]) -> List[float]:
        """Avaliar populacao."""
        return [self.calculate_fitness(chromosome) for chromosome in population]
    
    def tournament_selection(self, population: List[List[int]], fitness_scores: List[float]) -> List[int]:
        """Selecao por torneio."""
        tournament_indices = random.sample(range(len(population)), self.config.tournament_size)
        best_idx = min(tournament_indices, key=lambda i: fitness_scores[i])
        return population[best_idx].copy()
    
    def order_crossover(self, parent1: List[int], parent2: List[int]) -> Tuple[List[int], List[int]]:
        """Order Crossover (OX)."""
        size = len(parent1)
        point1 = random.randint(0, size - 1)
        point2 = random.randint(point1 + 1, size)
        
        child1 = [-1] * size
        child2 = [-1] * size
        
        child1[point1:point2] = parent1[point1:point2]
        child2[point1:point2] = parent2[point1:point2]
        
        def fill_child(child, other_parent):
            pointer = point2
            for city in other_parent[point2:] + other_parent[:point2]:
                if city not in child:
                    if pointer >= size:
                        pointer = 0
                    child[pointer] = city
                    pointer += 1
        
        fill_child(child1, parent2)
        fill_child(child2, parent1)
        
        return child1, child2
    
    def inversion_mutation(self, chromosome: List[int]) -> List[int]:
        """Mutacao por inversao."""
        mutated = chromosome.copy()
        
        if random.random() < self.config.mutation_rate:
            size = len(mutated)
            point1 = random.randint(0, size - 1)
            point2 = random.randint(point1 + 1, size)
            mutated[point1:point2] = reversed(mutated[point1:point2])
        
        return mutated
    
    def evolve(self, generations: int = None) -> Tuple[List[int], float]:
        """Executar evolucao."""
        generations = generations or self.config.generations
        population = self.initialize_population()
        
        logger.info(f"Iniciando evolucao por {generations} geracoes")
        
        for generation in range(generations):
            fitness_scores = self.evaluate_population(population)
            
            best_fitness = min(fitness_scores)
            avg_fitness = np.mean(fitness_scores)
            self.best_fitness_history.append(best_fitness)
            self.avg_fitness_history.append(avg_fitness)
            
            if (generation + 1) % 10 == 0:
                logger.info(f"Geracao {generation + 1}/{generations} - Melhor: {best_fitness:.2f}")
            
            new_population = []
            
            elite_indices = sorted(range(len(population)), key=lambda i: fitness_scores[i])[:self.config.elite_size]
            for idx in elite_indices:
                new_population.append(population[idx].copy())
            
            while len(new_population) < len(population):
                parent1 = self.tournament_selection(population, fitness_scores)
                parent2 = self.tournament_selection(population, fitness_scores)
                
                if random.random() < self.config.crossover_rate:
                    child1, child2 = self.order_crossover(parent1, parent2)
                else:
                    child1, child2 = parent1.copy(), parent2.copy()
                
                child1 = self.inversion_mutation(child1)
                child2 = self.inversion_mutation(child2)
                
                new_population.append(child1)
                if len(new_population) < len(population):
                    new_population.append(child2)
            
            population = new_population[:len(population)]
        
        final_fitness_scores = self.evaluate_population(population)
        best_idx = np.argmin(final_fitness_scores)
        best_chromosome = population[best_idx]
        best_fitness = final_fitness_scores[best_idx]
        
        logger.info(f"Evolucao concluida. Melhor fitness: {best_fitness:.2f}")
        
        return best_chromosome, best_fitness
    
    def create_route(self, chromosome: List[int], route_id: int = 1) -> Route:
        """Criar rota a partir de cromossomo."""
        total_distance = 0.0
        for i in range(len(chromosome) - 1):
            total_distance += self.distance_matrix[chromosome[i]][chromosome[i + 1]]
        total_distance += self.distance_matrix[chromosome[-1]][chromosome[0]]
        
        total_weight = sum(d.weight for d in self.deliveries)
        total_volume = sum(d.volume for d in self.deliveries)
        
        travel_time = (total_distance / 40) * 60
        delivery_time = len(chromosome) * 10
        total_time = travel_time + delivery_time
        
        fitness = self.calculate_fitness(chromosome)
        
        location_ids = [self.locations[idx].id for idx in chromosome]
        delivery_ids = [d.id for d in self.deliveries]
        
        route = Route(
            id=route_id,
            vehicle_id=self.vehicle.id,
            delivery_ids=delivery_ids,
            location_ids=location_ids,
            total_distance=total_distance,
            total_time=total_time,
            fitness_score=fitness,
            constraints_met=True,
            total_weight=total_weight,
            total_volume=total_volume,
        )
        
        return route
