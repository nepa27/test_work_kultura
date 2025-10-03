from dataclasses import dataclass, asdict
from enum import Enum


class FlightStatus(str, Enum):
    SCHEDULED = "scheduled"
    IN_FLIGHT = "in_flight"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


@dataclass
class Airplane:
    id: str
    model: str
    capacity: int
    registration: str

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_db(cls, db_airplane):
        return cls(
            id=db_airplane.id,
            model=db_airplane.model,
            capacity=db_airplane.capacity,
            registration=db_airplane.registration,
        )


@dataclass
class Flight:
    id: str
    airplane_id: str
    origin: str
    destination: str
    departure_time: str
    arrival_time: str
    status: FlightStatus

    def to_dict(self):
        result = asdict(self)
        result["status"] = self.status.value
        return result

    @classmethod
    def from_db(cls, db_flight):
        return cls(
            id=db_flight.id,
            airplane_id=db_flight.airplane_id,
            origin=db_flight.origin,
            destination=db_flight.destination,
            departure_time=db_flight.departure_time,
            arrival_time=db_flight.arrival_time,
            status=FlightStatus(db_flight.status),
        )
