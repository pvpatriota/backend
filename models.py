from database import db


class Cliente(db.Model):
    __tablename__ = "clientes"

    """
    Criaçao da Tabela Cliente, com campo ID sendo a chave primaria e do tipo inteiro e os demais campos como tipo string.
    """

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String, nullable=False)
    email = db.Column(db.String)
    telefone = db.Column(db.String)
    contrato = db.Column(db.String, nullable=False, default="ativo")
    criado_em = db.Column(db.String, nullable=False)

    def to_dict(self):
        """
        Transforma os campos abaixo em uma resposta do tipo dicionário. O que seria isso? Seria uma estrutura de dados considerada como chave e valor, ou seja, a chave se comporta como um índice que vai retornar o valor que esta associado a aquela chave.
        Isso é útil quando for colocar essa tabela na API
        o self é usado para fazer a autoreferencia aos campos da classe, ou seja, pegar o id que foi definido na classe
        """
        return {
            "id": self.id,
            "nome": self.nome,
            "email": self.email,
            "telefone": self.telefone,
            "contrato": self.contrato,
            "criado_em": self.criado_em,
        }


class Categoria(db.Model):
    __tablename__ = "categorias"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String, nullable=False, unique=True)

    def to_dict(self):
        return {"id": self.id, "nome": self.nome}


class Chamado(db.Model):
    __tablename__ = "chamados"

    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String, nullable=False)
    descricao = db.Column(db.String)
    cliente_id = db.Column(db.Integer, db.ForeignKey("clientes.id"), nullable=False)
    categoria_id = db.Column(db.Integer, db.ForeignKey("categorias.id"), nullable=False)
    prioridade = db.Column(db.String, nullable=False)
    status = db.Column(db.String, nullable=False, default="aberto")
    aberto_em = db.Column(db.String, nullable=False)
    fechado_em = db.Column(db.String)
    prazo_sla = db.Column(db.String, nullable=False)

    cliente = db.relationship("Cliente")
    categoria = db.relationship("Categoria")

    def to_dict(self):
        return {
            "id": self.id,
            "titulo": self.titulo,
            "descricao": self.descricao,
            "cliente_id": self.cliente_id,
            "cliente_nome": self.cliente.nome,
            "categoria_id": self.categoria_id,
            "categoria_nome": self.categoria.nome,
            "prioridade": self.prioridade,
            "status": self.status,
            "aberto_em": self.aberto_em,
            "fechado_em": self.fechado_em,
            "prazo_sla": self.prazo_sla,
        }