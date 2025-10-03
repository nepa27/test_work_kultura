from aiohttp import web
import aiohttp_cors
import aiohttp_jinja2
import jinja2
import os
from database import init_db
from handlers import (
    create_airplane,
    get_airplane,
    list_airplanes,
    update_airplane,
    delete_airplane,
    create_flight,
    get_flight,
    list_flights,
    update_flight,
    delete_flight,
)
import yaml


async def get_openapi_spec(request):
    with open("openapi.yaml", "r") as f:
        spec = yaml.safe_load(f)
    return web.json_response(spec)


@aiohttp_jinja2.template("swagger.html")
async def swagger_ui_handler(request):
    return {"openapi_url": "/api/openapi.json"}


async def root_handler(request):
    raise web.HTTPFound("/docs")


def create_app():
    app = web.Application()

    templates_path = os.path.join(os.path.dirname(__file__), "templates")
    aiohttp_jinja2.setup(app, loader=jinja2.FileSystemLoader(templates_path))

    app.router.add_post("/api/airplanes", create_airplane)
    app.router.add_get("/api/airplanes/{id}", get_airplane)
    app.router.add_get("/api/airplanes", list_airplanes)
    app.router.add_put("/api/airplanes/{id}", update_airplane)
    app.router.add_delete("/api/airplanes/{id}", delete_airplane)

    app.router.add_post("/api/flights", create_flight)
    app.router.add_get("/api/flights/{id}", get_flight)
    app.router.add_get("/api/flights", list_flights)
    app.router.add_put("/api/flights/{id}", update_flight)
    app.router.add_delete("/api/flights/{id}", delete_flight)

    app.router.add_get("/api/openapi.json", get_openapi_spec)

    app.router.add_get("/docs", swagger_ui_handler)
    app.router.add_get("/", root_handler)

    cors = aiohttp_cors.setup(
        app,
        defaults={
            "*": aiohttp_cors.ResourceOptions(
                allow_credentials=True,
                expose_headers="*",
                allow_headers="*",
            )
        },
    )

    for route in list(app.router.routes()):
        cors.add(route)

    async def on_startup(app):
        await init_db()

    app.on_startup.append(on_startup)

    return app


if __name__ == "__main__":
    app = create_app()
    web.run_app(app, host="127.0.0.1", port=8080)
