import aiohttp_jinja2
import jinja2
import os


def setup_swagger(app):
    templates_path = os.path.join(os.path.dirname(__file__), "templates")
    aiohttp_jinja2.setup(app, loader=jinja2.FileSystemLoader(templates_path))

    app.router.add_get("/docs", swagger_ui_handler)


async def swagger_ui_handler(request):
    return aiohttp_jinja2.render_template(
        "swagger.html", request, {"openapi_url": "/api/openapi.json"}
    )
