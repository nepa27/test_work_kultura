from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from database import AirplaneDB, FlightDB
from models import Airplane, Flight, FlightStatus


class Storage:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def add_airplane(self, airplane: Airplane) -> Airplane:
        db_airplane = AirplaneDB(
            id=airplane.id,
            model=airplane.model,
            capacity=airplane.capacity,
            registration=airplane.registration,
        )
        self.session.add(db_airplane)
        await self.session.flush()
        return airplane

    async def get_airplane(self, airplane_id: str) -> Optional[Airplane]:
        result = await self.session.execute(
            select(AirplaneDB).where(AirplaneDB.id == airplane_id)
        )
        db_airplane = result.scalar_one_or_none()
        if db_airplane:
            return Airplane(
                id=db_airplane.id,
                model=db_airplane.model,
                capacity=db_airplane.capacity,
                registration=db_airplane.registration,
            )
        return None

    async def get_all_airplanes(self) -> List[Airplane]:
        result = await self.session.execute(select(AirplaneDB))
        db_airplanes = result.scalars().all()
        return [
            Airplane(
                id=ap.id,
                model=ap.model,
                capacity=ap.capacity,
                registration=ap.registration,
            )
            for ap in db_airplanes
        ]

    async def update_airplane(
        self, airplane_id: str, airplane: Airplane
    ) -> Optional[Airplane]:
        result = await self.session.execute(
            select(AirplaneDB).where(AirplaneDB.id == airplane_id)
        )
        db_airplane = result.scalar_one_or_none()

        if not db_airplane:
            return None

        db_airplane.model = airplane.model
        db_airplane.capacity = airplane.capacity
        db_airplane.registration = airplane.registration

        await self.session.flush()
        return airplane

    async def delete_airplane(self, airplane_id: str) -> bool:
        result = await self.session.execute(
            select(AirplaneDB).where(AirplaneDB.id == airplane_id)
        )
        db_airplane = result.scalar_one_or_none()

        if not db_airplane:
            return False

        await self.session.delete(db_airplane)
        await self.session.flush()
        return True

    async def add_flight(self, flight: Flight) -> Flight:
        db_flight = FlightDB(
            id=flight.id,
            airplane_id=flight.airplane_id,
            origin=flight.origin,
            destination=flight.destination,
            departure_time=flight.departure_time,
            arrival_time=flight.arrival_time,
            status=flight.status.value,
        )
        self.session.add(db_flight)
        await self.session.flush()
        return flight

    async def get_flight(self, flight_id: str) -> Optional[Flight]:
        result = await self.session.execute(
            select(FlightDB).where(FlightDB.id == flight_id)
        )
        db_flight = result.scalar_one_or_none()
        if db_flight:
            return Flight(
                id=db_flight.id,
                airplane_id=db_flight.airplane_id,
                origin=db_flight.origin,
                destination=db_flight.destination,
                departure_time=db_flight.departure_time,
                arrival_time=db_flight.arrival_time,
                status=FlightStatus(db_flight.status),
            )
        return None

    async def get_all_flights(self) -> List[Flight]:
        result = await self.session.execute(select(FlightDB))
        db_flights = result.scalars().all()
        return [
            Flight(
                id=f.id,
                airplane_id=f.airplane_id,
                origin=f.origin,
                destination=f.destination,
                departure_time=f.departure_time,
                arrival_time=f.arrival_time,
                status=FlightStatus(f.status),
            )
            for f in db_flights
        ]

    async def get_flights_by_airplane(self, airplane_id: str) -> List[Flight]:
        result = await self.session.execute(
            select(FlightDB).where(FlightDB.airplane_id == airplane_id)
        )
        db_flights = result.scalars().all()
        return [
            Flight(
                id=f.id,
                airplane_id=f.airplane_id,
                origin=f.origin,
                destination=f.destination,
                departure_time=f.departure_time,
                arrival_time=f.arrival_time,
                status=FlightStatus(f.status),
            )
            for f in db_flights
        ]

    async def update_flight(self, flight_id: str, flight: Flight) -> Optional[Flight]:
        result = await self.session.execute(
            select(FlightDB).where(FlightDB.id == flight_id)
        )
        db_flight = result.scalar_one_or_none()

        if not db_flight:
            return None

        db_flight.airplane_id = flight.airplane_id
        db_flight.origin = flight.origin
        db_flight.destination = flight.destination
        db_flight.departure_time = flight.departure_time
        db_flight.arrival_time = flight.arrival_time
        db_flight.status = flight.status.value

        await self.session.flush()
        return flight

    async def delete_flight(self, flight_id: str) -> bool:
        result = await self.session.execute(
            select(FlightDB).where(FlightDB.id == flight_id)
        )
        db_flight = result.scalar_one_or_none()

        if not db_flight:
            return False

        await self.session.delete(db_flight)
        await self.session.flush()
        return True
