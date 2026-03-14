from flask import Flask, render_template
from dotenv import load_dotenv

from .config import Config
from .extensions import init_extensions
from .cli import register_cli
from .routes.products import bp as products_bp
from .routes.ui import bp as ui_bp
from .routes.admin import bp as admin_bp


def create_app() -> Flask:
    load_dotenv()
    app = Flask(__name__)
    app.config.from_object(Config)

    init_extensions(app)
    register_cli(app)
    app.register_blueprint(ui_bp)
    app.register_blueprint(products_bp, url_prefix="/produtos")
    app.register_blueprint(admin_bp)

    @app.get("/")
    def root_index():
        # Garantir que a UI responde mesmo se o blueprint não for carregado por algum motivo
        return render_template("index.html")

    @app.get("/health")
    def healthcheck() -> tuple[dict[str, str], int]:
        return {"status": "ok"}, 200

    return app


app = create_app()

