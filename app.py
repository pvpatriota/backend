import os

from flask import Flask, jsonify, request
from flask_cors import CORS

import services
from database import db
from services import ErroDeNegocio

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(BASE_DIR, "database.db")
app.json.ensure_ascii = False  # devolve "Clínica" em vez de "Clínica"

CORS(app)
db.init_app(app)


@app.errorhandler(ErroDeNegocio)
def tratar_erro_de_negocio(erro):
    return jsonify({"erro": erro.mensagem}), erro.status


def corpo_json():
    return request.get_json(silent=True) or {}


# ---------- Chamados ----------

@app.post("/chamados")
def criar_chamado():
    chamado = services.criar_chamado(corpo_json())
    return jsonify(services.chamado_para_dict(chamado)), 201


@app.get("/chamados")
def listar_chamados():
    chamados = services.listar_chamados(
        status=request.args.get("status"),
        cliente_id=request.args.get("cliente_id", type=int),
    )
    return jsonify([services.chamado_para_dict(c) for c in chamados]), 200


@app.get("/chamados/atrasados")
def listar_atrasados():
    chamados = services.listar_atrasados()
    return jsonify([services.chamado_para_dict(c) for c in chamados]), 200


@app.get("/chamados/<int:chamado_id>")
def detalhar_chamado(chamado_id):
    chamado = services.buscar_chamado(chamado_id)
    return jsonify(services.chamado_para_dict(chamado)), 200


@app.patch("/chamados/<int:chamado_id>/status")
def mudar_status(chamado_id):
    chamado = services.mudar_status(chamado_id, corpo_json().get("status"))
    return jsonify(services.chamado_para_dict(chamado)), 200


@app.delete("/chamados/<int:chamado_id>")
def excluir_chamado(chamado_id):
    services.excluir_chamado(chamado_id)
    return jsonify({"mensagem": f"chamado {chamado_id} removido"}), 200


# ---------- Clientes ----------

@app.post("/clientes")
def criar_cliente():
    cliente = services.criar_cliente(corpo_json())
    return jsonify(cliente.to_dict()), 201


@app.get("/clientes")
def listar_clientes():
    clientes = services.listar_clientes(contrato=request.args.get("contrato"))
    return jsonify([c.to_dict() for c in clientes]), 200


@app.patch("/clientes/<int:cliente_id>/contrato")
def alterar_contrato(cliente_id):
    cliente = services.alterar_contrato(cliente_id, corpo_json().get("contrato"))
    return jsonify(cliente.to_dict()), 200


# ---------- Categorias e dashboard ----------

@app.get("/categorias")
def listar_categorias():
    return jsonify([c.to_dict() for c in services.listar_categorias()]), 200


@app.get("/dashboard/resumo")
def resumo_dashboard():
    return jsonify(services.resumo_dashboard()), 200


if __name__ == "__main__":
    app.run(debug=True)
