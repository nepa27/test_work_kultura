# Flight Manager API

REST API для управления самолетами и их перелетами, построенное на aiohttp с автоматической генерацией OpenAPI спецификации и клиента.

## Установка

```bash
# Создать виртуальное окружение
python -m venv venv
source venv/bin/activate  # Linux/Mac
# или
venv\Scripts\activate  # Windows

# Установить зависимости
pip install -r requirements.txt
```

## Запуск сервера

```bash
python server.py
```

Сервер запустится на `http://localhost:8080`

## API эндпоинты

### Самолеты
- `POST /api/airplanes` - Создать самолет
- `GET /api/airplanes` - Список всех самолетов
- `GET /api/airplanes/{id}` - Получить самолет
- `PUT /api/airplanes/{id}` - Обновить самолет
- `DELETE /api/airplanes/{id}` - Удалить самолет

### Перелеты
- `POST /api/flights` - Создать перелет
- `GET /api/flights` - Список всех перелетов (опционально фильтр `?airplane_id=...`)
- `GET /api/flights/{id}` - Получить перелет
- `PUT /api/flights/{id}` - Обновить перелет
- `DELETE /api/flights/{id}` - Удалить перелет

### OpenAPI
- `GET /api/docs` - Получить OpenAPI спецификацию

## Запуск тестов

```bash
# Запустить все тесты
pytest tests/
```

## Линтеры

```bash
# Ruff - форматирование
ruff check --fix
ruff format 

# MyPy - проверка типов
mypy 
```

## Примеры запросов

### Создать самолет
```bash
curl -X POST http://localhost:8080/api/airplanes \
  -H "Content-Type: application/json" \
  -d '{
    "model": "Boeing 737",
    "capacity": 180,
    "registration": "N12345"
  }'
```

### Создать перелет
```bash
curl -X POST http://localhost:8080/api/flights \
  -H "Content-Type: application/json" \
  -d '{
    "airplane_id": "uuid-here",
    "origin": "JFK",
    "destination": "LAX",
    "departure_time": "2025-10-10T10:00:00",
    "arrival_time": "2025-10-10T15:00:00",
    "status": "scheduled"
  }'
```

### Получить все перелеты самолета
```bash
curl "http://localhost:8080/api/flights?airplane_id=uuid-here"
```
