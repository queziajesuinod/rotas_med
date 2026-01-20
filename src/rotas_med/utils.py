"""Utilitarios para calculo de distancias e logging."""

import math
import logging
import numpy as np
from typing import List, Tuple

from rotas_med.models import Location
from rotas_med.config import LOG_LEVEL, LOG_FILE


class Logger:
    """Sistema de logging."""
    
    _logger = None
    
    @classmethod
    def get_logger(cls):
        """Obter ou criar logger."""
        if cls._logger is None:
            cls._logger = logging.getLogger("rotas_med")
            cls._logger.setLevel(LOG_LEVEL)
            
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            
            console_handler = logging.StreamHandler()
            console_handler.setFormatter(formatter)
            cls._logger.addHandler(console_handler)
            
            try:
                file_handler = logging.FileHandler(LOG_FILE)
                file_handler.setFormatter(formatter)
                cls._logger.addHandler(file_handler)
            except Exception:
                pass
        
        return cls._logger


logger = Logger.get_logger()


class DistanceCalculator:
    """Calcula distancias entre localizacoes."""
    
    EARTH_RADIUS_KM = 6371
    
    @staticmethod
    def haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calcular distancia Haversine em km."""
        lat1_rad = math.radians(lat1)
        lon1_rad = math.radians(lon1)
        lat2_rad = math.radians(lat2)
        lon2_rad = math.radians(lon2)
        
        dlat = lat2_rad - lat1_rad
        dlon = lon2_rad - lon1_rad
        
        a = math.sin(dlat / 2) ** 2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2) ** 2
        c = 2 * math.asin(math.sqrt(a))
        
        return DistanceCalculator.EARTH_RADIUS_KM * c
    
    @staticmethod
    def euclidean(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calcular distancia Euclidiana."""
        return math.sqrt((lat2 - lat1) ** 2 + (lon2 - lon1) ** 2) * 111
    
    @staticmethod
    def distance_between_locations(loc1: Location, loc2: Location) -> float:
        """Calcular distancia entre duas localizacoes."""
        return DistanceCalculator.haversine(
            loc1.latitude, loc1.longitude,
            loc2.latitude, loc2.longitude
        )
    
    @staticmethod
    def calculate_distance_matrix(locations: List[Location]) -> np.ndarray:
        """Calcular matriz de distancias."""
        n = len(locations)
        matrix = np.zeros((n, n))
        
        for i in range(n):
            for j in range(i + 1, n):
                dist = DistanceCalculator.distance_between_locations(locations[i], locations[j])
                matrix[i][j] = dist
                matrix[j][i] = dist
        
        return matrix
    
    @staticmethod
    def nearest_locations(location: Location, locations: List[Location], k: int = 5) -> List[Tuple[Location, float]]:
        """Obter k localizacoes mais proximas."""
        distances = [
            (loc, DistanceCalculator.distance_between_locations(location, loc))
            for loc in locations if loc.id != location.id
        ]
        
        distances.sort(key=lambda x: x[1])
        return distances[:k]
