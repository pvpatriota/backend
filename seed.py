from datetime import timedelta

from app import app
from database import db
from models import Categoria, Chamado, Cliente
from services import agora, calcular_prazo_sla


def novo_chamado(titulo, descricao, cliente, categoria, prioridade, status, horas_atras):
    aberto_em = agora() - timedelta(hours=horas_atras)
    chamado = Chamado(
        titulo=titulo,
        descricao=descricao,
        cliente=cliente,
        categoria=categoria,
        prioridade=prioridade,
        status=status,
        aberto_em=aberto_em.isoformat(),
        prazo_sla=calcular_prazo_sla(aberto_em, prioridade).isoformat(),
    )
    if status in ("resolvido", "fechado"):
        chamado.fechado_em = (aberto_em + timedelta(hours=2)).isoformat()
    return chamado


with app.app_context():
    db.drop_all()
    db.create_all()

    categorias = {
        nome: Categoria(nome=nome)
        for nome in ["Rede", "Hardware", "Software", "VoIP", "Seguranca"]
    }
    db.session.add_all(categorias.values())

    hoje = agora().isoformat()
    padaria = Cliente(nome="Padaria Pão Quente", email="contato@paoquente.com",
                      telefone="(61) 3333-1001", contrato="ativo", criado_em=hoje)
    clinica = Cliente(nome="Clínica Sorriso", email="ti@clinicasorriso.com",
                      telefone="(61) 3333-2002", contrato="ativo", criado_em=hoje)
    escritorio = Cliente(nome="Lima Advocacia", email="adm@limaadv.com",
                         telefone="(61) 3333-3003", contrato="inativo", criado_em=hoje)
    db.session.add_all([padaria, clinica, escritorio])

    db.session.add_all([
        novo_chamado("Sem acesso à internet", "Link caiu na filial",
                     padaria, categorias["Rede"], "alta", "aberto", horas_atras=30),
        novo_chamado("Impressora fiscal travando", "Trava ao emitir cupom",
                     padaria, categorias["Hardware"], "media", "em_andamento", horas_atras=10),
        novo_chamado("Ramal sem tom de discagem", "Ramal da recepção mudo",
                     clinica, categorias["VoIP"], "critica", "aberto", horas_atras=6),
        novo_chamado("Instalar antivírus", "Máquinas da recepção sem proteção",
                     clinica, categorias["Seguranca"], "baixa", "aberto", horas_atras=24),
        novo_chamado("Atualizar sistema de agenda", "Versão nova disponível",
                     clinica, categorias["Software"], "media", "resolvido", horas_atras=50),
        novo_chamado("Troca de HD do servidor", "HD com setores defeituosos",
                     escritorio, categorias["Hardware"], "alta", "fechado", horas_atras=200),
    ])

    db.session.commit()
    print("Banco populado com sucesso!")