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