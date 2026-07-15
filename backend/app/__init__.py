import os

from dotenv import load_dotenv
from flask import Flask
from flask_cors import CORS

load_dotenv()


def create_app():
    app = Flask(__name__)

    cors_origins = os.environ.get("CORS_ORIGINS", "*")
    origins = cors_origins.split(",") if cors_origins != "*" else "*"
    CORS(app, resources={r"/api/*": {"origins": origins}})

    from .db import init_db
    init_db()

    from .routes import api
    app.register_blueprint(api)

    @app.get("/api/health")
    def health():
        return {"status": "ok"}

    return app
