"""Configuracoes da aplicacao."""

import os
from dotenv import load_dotenv

load_dotenv()

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = os.getenv("LOG_FILE", "logs/app.log")

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4-mini")
OPENAI_TEMPERATURE = float(os.getenv("OPENAI_TEMPERATURE", "0.7"))
OPENAI_MAX_TOKENS = int(os.getenv("OPENAI_MAX_TOKENS", "2000"))

GA_POPULATION_SIZE = int(os.getenv("GA_POPULATION_SIZE", "100"))
GA_GENERATIONS = int(os.getenv("GA_GENERATIONS", "50"))
GA_MUTATION_RATE = float(os.getenv("GA_MUTATION_RATE", "0.1"))
GA_CROSSOVER_RATE = float(os.getenv("GA_CROSSOVER_RATE", "0.8"))
GA_ELITE_SIZE = int(os.getenv("GA_ELITE_SIZE", "10"))
GA_TOURNAMENT_SIZE = int(os.getenv("GA_TOURNAMENT_SIZE", "5"))

MAX_VEHICLE_CAPACITY_WEIGHT = float(os.getenv("MAX_VEHICLE_CAPACITY_WEIGHT", "500"))
MAX_VEHICLE_CAPACITY_VOLUME = float(os.getenv("MAX_VEHICLE_CAPACITY_VOLUME", "1000"))
MAX_VEHICLE_RANGE = float(os.getenv("MAX_VEHICLE_RANGE", "200"))

DISTANCE_METRIC = os.getenv("DISTANCE_METRIC", "haversine")

MAP_CENTER = [-23.5505, -46.6333]
MAP_ZOOM = int(os.getenv("MAP_ZOOM", "12"))
MAP_TILE = os.getenv("MAP_TILE", "OpenStreetMap")

FITNESS_WEIGHT_DISTANCE = float(os.getenv("FITNESS_WEIGHT_DISTANCE", "0.4"))
FITNESS_WEIGHT_TIME = float(os.getenv("FITNESS_WEIGHT_TIME", "0.2"))
FITNESS_WEIGHT_CAPACITY = float(os.getenv("FITNESS_WEIGHT_CAPACITY", "0.2"))
FITNESS_WEIGHT_PRIORITY = float(os.getenv("FITNESS_WEIGHT_PRIORITY", "0.2"))

PENALTY_CAPACITY_VIOLATION = float(os.getenv("PENALTY_CAPACITY_VIOLATION", "1000"))
PENALTY_RANGE_VIOLATION = float(os.getenv("PENALTY_RANGE_VIOLATION", "1000"))
PENALTY_TIME_WINDOW_VIOLATION = float(os.getenv("PENALTY_TIME_WINDOW_VIOLATION", "500"))

AVERAGE_SPEED_KMH = float(os.getenv("AVERAGE_SPEED_KMH", "40"))
DELIVERY_TIME_MINUTES = float(os.getenv("DELIVERY_TIME_MINUTES", "10"))

PRIORITY_WEIGHTS = {
    "critical": 0.9,
    "high": 0.7,
    "normal": 0.5,
    "low": 0.3,
}

RANDOM_SEED = int(os.getenv("RANDOM_SEED", "42"))
