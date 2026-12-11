"""Inventario de herramientas de ciberseguridad (Flask + SQLite)."""

import os
import sqlite3

from flask import Flask, g, redirect, render_template, request, url_for

CATEGORIAS = ["Escáner", "Análisis de red", "Contraseñas", "Web", "Forense", "Otra"]


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        DATABASE=os.environ.get("DATABASE", "/data/herramientas.db"),
        AUTOR=os.environ.get("AUTOR", "Adrián Gil Mateos"),
    )
    if test_config:
        app.config.update(test_config)

    def get_db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DATABASE"])
            g.db.row_factory = sqlite3.Row
            g.db.execute(
                "CREATE TABLE IF NOT EXISTS herramientas ("
                "id INTEGER PRIMARY KEY AUTOINCREMENT, "
                "nombre TEXT NOT NULL, "
                "categoria TEXT NOT NULL, "
                "descripcion TEXT NOT NULL DEFAULT '')"
            )
        return g.db

    @app.teardown_appcontext
    def close_db(_exc):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    @app.get("/health")
    def health():
        get_db().execute("SELECT 1")
        return {"status": "ok"}, 200

    @app.get("/")
    def index():
        filas = get_db().execute(
            "SELECT id, nombre, categoria, descripcion FROM herramientas ORDER BY nombre"
        ).fetchall()
        return render_template(
            "index.html",
            herramientas=filas,
            categorias=CATEGORIAS,
            autor=app.config["AUTOR"],
        )

    @app.post("/herramientas")
    def crear():
        nombre = request.form.get("nombre", "").strip()
        categoria = request.form.get("categoria", "")
        descripcion = request.form.get("descripcion", "").strip()
        if not nombre or categoria not in CATEGORIAS:
            return "Datos no válidos", 400
        db = get_db()
        db.execute(
            "INSERT INTO herramientas (nombre, categoria, descripcion) VALUES (?, ?, ?)",
            (nombre[:80], categoria, descripcion[:300]),
        )
        db.commit()
        return redirect(url_for("index"))

    @app.post("/herramientas/<int:herramienta_id>/borrar")
    def borrar(herramienta_id):
        db = get_db()
        db.execute("DELETE FROM herramientas WHERE id = ?", (herramienta_id,))
        db.commit()
        return redirect(url_for("index"))

    return app


app = create_app()
