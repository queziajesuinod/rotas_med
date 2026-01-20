"""Configuracao e fixtures compartilhadas para testes."""

import pytest
from rotas_med.models import (
    Location, Delivery, DeliveryItem, Vehicle, VehicleType, Route
)
from rotas_med.config import Config


@pytest.fixture
def config():
    """Fixture para configuracao."""
    return Config()


@pytest.fixture
def sample_locations():
    """Fixture com localizacoes de exemplo."""
    return [
        Location(
            id=1, name="Centro de Distribuicao",
            latitude=-23.5505, longitude=-46.6333, priority="critical",
            address="Av. Paulista, 1000", phone="11-3000-0000"
        ),
        Location(
            id=2, name="Farmacia Drogasil",
            latitude=-23.5510, longitude=-46.6340, priority="normal",
            address="Av. Paulista, 1500", phone="11-3001-0001"
        ),
        Location(
            id=3, name="Clinica Geral",
            latitude=-23.5520, longitude=-46.6350, priority="high",
            address="Rua Augusta, 1800", phone="11-3002-0002"
        ),
        Location(
            id=4, name="Hospital",
            latitude=-23.5530, longitude=-46.6360, priority="critical",
            address="Rua Vergueiro, 2000", phone="11-3003-0003"
        ),
        Location(
            id=5, name="Laboratorio",
            latitude=-23.5540, longitude=-46.6370, priority="normal",
            address="Av. Higienopolis, 1000", phone="11-3004-0004"
        ),
    ]


@pytest.fixture
def sample_deliveries():
    """Fixture com entregas de exemplo."""
    return [
        Delivery(
            id=1, location_id=2,
            items=[DeliveryItem(name="Medicamento A", quantity=10, weight=2.0, volume=1.0)],
            priority="critical", weight=2.0, volume=1.0,
        ),
        Delivery(
            id=2, location_id=3,
            items=[DeliveryItem(name="Medicamento B", quantity=5, weight=1.0, volume=0.5)],
            priority="high", weight=1.0, volume=0.5,
        ),
        Delivery(
            id=3, location_id=4,
            items=[DeliveryItem(name="Equipamento", quantity=1, weight=15.0, volume=8.0)],
            priority="critical", weight=15.0, volume=8.0,
        ),
        Delivery(
            id=4, location_id=5,
            items=[DeliveryItem(name="Reagente", quantity=30, weight=8.0, volume=4.0)],
            priority="normal", weight=8.0, volume=4.0,
        ),
    ]


@pytest.fixture
def sample_vehicles():
    """Fixture com veiculos de exemplo."""
    return [
        Vehicle(
            id=1, name="Van-001", vehicle_type=VehicleType.VAN,
            capacity_weight=150, capacity_volume=80, max_range=300,
            current_location_id=1,
        ),
        Vehicle(
            id=2, name="Van-002", vehicle_type=VehicleType.VAN,
            capacity_weight=150, capacity_volume=80, max_range=300,
            current_location_id=1,
        ),
    ]


@pytest.fixture
def sample_route(sample_locations):
    """Fixture com rota de exemplo."""
    return Route(
        id=1,
        vehicle_id=1,
        location_ids=[1, 2, 3, 4, 5],
        total_distance=25.5,
        total_time=180.0,
        total_weight=26.0,
        total_volume=13.5,
    )


@pytest.fixture
def sample_data(sample_locations, sample_deliveries, sample_vehicles):
    """Fixture com todos os dados de exemplo."""
    return {
        'locations': sample_locations,
        'deliveries': sample_deliveries,
        'vehicles': sample_vehicles,
    }
