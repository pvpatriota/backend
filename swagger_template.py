"""Informações gerais e schemas reutilizáveis da documentação Swagger."""

SWAGGER_TEMPLATE = {
    "info": {
        "title": "Helpdesk API",
        "description": "API de gestão de chamados de suporte de TI, com cálculo de SLA, "
                       "controle de contrato de clientes e painel-resumo.",
        "version": "1.0.0",
    },
    "tags": [
        {"name": "Chamados", "description": "Abertura, consulta, mudança de status e exclusão"},
        {"name": "Clientes", "description": "Cadastro de clientes e controle de contrato"},
        {"name": "Categorias", "description": "Categorias de chamado (pré-cadastradas)"},
        {"name": "Dashboard", "description": "Indicadores consolidados"},
    ],
    "definitions": {
        "Erro": {
            "type": "object",
            "properties": {"erro": {"type": "string", "example": "cliente com contrato inativo"}},
        },
        "Mensagem": {
            "type": "object",
            "properties": {"mensagem": {"type": "string", "example": "chamado 7 removido"}},
        },
        "NovoChamado": {
            "type": "object",
            "required": ["titulo", "cliente_id", "categoria_id", "prioridade"],
            "properties": {
                "titulo": {"type": "string", "example": "Computador não liga"},
                "descricao": {"type": "string", "example": "Máquina do caixa 2 sem sinal de vídeo"},
                "cliente_id": {"type": "integer", "example": 1},
                "categoria_id": {"type": "integer", "example": 2},
                "prioridade": {"type": "string", "enum": ["baixa", "media", "alta", "critica"],
                               "example": "critica"},
            },
        },
        "Chamado": {
            "type": "object",
            "properties": {
                "id": {"type": "integer", "example": 7},
                "titulo": {"type": "string", "example": "Computador não liga"},
                "descricao": {"type": "string", "example": "Máquina do caixa 2 sem sinal de vídeo"},
                "cliente_id": {"type": "integer", "example": 1},
                "cliente_nome": {"type": "string", "example": "Padaria Pão Quente"},
                "categoria_id": {"type": "integer", "example": 2},
                "categoria_nome": {"type": "string", "example": "Hardware"},
                "prioridade": {"type": "string", "example": "critica"},
                "status": {"type": "string", "example": "aberto"},
                "aberto_em": {"type": "string", "example": "2026-12-09T20:00:00"},
                "fechado_em": {"type": "string", "example": None,
                               "description": "Preenchido ao resolver/fechar; nulo enquanto em aberto"},
                "prazo_sla": {"type": "string", "example": "2026-12-10T00:00:00"},
                "atrasado": {"type": "boolean", "example": False,
                             "description": "Calculado: não resolvido/fechado e prazo_sla vencido"},
            },
        },
        "MudancaStatus": {
            "type": "object",
            "required": ["status"],
            "properties": {
                "status": {"type": "string",
                           "enum": ["aberto", "em_andamento", "resolvido", "fechado"],
                           "example": "em_andamento"},
            },
        },
        "NovoCliente": {
            "type": "object",
            "required": ["nome"],
            "properties": {
                "nome": {"type": "string", "example": "Mercado Bom Preço"},
                "email": {"type": "string", "example": "suporte@bompreco.com"},
                "telefone": {"type": "string", "example": "(61) 3333-4004"},
            },
        },
        "Cliente": {
            "type": "object",
            "properties": {
                "id": {"type": "integer", "example": 1},
                "nome": {"type": "string", "example": "Padaria Pão Quente"},
                "email": {"type": "string", "example": "contato@paoquente.com"},
                "telefone": {"type": "string", "example": "(61) 3333-1001"},
                "contrato": {"type": "string", "example": "ativo"},
                "criado_em": {"type": "string", "example": "2026-12-09T20:00:00"},
            },
        },
        "MudancaContrato": {
            "type": "object",
            "required": ["contrato"],
            "properties": {
                "contrato": {"type": "string", "enum": ["ativo", "inativo"], "example": "inativo"},
            },
        },
        "Categoria": {
            "type": "object",
            "properties": {
                "id": {"type": "integer", "example": 1},
                "nome": {"type": "string", "example": "Rede"},
            },
        },
        "Resumo": {
            "type": "object",
            "properties": {
                "total": {"type": "integer", "example": 6},
                "por_status": {
                    "type": "object",
                    "properties": {
                        "aberto": {"type": "integer", "example": 3},
                        "em_andamento": {"type": "integer", "example": 1},
                        "resolvido": {"type": "integer", "example": 1},
                        "fechado": {"type": "integer", "example": 1},
                    },
                },
                "abertos": {"type": "integer", "example": 4,
                            "description": "aberto + em_andamento"},
                "atrasados": {"type": "integer", "example": 2},
            },
        },
    },
}
