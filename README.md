# Helpdesk TI — API

API REST para gestão de chamados de suporte de TI, desenvolvida como MVP da disciplina **Desenvolvimento Full Stack Básico**.

## Sobre o projeto

Quem presta suporte de TI para vários clientes costuma perder o controle dos chamados espalhados entre WhatsApp, e-mail e ligações, sem histórico, sem categorização e sem prazo de atendimento.

Esta API centraliza os chamados e oferece:

- **Cálculo automático de SLA:** o prazo de solução é definido pela prioridade no momento da abertura.
- **Detecção de chamados atrasados:** calculada em tempo real a partir da data atual.
- **Controle de contrato do cliente:** clientes com contrato inativo não podem abrir novos chamados.
- **Painel-resumo:** totais por status, chamados em aberto e atrasados.
- **Documentação interativa** com Swagger.

O front-end que consome esta API está em: https://github.com/pvpatriota/frontend

## Tecnologias

- Python 3.11+ (desenvolvido e testado em **Python 3.14**)
- Flask
- Flask-SQLAlchemy (ORM)
- SQLite (banco de dados)
- Flask-Cors
- Flasgger (documentação Swagger)

## Instalação

### Pré-requisitos

- [Python](https://www.python.org/downloads/) 3.11 ou superior
- [Git](https://git-scm.com/)

### 1. Clonar o repositório

```bash
git clone https://github.com/pvpatriota/backend.git
cd backend
```

### 2. Criar e ativar o ambiente virtual

**Windows (PowerShell):**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

> Se aparecer o erro "a execução de scripts foi desabilitada neste sistema", execute uma única vez
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` e repita a ativação.

**Linux / macOS:**

```bash
python3 -m venv venv
source venv/bin/activate
```

Com o ambiente ativo, o terminal passa a exibir `(venv)` no início da linha.

### 3. Instalar as dependências

```bash
pip install -r requirements.txt
```

### 4. Iniciar a API

```bash
python app.py
```

A API fica disponível em **http://127.0.0.1:5000**.

### 5. (Opcional) Recriar o banco de dados

O arquivo `database.db` já vem populado com clientes, categorias e chamados de exemplo. Para apagar tudo e recriar os dados de demonstração:

```bash
python seed.py
```

> As datas dos chamados de exemplo são geradas em relação ao momento em que o seed é executado. Rodar o seed novamente atualiza os prazos de SLA e a lista de atrasados.

## Documentação (Swagger)

Com a API rodando, acesse: **http://127.0.0.1:5000/apidocs**

Cada rota traz descrição, parâmetros, estrutura de requisição e resposta e os códigos de status. O botão **Try it out** permite testar as rotas direto pelo navegador.

## Rotas

| Método | Rota | Descrição |
| --- | --- | --- |
| POST | `/chamados` | Abre um chamado (status `aberto`, SLA calculado) |
| GET | `/chamados` | Lista chamados — filtros opcionais `?status=` e `?cliente_id=` |
| GET | `/chamados/{id}` | Detalha um chamado |
| PATCH | `/chamados/{id}/status` | Muda o status de um chamado |
| DELETE | `/chamados/{id}` | Exclui um chamado |
| GET | `/chamados/atrasados` | Lista os chamados com SLA vencido |
| POST | `/clientes` | Cadastra um cliente |
| GET | `/clientes` | Lista clientes — filtro opcional `?contrato=ativo\|inativo` |
| PATCH | `/clientes/{id}/contrato` | Ativa ou inativa o contrato de um cliente |
| GET | `/categorias` | Lista as categorias de chamado |
| GET | `/dashboard/resumo` | Totais por status, em aberto e atrasados |

Os erros seguem sempre o formato `{ "erro": "mensagem" }`, com status **400** (dados inválidos) ou **404** (recurso não encontrado).

## Regras de negócio

1. **SLA (prazo de solução):** calculado na abertura a partir da prioridade — crítica 4 horas, alta 1 dia, média 3 dias, baixa 5 dias.
2. **Chamado atrasado:** não está resolvido nem fechado e o prazo de SLA já passou. O campo `atrasado` é calculado a cada resposta, não é gravado no banco.
3. **Contrato do cliente:** cliente com contrato inativo não pode abrir novos chamados; seus chamados antigos são mantidos.
4. **Ciclo de status:** `aberto` → `em_andamento` → `resolvido` → `fechado`. Ao resolver ou fechar, a data de encerramento é registrada. Um chamado **fechado** é final e não pode ser reaberto.

## Estrutura do projeto

```
backend/
├── app.py               # Rotas HTTP e documentação Swagger (docstrings)
├── services.py          # Regras de negócio: SLA, atrasados, contrato, validações
├── models.py            # Tabelas do banco (SQLAlchemy)
├── database.py          # Instância do SQLAlchemy
├── swagger_template.py  # Informações gerais e schemas do Swagger
├── seed.py              # Cria e popula o banco de dados
├── database.db          # Banco SQLite já populado
└── requirements.txt     # Dependências com versões fixadas
```

A API é organizada em camadas: as **rotas** (`app.py`) recebem a requisição e devolvem a resposta, os **serviços** (`services.py`) aplicam as regras de negócio e os **modelos** (`models.py`) acessam o banco.

## Banco de dados

Três tabelas relacionadas:

- **clientes** — nome, e-mail, telefone e situação do contrato
- **categorias** — Rede, Hardware, Software, VoIP e Seguranca
- **chamados** — título, descrição, prioridade, status, datas e prazo de SLA; cada chamado pertence a um cliente e a uma categoria
