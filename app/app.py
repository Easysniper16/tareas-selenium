import os
import sqlite3
from functools import wraps

from flask import (Flask, abort, flash, g, redirect, render_template, request,
                   session, url_for)

USUARIO = os.getenv("APP_USER", "admin")
CLAVE = os.getenv("APP_PASS", "Admin123!")
MAX_TITULO = 100
MAX_DESCRIPCION = 300


def create_app(db_path=None):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "clave-de-desarrollo"
    app.config["DB_PATH"] = db_path or os.getenv("DB_PATH", "tareas.db")

    with sqlite3.connect(app.config["DB_PATH"]) as conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS tareas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                descripcion TEXT NOT NULL DEFAULT ''
            )"""
        )

    def get_db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DB_PATH"])
            g.db.row_factory = sqlite3.Row
        return g.db

    @app.teardown_appcontext
    def cerrar_db(_):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    def login_requerido(vista):
        @wraps(vista)
        def envoltura(*args, **kwargs):
            if not session.get("usuario"):
                return redirect(url_for("login"))
            return vista(*args, **kwargs)
        return envoltura

    def validar(titulo, descripcion):
        if not titulo:
            return "El título es obligatorio"
        if len(titulo) > MAX_TITULO:
            return f"El título no puede superar {MAX_TITULO} caracteres"
        if len(descripcion) > MAX_DESCRIPCION:
            return f"La descripción no puede superar {MAX_DESCRIPCION} caracteres"
        return None

    def listar(q=""):
        db = get_db()
        if q:
            return db.execute(
                "SELECT * FROM tareas WHERE titulo LIKE ? OR descripcion LIKE ? ORDER BY id DESC",
                (f"%{q}%", f"%{q}%"),
            ).fetchall()
        return db.execute("SELECT * FROM tareas ORDER BY id DESC").fetchall()

    @app.get("/")
    def inicio():
        return redirect(url_for("tareas"))

    @app.route("/login", methods=["GET", "POST"])
    def login():
        error = None
        if request.method == "POST":
            usuario = request.form.get("usuario", "").strip()
            clave = request.form.get("clave", "")
            if not usuario or not clave:
                error = "Usuario y contraseña son obligatorios"
            elif len(usuario) > 50 or len(clave) > 100 or usuario != USUARIO or clave != CLAVE:
                error = "Credenciales inválidas"
            else:
                session["usuario"] = usuario
                return redirect(url_for("tareas"))
        return render_template("login.html", error=error), (400 if error else 200)

    @app.post("/logout")
    def logout():
        session.clear()
        return redirect(url_for("login"))

    @app.route("/tareas", methods=["GET", "POST"])
    @login_requerido
    def tareas():
        if request.method == "POST":
            titulo = request.form.get("titulo", "").strip()
            descripcion = request.form.get("descripcion", "").strip()
            error = validar(titulo, descripcion)
            if error:
                return render_template("tareas.html", tareas=listar(), error=error,
                                       titulo=titulo, descripcion=descripcion, q=""), 400
            db = get_db()
            db.execute("INSERT INTO tareas (titulo, descripcion) VALUES (?, ?)",
                       (titulo, descripcion))
            db.commit()
            flash("Tarea creada correctamente")
            return redirect(url_for("tareas"))
        q = request.args.get("q", "").strip()
        return render_template("tareas.html", tareas=listar(q), q=q, titulo="", descripcion="")

    @app.route("/tareas/<int:tarea_id>/editar", methods=["GET", "POST"])
    @login_requerido
    def editar(tarea_id):
        db = get_db()
        tarea = db.execute("SELECT * FROM tareas WHERE id = ?", (tarea_id,)).fetchone()
        if tarea is None:
            abort(404)
        if request.method == "POST":
            titulo = request.form.get("titulo", "").strip()
            descripcion = request.form.get("descripcion", "").strip()
            error = validar(titulo, descripcion)
            if error:
                return render_template("editar.html", tarea=tarea, error=error,
                                       titulo=titulo, descripcion=descripcion), 400
            db.execute("UPDATE tareas SET titulo = ?, descripcion = ? WHERE id = ?",
                       (titulo, descripcion, tarea_id))
            db.commit()
            flash("Tarea actualizada correctamente")
            return redirect(url_for("tareas"))
        return render_template("editar.html", tarea=tarea,
                               titulo=tarea["titulo"], descripcion=tarea["descripcion"])

    @app.post("/tareas/<int:tarea_id>/eliminar")
    @login_requerido
    def eliminar(tarea_id):
        db = get_db()
        cur = db.execute("DELETE FROM tareas WHERE id = ?", (tarea_id,))
        db.commit()
        if cur.rowcount == 0:
            abort(404)
        flash("Tarea eliminada correctamente")
        return redirect(url_for("tareas"))

    @app.errorhandler(404)
    def no_encontrada(_):
        return render_template("404.html"), 404

    return app


if __name__ == "__main__":
    create_app().run(port=5000, debug=True)
