import pytest
import asyncio
from aiohttp.test_utils import TestClient, TestServer
import sys
import os
import uuid

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from sqlalchemy.ext.asyncio import create_async_engine
from database import Base


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture(scope="function")
async def client():
    # Используем in-memory базу для тестов
    test_db_url = "sqlite+aiosqlite:///:memory:"

    # Создаем новое engine для тестов
    test_engine = create_async_engine(test_db_url, echo=True)

    # Создаем таблицы
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

    from server import create_app

    app = create_app()

    # Переопределяем engine в приложении
    app["db_engine"] = test_engine

    server = TestServer(app)
    async with TestClient(server) as client:
        yield client

    await test_engine.dispose()


@pytest.fixture
async def api_client(client):
    base_url = f"http://{client.server.host}:{client.server.port}/api"
    from client import FlightManagerClient

    async with FlightManagerClient(base_url) as api:
        yield api


def generate_unique_registration():
    """Генерирует уникальный registration номер для тестов"""
    return f"TEST-{uuid.uuid4().hex[:8].upper()}"


class TestAirplanes:
    @pytest.mark.asyncio
    async def test_create_airplane(self, api_client):
        """Тест создания самолета"""
        registration = generate_unique_registration()
        airplane = await api_client.create_airplane(
            model="Boeing 737", capacity=180, registration=registration
        )
        assert airplane["model"] == "Boeing 737"
        assert airplane["capacity"] == 180
        assert airplane["registration"] == registration
        assert "id" in airplane

    @pytest.mark.asyncio
    async def test_get_airplane(self, api_client):
        """Тест получения самолета по ID"""
        registration = generate_unique_registration()
        created = await api_client.create_airplane(
            model="Airbus A320", capacity=150, registration=registration
        )

        airplane = await api_client.get_airplane(created["id"])
        assert airplane["id"] == created["id"]
        assert airplane["model"] == "Airbus A320"
        assert airplane["registration"] == registration

    @pytest.mark.asyncio
    async def test_list_airplanes(self, api_client):
        """Тест получения списка самолетов"""
        reg1 = generate_unique_registration()
        reg2 = generate_unique_registration()
        await api_client.create_airplane("Boeing 777", 300, reg1)
        await api_client.create_airplane("Airbus A380", 500, reg2)

        airplanes = await api_client.list_airplanes()
        assert len(airplanes) >= 2
        registrations = [a["registration"] for a in airplanes]
        assert reg1 in registrations
        assert reg2 in registrations

    @pytest.mark.asyncio
    async def test_update_airplane(self, api_client):
        """Тест обновления самолета"""
        registration = generate_unique_registration()
        created = await api_client.create_airplane("Boeing 737", 180, registration)

        updated = await api_client.update_airplane(
            created["id"],
            model="Boeing 737-800",
            capacity=189,
            registration=registration,  # Оставляем тот же registration
        )
        assert updated["model"] == "Boeing 737-800"
        assert updated["capacity"] == 189

    @pytest.mark.asyncio
    async def test_delete_airplane(self, api_client):
        """Тест удаления самолета"""
        registration = generate_unique_registration()
        created = await api_client.create_airplane("Test Plane", 100, registration)

        # Удаляем самолет
        await api_client.delete_airplane(created["id"])

        # Проверяем, что самолет удален
        try:
            await api_client.get_airplane(created["id"])
            assert False, "Airplane should have been deleted"
        except Exception as e:
            # Проверяем, что это ошибка 404
            assert hasattr(e, "status") and e.status == 404


