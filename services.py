from datetime import datetime, timedelta

"""
Definicao dos prazos de SLA
   O SLA é o tempo limite definido por criticidade onde o técnico precisa dar uma resposta dentro daquele prazo. Nao necessariamente precisa ser a resolucao do problema, mas dentro daquele prazo ele precisar dar um retorno ao cliente

"""

PRAZOS_SLA = { 
    "critica": timedelta(hours=4),
    "alta": timedelta(days=1),
    "media": timedelta(days=3),
    "baixa": timedelta(days=5),
}

def agora():
    return datetime.now().replace(microsecond=0) #Pega o tempo exato da minha máquina

def calcular_prazo_sla(aberto_em, prioridade): 
    """
    Definiçao da Funcao com os parametros de aberto_em e prioridade
    """
    return aberto_em + PRAZOS_SLA[prioridade] #


from database import db
from models import Categoria, Chamado, Cliente

PRIORIDADES = tuple(PRAZOS_SLA)
STATUS_VALIDOS = ("aberto", "em_andamento", "resolvido", "fechado")
STATUS_ENCERRADOS = ("resolvido", "fechado")
CONTRATOS_VALIDOS = ("ativo", "inativo")


class ErroDeNegocio(Exception):
    """Erro de regra de negócio, com a mensagem e o status HTTP da resposta."""

    def __init__(self, mensagem, status=400):
        super().__init__(mensagem)
        self.mensagem = mensagem
        self.status = status


def buscar_ou_404(modelo, registro_id, nome):
    registro = db.session.get(modelo, registro_id)
    if registro is None:
        raise ErroDeNegocio(f"{nome} {registro_id} não encontrado", 404)
    return registro


def buscar_referencia(modelo, registro_id, nome):
    """Valida um id enviado no body (cliente_id, categoria_id): inexistente é 400."""
    registro = db.session.get(modelo, registro_id) if registro_id else None
    if registro is None:
        raise ErroDeNegocio(f"{nome} não encontrado")
    return registro


# ---------- Chamados ----------

def esta_atrasado(chamado):
    return chamado.status not in STATUS_ENCERRADOS and chamado.prazo_sla < agora().isoformat()


def chamado_para_dict(chamado):
    dados = chamado.to_dict()
    dados["atrasado"] = esta_atrasado(chamado)
    return dados


def criar_chamado(dados):
    titulo = (dados.get("titulo") or "").strip()
    if not titulo:
        raise ErroDeNegocio("o campo 'titulo' é obrigatório")

    prioridade = dados.get("prioridade")
    if prioridade not in PRIORIDADES:
        raise ErroDeNegocio(f"prioridade inválida; use: {', '.join(PRIORIDADES)}")

    cliente = buscar_referencia(Cliente, dados.get("cliente_id"), "cliente")
    if cliente.contrato == "inativo":
        raise ErroDeNegocio("cliente com contrato inativo")

    categoria = buscar_referencia(Categoria, dados.get("categoria_id"), "categoria")

    aberto_em = agora()
    chamado = Chamado(
        titulo=titulo,
        descricao=dados.get("descricao", ""),
        cliente=cliente,
        categoria=categoria,
        prioridade=prioridade,
        status="aberto",
        aberto_em=aberto_em.isoformat(),
        prazo_sla=calcular_prazo_sla(aberto_em, prioridade).isoformat(),
    )
    db.session.add(chamado)
    db.session.commit()
    return chamado


def listar_chamados(status=None, cliente_id=None):
    consulta = Chamado.query
    if status:
        consulta = consulta.filter_by(status=status)
    if cliente_id:
        consulta = consulta.filter_by(cliente_id=cliente_id)
    return consulta.order_by(Chamado.aberto_em.desc()).all()


def buscar_chamado(chamado_id):
    return buscar_ou_404(Chamado, chamado_id, "chamado")


def listar_atrasados():
    chamados = Chamado.query.order_by(Chamado.prazo_sla).all()
    return [c for c in chamados if esta_atrasado(c)]


def mudar_status(chamado_id, novo_status):
    chamado = buscar_chamado(chamado_id)
    if chamado.status == "fechado":
        raise ErroDeNegocio("chamado fechado não pode ser reaberto")
    if novo_status not in STATUS_VALIDOS:
        raise ErroDeNegocio(f"status inválido; use: {', '.join(STATUS_VALIDOS)}")

    chamado.status = novo_status
    chamado.fechado_em = agora().isoformat() if novo_status in STATUS_ENCERRADOS else None
    db.session.commit()
    return chamado


def excluir_chamado(chamado_id):
    chamado = buscar_chamado(chamado_id)
    db.session.delete(chamado)
    db.session.commit()


# ---------- Clientes e categorias ----------

def criar_cliente(dados):
    nome = (dados.get("nome") or "").strip()
    if not nome:
        raise ErroDeNegocio("o campo 'nome' é obrigatório")

    cliente = Cliente(
        nome=nome,
        email=dados.get("email", ""),
        telefone=dados.get("telefone", ""),
        contrato="ativo",
        criado_em=agora().isoformat(),
    )
    db.session.add(cliente)
    db.session.commit()
    return cliente


def listar_clientes(contrato=None):
    consulta = Cliente.query
    if contrato:
        consulta = consulta.filter_by(contrato=contrato)
    return consulta.order_by(Cliente.nome).all()


def alterar_contrato(cliente_id, contrato):
    cliente = buscar_ou_404(Cliente, cliente_id, "cliente")
    if contrato not in CONTRATOS_VALIDOS:
        raise ErroDeNegocio("contrato inválido; use: ativo, inativo")
    cliente.contrato = contrato
    db.session.commit()
    return cliente


def listar_categorias():
    return Categoria.query.order_by(Categoria.nome).all()


# ---------- Dashboard ----------

def resumo_dashboard():
    chamados = Chamado.query.all()
    por_status = {status: 0 for status in STATUS_VALIDOS}
    for chamado in chamados:
        por_status[chamado.status] += 1

    return {
        "total": len(chamados),
        "por_status": por_status,
        "abertos": por_status["aberto"] + por_status["em_andamento"],
        "atrasados": sum(1 for c in chamados if esta_atrasado(c)),
    }