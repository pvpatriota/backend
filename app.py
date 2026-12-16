import os

from flasgger import Swagger
from flask import Flask, jsonify, request
from flask_cors import CORS

import services
from database import db
from services import ErroDeNegocio
from swagger_template import SWAGGER_TEMPLATE

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(BASE_DIR, "database.db")
app.json.ensure_ascii = False  # mantém acentos legíveis no JSON (sem escapes \uXXXX)

CORS(app)
Swagger(app, template=SWAGGER_TEMPLATE)
db.init_app(app)


@app.errorhandler(ErroDeNegocio)
def tratar_erro_de_negocio(erro):
    return jsonify({"erro": erro.mensagem}), erro.status


def corpo_json():
    return request.get_json(silent=True) or {}


# ---------- Chamados ----------

@app.post("/chamados")
def criar_chamado():
    """Abre um novo chamado
    Cria o chamado com status "aberto" e calcula o prazo de SLA pela prioridade
    (crítica 4h, alta 1 dia, média 3 dias, baixa 5 dias).
    Clientes com contrato inativo não podem abrir chamados.
    ---
    tags: [Chamados]
    parameters:
      - in: body
        name: body
        required: true
        schema:
          $ref: '#/definitions/NovoChamado'
    responses:
      201:
        description: Chamado criado
        schema:
          $ref: '#/definitions/Chamado'
      400:
        description: Título vazio, prioridade inválida, cliente/categoria inexistente ou contrato inativo
        schema:
          $ref: '#/definitions/Erro'
    """
    chamado = services.criar_chamado(corpo_json())
    return jsonify(services.chamado_para_dict(chamado)), 201


@app.get("/chamados")
def listar_chamados():
    """Lista os chamados
    Retorna os chamados do mais recente para o mais antigo, com filtros opcionais.
    ---
    tags: [Chamados]
    parameters:
      - in: query
        name: status
        type: string
        enum: [aberto, em_andamento, resolvido, fechado]
        required: false
      - in: query
        name: cliente_id
        type: integer
        required: false
    responses:
      200:
        description: Lista de chamados
        schema:
          type: array
          items:
            $ref: '#/definitions/Chamado'
    """
    chamados = services.listar_chamados(
        status=request.args.get("status"),
        cliente_id=request.args.get("cliente_id", type=int),
    )
    return jsonify([services.chamado_para_dict(c) for c in chamados]), 200


@app.get("/chamados/atrasados")
def listar_atrasados():
    """Lista os chamados atrasados
    Chamados não resolvidos/fechados cujo prazo de SLA já venceu,
    do prazo mais antigo para o mais recente.
    ---
    tags: [Chamados]
    responses:
      200:
        description: Lista de chamados atrasados
        schema:
          type: array
          items:
            $ref: '#/definitions/Chamado'
    """
    chamados = services.listar_atrasados()
    return jsonify([services.chamado_para_dict(c) for c in chamados]), 200


@app.get("/chamados/<int:chamado_id>")
def detalhar_chamado(chamado_id):
    """Detalha um chamado
    ---
    tags: [Chamados]
    parameters:
      - in: path
        name: chamado_id
        type: integer
        required: true
    responses:
      200:
        description: Chamado encontrado
        schema:
          $ref: '#/definitions/Chamado'
      404:
        description: Chamado não encontrado
        schema:
          $ref: '#/definitions/Erro'
    """
    chamado = services.buscar_chamado(chamado_id)
    return jsonify(services.chamado_para_dict(chamado)), 200


@app.patch("/chamados/<int:chamado_id>/status")
def mudar_status(chamado_id):
    """Muda o status de um chamado
    Ao mudar para "resolvido" ou "fechado", preenche fechado_em.
    Um chamado "fechado" é final e não pode ser reaberto.
    ---
    tags: [Chamados]
    parameters:
      - in: path
        name: chamado_id
        type: integer
        required: true
      - in: body
        name: body
        required: true
        schema:
          $ref: '#/definitions/MudancaStatus'
    responses:
      200:
        description: Status atualizado
        schema:
          $ref: '#/definitions/Chamado'
      400:
        description: Status inválido ou chamado já fechado
        schema:
          $ref: '#/definitions/Erro'
      404:
        description: Chamado não encontrado
        schema:
          $ref: '#/definitions/Erro'
    """
    chamado = services.mudar_status(chamado_id, corpo_json().get("status"))
    return jsonify(services.chamado_para_dict(chamado)), 200


