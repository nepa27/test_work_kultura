from typing import List, Optional, Dict, Any

import aiohttp


class APIError(Exception):
    """Кастомное исключение для API ошибок"""

    def __init__(self, message: str, status: int):
        super().__init__(message)
        self.status = status
        self.message = message

    def __str__(self):
        return f"APIError(status={self.status}, message={self.message})"


class FlightManagerClient:
    """Автоматически сгенерированный клиент для Flight Manager API"""

    def __init__(self, base_url: str = "http://localhost:8080/api"):
        self.base_url = base_url
        self.session: Optional[aiohttp.ClientSession] = None

    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()

    async def _request(self, method: str, path: str, **kwargs) -> Dict[Any, Any]:
        if not self.session:
            raise RuntimeError("Client must be used as async context manager")

        url = f"{self.base_url}{path}"
        async with self.session.request(method, url, **kwargs) as response:
            if response.status == 204:
                return {}

            response_data = await response.json()

            # Если статус не 2xx, выбрасываем кастомное исключение
            if response.status >= 400:
                error_msg = response_data.get("error", f"HTTP {response.status}")
                raise APIError(error_msg, response.status)

            return response_data

    # Airplane operations
    async def list_airplanes(self) -> List[Dict[str, Any]]:
        """Получить список всех самолетов"""
        return await self._request("GET", "/airplanes")

    async def create_airplane(
        self, model: str, capacity: int, registration: str
    ) -> Dict[str, Any]:
        """Создать новый самолет"""
        data = {"model": model, "capacity": capacity, "registration": registration}
        return await self._request("POST", "/airplanes", json=data)

    async def get_airplane(self, airplane_id: str) -> Dict[str, Any]:
        """Получить самолет по ID"""
        return await self._request("GET", f"/airplanes/{airplane_id}")

    async def update_airplane(
        self, airplane_id: str, model: str, capacity: int, registration: str
    ) -> Dict[str, Any]:
        """Обновить данные самолета"""
        data = {"model": model, "capacity": capacity, "registration": registration}
        return await self._request("PUT", f"/airplanes/{airplane_id}", json=data)

    async def delete_airplane(self, airplane_id: str) -> Dict[str, Any]:
        """Удалить самолет"""
        return await self._request("DELETE", f"/airplanes/{airplane_id}")

    # Flight operations
    async def list_flights(
        self, airplane_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Получить список всех перелетов"""
        params = {}
        if airplane_id:
            params["airplane_id"] = airplane_id
        return await self._request("GET", "/flights", params=params)

    async def create_flight(
        self,
        airplane_id: str,
        origin: str,
        destination: str,
        departure_time: str,
        arrival_time: str,
        status: str = "scheduled",
    ) -> Dict[str, Any]:
        """Создать новый перелет"""
        data = {
            "airplane_id": airplane_id,
            "origin": origin,
            "destination": destination,
            "departure_time": departure_time,
            "arrival_time": arrival_time,
            "status": status,
        }
        return await self._request("POST", "/flights", json=data)

    async def get_flight(self, flight_id: str) -> Dict[str, Any]:
        """Получить перелет по ID"""
        return await self._request("GET", f"/flights/{flight_id}")

    async def update_flight(
        self,
        flight_id: str,
        airplane_id: str,
        origin: str,
        destination: str,
        departure_time: str,
        arrival_time: str,
        status: str = "scheduled",
    ) -> Dict[str, Any]:
        """Обновить данные перелета"""
        data = {
            "airplane_id": airplane_id,
            "origin": origin,
            "destination": destination,
            "departure_time": departure_time,
            "arrival_time": arrival_time,
            "status": status,
        }
        return await self._request("PUT", f"/flights/{flight_id}", json=data)

    async def delete_flight(self, flight_id: str) -> Dict[str, Any]:
        """Удалить перелет"""
        return await self._request("DELETE", f"/flights/{flight_id}")
