import os

from flask import Flask, jsonify
from flask_cors import CORS

from database import db
from models import Categoria

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(BASE_DIR, "database.db")

CORS(app)
db.init_app(app)


@app.get("/categorias")
def listar_categorias():
    categorias = Categoria.query.order_by(Categoria.nome).all()
    return jsonify([c.to_dict() for c in categorias]), 200


if __name__ == "__main__":
    app.run(debug=True)