@app.delete("/chamados/<int:chamado_id>")
def excluir_chamado(chamado_id):
    """Exclui um chamado
    ---
    tags: [Chamados]
    parameters:
      - in: path
        name: chamado_id
        type: integer
        required: true
    responses:
      200:
        description: Chamado removido
        schema:
          $ref: '#/definitions/Mensagem'
      404:
        description: Chamado não encontrado
        schema:
          $ref: '#/definitions/Erro'
    """
    services.excluir_chamado(chamado_id)
    return jsonify({"mensagem": f"chamado {chamado_id} removido"}), 200


# ---------- Clientes ----------

@app.post("/clientes")
def criar_cliente():
    """Cadastra um cliente
    Todo cliente novo nasce com contrato "ativo".
    ---
    tags: [Clientes]
    parameters:
      - in: body
        name: body
        required: true
        schema:
          $ref: '#/definitions/NovoCliente'
    responses:
      201:
        description: Cliente criado
        schema:
          $ref: '#/definitions/Cliente'
      400:
        description: Nome ausente ou vazio
        schema:
          $ref: '#/definitions/Erro'
    """
    cliente = services.criar_cliente(corpo_json())
    return jsonify(cliente.to_dict()), 201


@app.get("/clientes")
def listar_clientes():
    """Lista os clientes
    Ordem alfabética, com filtro opcional pela situação do contrato.
    ---
    tags: [Clientes]
    parameters:
      - in: query
        name: contrato
        type: string
        enum: [ativo, inativo]
        required: false
    responses:
      200:
        description: Lista de clientes
        schema:
          type: array
          items:
            $ref: '#/definitions/Cliente'
    """
    clientes = services.listar_clientes(contrato=request.args.get("contrato"))
    return jsonify([c.to_dict() for c in clientes]), 200


@app.patch("/clientes/<int:cliente_id>/contrato")
def alterar_contrato(cliente_id):
    """Ativa ou inativa o contrato de um cliente
    Cliente com contrato inativo não pode abrir novos chamados.
    ---
    tags: [Clientes]
    parameters:
      - in: path
        name: cliente_id
        type: integer
        required: true
      - in: body
        name: body
        required: true
        schema:
          $ref: '#/definitions/MudancaContrato'
    responses:
      200:
        description: Contrato atualizado
        schema:
          $ref: '#/definitions/Cliente'
      400:
        description: Valor de contrato inválido
        schema:
          $ref: '#/definitions/Erro'
      404:
        description: Cliente não encontrado
        schema:
          $ref: '#/definitions/Erro'
    """
    cliente = services.alterar_contrato(cliente_id, corpo_json().get("contrato"))
    return jsonify(cliente.to_dict()), 200


# ---------- Categorias e dashboard ----------

@app.get("/categorias")
def listar_categorias():
    """Lista as categorias de chamado
    ---
    tags: [Categorias]
    responses:
      200:
        description: Lista de categorias em ordem alfabética
        schema:
          type: array
          items:
            $ref: '#/definitions/Categoria'
    """
    return jsonify([c.to_dict() for c in services.listar_categorias()]), 200


@app.get("/dashboard/resumo")
def resumo_dashboard():
    """Resumo para o painel
    Totais por status, total em aberto (aberto + em_andamento) e total de atrasados.
    ---
    tags: [Dashboard]
    responses:
      200:
        description: Indicadores consolidados
        schema:
          $ref: '#/definitions/Resumo'
    """
    return jsonify(services.resumo_dashboard()), 200


if __name__ == "__main__":
    app.run(debug=True)
