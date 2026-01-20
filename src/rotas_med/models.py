"""Modelos de dados para o sistema de otimizacao de rotas."""

from dataclasses import dataclass, field, asdict
from typing import List, Optional
from enum import Enum
from datetime import time, datetime


class VehicleType(Enum):
    """Tipos de veiculo."""
    CAR = "car"
    VAN = "van"
    TRUCK = "truck"
    AMBULANCE = "ambulance"
    MOTORCYCLE = "motorcycle"


@dataclass
class Location:
    """Representa uma localizacao geografica."""
    id: int
    name: str
    latitude: float
    longitude: float
    priority: str = "normal"
    address: Optional[str] = None
    phone: Optional[str] = None
    notes: Optional[str] = None
    
    def __post_init__(self):
        """Validar dados apos inicializacao."""
        if not -90 <= self.latitude <= 90:
            raise ValueError("Latitude deve estar entre -90 e 90")
        if not -180 <= self.longitude <= 180:
            raise ValueError("Longitude deve estar entre -180 e 180")
        if self.priority not in ["critical", "high", "normal", "low"]:
            raise ValueError("Prioridade invalida")
    
    def to_dict(self):
        """Converter para dicionario."""
        return asdict(self)
    
    def __eq__(self, other):
        """Igualdade baseada em ID."""
        if isinstance(other, Location):
            return self.id == other.id
        return False
    
    def __hash__(self):
        """Hash baseado em ID."""
        return hash(self.id)


@dataclass
class DeliveryItem:
    """Item de uma entrega."""
    name: str
    quantity: int
    weight: float
    volume: float
    description: Optional[str] = None


@dataclass
class Delivery:
    """Representa uma entrega."""
    id: int
    location_id: int
    priority: str = "normal"
    weight: float = 0.0
    volume: float = 0.0
    items: List[DeliveryItem] = field(default_factory=list)
    time_window_start: Optional[time] = None
    time_window_end: Optional[time] = None
    notes: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    status: str = "pending"
    
    def __post_init__(self):
        """Validar dados."""
        if self.priority not in ["critical", "high", "normal", "low"]:
            raise ValueError("Prioridade invalida")
        if self.status not in ["pending", "assigned", "in_transit", "completed", "failed"]:
            raise ValueError("Status invalido")
    
    def add_item(self, item: DeliveryItem):
        """Adicionar item a entrega."""
        self.items.append(item)
        self.weight += item.weight
        self.volume += item.volume
    
    def get_total_items(self) -> int:
        """Obter quantidade total de itens."""
        return sum(item.quantity for item in self.items)
    
    def has_time_window(self) -> bool:
        """Verificar se tem janela de tempo."""
        return self.time_window_start is not None and self.time_window_end is not None
    
    def to_dict(self):
        """Converter para dicionario."""
        data = asdict(self)
        data["items"] = [asdict(item) for item in self.items]
        return data


@dataclass
class Vehicle:
    """Representa um veiculo de entrega."""
    id: int
    name: str
    vehicle_type: VehicleType
    capacity_weight: float
    capacity_volume: float
    max_range: float
    current_location_id: int
    available: bool = True
    notes: Optional[str] = None
    
    def __post_init__(self):
        """Validar dados."""
        if self.capacity_weight <= 0:
            raise ValueError("Capacidade de peso deve ser positiva")
        if self.capacity_volume <= 0:
            raise ValueError("Capacidade de volume deve ser positiva")
        if self.max_range <= 0:
            raise ValueError("Autonomia deve ser positiva")
    
    def can_carry(self, weight: float, volume: float) -> bool:
        """Verificar se pode carregar."""
        return weight <= self.capacity_weight and volume <= self.capacity_volume
    
    def can_reach(self, distance: float) -> bool:
        """Verificar se pode alcancar distancia."""
        return distance <= self.max_range
    
    def to_dict(self):
        """Converter para dicionario."""
        data = asdict(self)
        data["vehicle_type"] = self.vehicle_type.value
        return data


@dataclass
class Route:
    """Representa uma rota otimizada."""
    id: int
    vehicle_id: int
    delivery_ids: List[int] = field(default_factory=list)
    location_ids: List[int] = field(default_factory=list)
    total_distance: float = 0.0
    total_time: float = 0.0
    fitness_score: float = float('inf')
    constraints_met: bool = True
    total_weight: float = 0.0
    total_volume: float = 0.0
    created_at: datetime = field(default_factory=datetime.now)
    status: str = "pending"
    
    def add_delivery(self, delivery_id: int, location_id: int):
        """Adicionar entrega a rota."""
        if delivery_id not in self.delivery_ids:
            self.delivery_ids.append(delivery_id)
        if location_id not in self.location_ids:
            self.location_ids.append(location_id)
    
    def get_number_of_deliveries(self) -> int:
        """Obter numero de entregas."""
        return len(self.delivery_ids)
    
    def get_efficiency_ratio(self) -> float:
        """Obter razao de eficiencia (entregas/km)."""
        if self.total_distance == 0:
            return 0.0
        return self.get_number_of_deliveries() / self.total_distance
    
    def to_dict(self):
        """Converter para dicionario."""
        return asdict(self)
    
    def __lt__(self, other):
        """Comparacao por fitness."""
        if isinstance(other, Route):
            return self.fitness_score < other.fitness_score
        return False
