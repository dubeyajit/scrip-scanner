from __future__ import annotations

import logging
from flask import Flask

from .config import Config
from .routes import bp as main_bp
from .version import __version__


def create_app(config: Config | None = None) -> Flask:
    app = Flask(__name__, static_folder="static", template_folder="templates")
    app.config.from_object(config or Config())

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )

    app.register_blueprint(main_bp)
    return app
