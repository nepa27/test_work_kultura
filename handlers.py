from aiohttp import web
from models import Airplane, Flight, FlightStatus
import uuid
from storage import Storage
from database import get_db_session


async def create_airplane(request):
    data = await request.json()

    async with get_db_session() as session:
        storage = Storage(session)

        airplane = Airplane(
            id=str(uuid.uuid4()),
            model=data["model"],
            capacity=data["capacity"],
            registration=data["registration"],
        )

        result = await storage.add_airplane(airplane)
        await session.commit()
        return web.json_response(result.to_dict(), status=201)


async def get_airplane(request):
    airplane_id = request.match_info["id"]

    async with get_db_session() as session:
        storage = Storage(session)

        airplane = await storage.get_airplane(airplane_id)
        if not airplane:
            return web.json_response({"error": "Airplane not found"}, status=404)

        return web.json_response(airplane.to_dict())


async def list_airplanes(request):
    async with get_db_session() as session:
        storage = Storage(session)

        airplanes = await storage.get_all_airplanes()
        return web.json_response([a.to_dict() for a in airplanes])


async def update_airplane(request):
    airplane_id = request.match_info["id"]
    data = await request.json()

    async with get_db_session() as session:
        storage = Storage(session)

        airplane = Airplane(
            id=airplane_id,
            model=data["model"],
            capacity=data["capacity"],
            registration=data["registration"],
        )

        result = await storage.update_airplane(airplane_id, airplane)
        if not result:
            return web.json_response({"error": "Airplane not found"}, status=404)
        await session.commit()
        return web.json_response(result.to_dict())


async def delete_airplane(request):
    airplane_id = request.match_info["id"]

    async with get_db_session() as session:
        storage = Storage(session)

        if not await storage.delete_airplane(airplane_id):
            return web.json_response({"error": "Airplane not found"}, status=404)
        await session.commit()
        return web.Response(status=204)


async def create_flight(request):
    data = await request.json()

    async with get_db_session() as session:
        storage = Storage(session)

        # Проверяем существование самолета
        if not await storage.get_airplane(data["airplane_id"]):
            return web.json_response({"error": "Airplane not found"}, status=404)

        flight = Flight(
            id=str(uuid.uuid4()),
            airplane_id=data["airplane_id"],
            origin=data["origin"],
            destination=data["destination"],
            departure_time=data["departure_time"],
            arrival_time=data["arrival_time"],
            status=FlightStatus(data.get("status", "scheduled")),
        )

        result = await storage.add_flight(flight)
        await session.commit()
        return web.json_response(result.to_dict(), status=201)


async def get_flight(request):
    flight_id = request.match_info["id"]

    async with get_db_session() as session:
        storage = Storage(session)

        flight = await storage.get_flight(flight_id)
        if not flight:
            return web.json_response({"error": "Flight not found"}, status=404)

        return web.json_response(flight.to_dict())


async def list_flights(request):
    airplane_id = request.query.get("airplane_id")

    async with get_db_session() as session:
        storage = Storage(session)

        if airplane_id:
            flights = await storage.get_flights_by_airplane(airplane_id)
        else:
            flights = await storage.get_all_flights()

        return web.json_response([f.to_dict() for f in flights])


async def update_flight(request):
    flight_id = request.match_info["id"]
    data = await request.json()

    async with get_db_session() as session:
        storage = Storage(session)

        if not await storage.get_airplane(data["airplane_id"]):
            return web.json_response({"error": "Airplane not found"}, status=404)

        flight = Flight(
            id=flight_id,
            airplane_id=data["airplane_id"],
            origin=data["origin"],
            destination=data["destination"],
            departure_time=data["departure_time"],
            arrival_time=data["arrival_time"],
            status=FlightStatus(data.get("status", "scheduled")),
        )

        result = await storage.update_flight(flight_id, flight)
        if not result:
            return web.json_response({"error": "Flight not found"}, status=404)
        await session.commit()
        return web.json_response(result.to_dict())


async def delete_flight(request):
    flight_id = request.match_info["id"]

    async with get_db_session() as session:
        storage = Storage(session)

        if not await storage.delete_flight(flight_id):
            return web.json_response({"error": "Flight not found"}, status=404)
        await session.commit()
        return web.Response(status=204)