class TestFlights:
    @pytest.mark.asyncio
    async def test_create_flight(self, api_client):
        """Тест создания рейса"""
        registration = generate_unique_registration()
        airplane = await api_client.create_airplane("Boeing 747", 400, registration)

        flight = await api_client.create_flight(
            airplane_id=airplane["id"],
            origin="JFK",
            destination="LAX",
            departure_time="2025-10-10T10:00:00",
            arrival_time="2025-10-10T15:00:00",
            status="scheduled",
        )
        assert flight["origin"] == "JFK"
        assert flight["destination"] == "LAX"
        assert flight["status"] == "scheduled"
        assert flight["airplane_id"] == airplane["id"]
        assert "id" in flight

    @pytest.mark.asyncio
    async def test_create_flight_invalid_airplane(self, api_client):
        """Тест создания рейса с несуществующим самолетом"""
        try:
            await api_client.create_flight(
                airplane_id="invalid-id",
                origin="JFK",
                destination="LAX",
                departure_time="2025-10-10T10:00:00",
                arrival_time="2025-10-10T15:00:00",
            )
            assert False, "Should have raised exception for invalid airplane"
        except Exception as e:
            # Проверяем, что это ошибка 404
            assert hasattr(e, "status") and e.status == 404

    @pytest.mark.asyncio
    async def test_get_flight(self, api_client):
        """Тест получения рейса по ID"""
        registration = generate_unique_registration()
        airplane = await api_client.create_airplane("Airbus A330", 250, registration)
        created_flight = await api_client.create_flight(
            airplane_id=airplane["id"],
            origin="CDG",
            destination="JFK",
            departure_time="2025-10-11T08:00:00",
            arrival_time="2025-10-11T18:00:00",
        )

        flight = await api_client.get_flight(created_flight["id"])
        assert flight["id"] == created_flight["id"]
        assert flight["origin"] == "CDG"
        assert flight["airplane_id"] == airplane["id"]

    @pytest.mark.asyncio
    async def test_list_flights_by_airplane(self, api_client):
        """Тест получения рейсов по airplane_id"""
        reg1 = generate_unique_registration()
        reg2 = generate_unique_registration()
        airplane1 = await api_client.create_airplane("Boeing 767", 200, reg1)
        airplane2 = await api_client.create_airplane("Airbus A321", 185, reg2)

        await api_client.create_flight(
            airplane1["id"], "ORD", "MIA", "2025-10-15T09:00:00", "2025-10-15T13:00:00"
        )
        await api_client.create_flight(
            airplane2["id"], "BER", "BCN", "2025-10-15T10:00:00", "2025-10-15T13:00:00"
        )

        flights = await api_client.list_flights(airplane_id=airplane1["id"])
        assert len(flights) == 1
        assert all(f["airplane_id"] == airplane1["id"] for f in flights)

    @pytest.mark.asyncio
    async def test_update_flight(self, api_client):
        """Тест обновления рейса"""
        registration = generate_unique_registration()
        airplane = await api_client.create_airplane("Boeing 777", 300, registration)
        created = await api_client.create_flight(
            airplane["id"],
            "LHR",
            "DXB",
            "2025-10-16T14:00:00",
            "2025-10-16T23:00:00",
            status="scheduled",
        )

        updated = await api_client.update_flight(
            created["id"],
            airplane_id=airplane["id"],
            origin="LHR",
            destination="DXB",
            departure_time="2025-10-16T15:00:00",
            arrival_time="2025-10-17T00:00:00",
            status="in_flight",
        )
        assert updated["status"] == "in_flight"
        assert updated["departure_time"] == "2025-10-16T15:00:00"

    @pytest.mark.asyncio
    async def test_delete_flight(self, api_client):
        """Тест удаления рейса"""
        registration = generate_unique_registration()
        airplane = await api_client.create_airplane("Airbus A350", 315, registration)
        created = await api_client.create_flight(
            airplane["id"], "SIN", "SYD", "2025-10-17T20:00:00", "2025-10-18T06:00:00"
        )

        # Удаляем рейс
        await api_client.delete_flight(created["id"])

        # Проверяем, что рейс удален - должен вернуть 404
        try:
            await api_client.get_flight(created["id"])
            # Если дошли сюда, значит рейс не был удален
            assert False, "Flight should have been deleted - but still exists"
        except Exception as e:
            # Проверяем, что это ошибка клиента (404)
            print(f"Exception after delete: {e}")
            # Для aiohttp клиента проверяем статус
            if hasattr(e, "status"):
                assert e.status == 404, f"Expected 404 but got {e.status}"
            else:
                # Или проверяем сообщение об ошибке
                assert "404" in str(e) or "Not Found" in str(e)


class TestErrorCases:
    @pytest.mark.asyncio
    async def test_create_airplane_duplicate_registration(self, api_client):
        """Тест создания самолета с дублирующимся registration"""
        registration = generate_unique_registration()

        # Первый самолет - должен успешно создаться
        await api_client.create_airplane("Boeing 737", 180, registration)

        # Второй самолет с тем же registration - должен вызвать ошибку
        try:
            await api_client.create_airplane("Airbus A320", 150, registration)
            assert False, "Should have raised exception for duplicate registration"
        except Exception as e:
            # Ожидаем ошибку 500 из-за нарушения уникальности
            assert hasattr(e, "status") and e.status == 500
