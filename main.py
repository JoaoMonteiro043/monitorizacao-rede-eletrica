# Importar classes, bibliotecas e data e hora atuais
from fastapi import FastAPI
from pydantic import BaseModel
import sqlite3
from datetime import datetime, timezone

# Cria a aplicação FastAPI
app = FastAPI(title="Monitorizacao da Rede Eletrica")

# Nome da base de dados
DB = "database.db"

# Define a tensão nominal e os limites de classificação
TENSAO_NOMINAL = 230.0
LIMITE_SUPERIOR = TENSAO_NOMINAL * 1.10
LIMITE_INFERIOR = TENSAO_NOMINAL * 0.90
LIMITE_INTERRUPCAO = TENSAO_NOMINAL * 0.05


# Classifica a tensão recebida
def classificar_tensao(tensao):
    if tensao < LIMITE_INTERRUPCAO:
        return "interrupcao"
    elif tensao > LIMITE_SUPERIOR:
        return "sobretensao"
    elif tensao < LIMITE_INFERIOR:
        return "subtensao"
    else:
        return "normal"


# Inicia um novo evento; o fim e a duração ainda são desconhecidos
def iniciar_evento(conn, label, data_hora, tensao):
    conn.execute("""
        INSERT INTO eventos (
            tipo, inicio, fim, duracao,
            tensao_max, tensao_min, num_medicoes
        ) VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (label, data_hora, None, None, tensao, tensao, 1))


# Atualiza um evento em curso
def atualizar_evento(conn, evento, tensao):
    # Atualiza os extremos e o número de medições
    tensao_max = max(evento["tensao_max"], tensao)
    tensao_min = min(evento["tensao_min"], tensao)
    num_medicoes = evento["num_medicoes"] + 1

    conn.execute("""
        UPDATE eventos
        SET tensao_max = ?, tensao_min = ?, num_medicoes = ?
        WHERE id = ?
    """, (tensao_max, tensao_min, num_medicoes, evento["id"]))


# Termina um evento e calcula a duração em segundos
def terminar_evento(conn, evento, data_hora):
    inicio = datetime.fromisoformat(evento["inicio"])
    fim = datetime.fromisoformat(data_hora)
    duracao = (fim - inicio).total_seconds()

    conn.execute("""
        UPDATE eventos SET fim = ?, duracao = ? WHERE id = ?
    """, (data_hora, duracao, evento["id"]))


# Função principal do algoritmo de deteção de eventos
def processar_evento(conn, label, data_hora, tensao):
    # Permite aceder às colunas pelo nome
    conn.row_factory = sqlite3.Row

    # Procura um evento que ainda não terminou
    evento = conn.execute("""
        SELECT * FROM eventos WHERE fim IS NULL
        ORDER BY id DESC LIMIT 1
    """).fetchone()

    if evento is None:
        # Se não existe evento em curso, inicia um se a tensão for anómala
        if label != "normal":
            iniciar_evento(conn, label, data_hora, tensao)
    elif label == "normal":
        # A tensão voltou ao normal
        terminar_evento(conn, evento, data_hora)
    elif label == evento["tipo"]:
        # A anomalia mantém-se
        atualizar_evento(conn, evento, tensao)
    else:
        # A anomalia mudou de tipo
        terminar_evento(conn, evento, data_hora)
        iniciar_evento(conn, label, data_hora, tensao)


# Define a estrutura de uma medição recebida
class Medicao(BaseModel):
    tensao: float


# Cria as tabelas sem apagar os dados existentes
def criar_base_dados():
    with sqlite3.connect(DB) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS medicoes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                data_hora TEXT NOT NULL,
                tensao REAL NOT NULL,
                label TEXT
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS eventos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tipo TEXT NOT NULL,
                inicio TEXT NOT NULL,
                fim TEXT,
                duracao REAL,
                tensao_max REAL NOT NULL,
                tensao_min REAL NOT NULL,
                num_medicoes INTEGER NOT NULL
            )
        """)

        # Verifica se a coluna label existe nas bases de dados antigas
        colunas = conn.execute("PRAGMA table_info(medicoes)").fetchall()
        nomes_colunas = [coluna[1] for coluna in colunas]
        if "label" not in nomes_colunas:
            conn.execute("ALTER TABLE medicoes ADD COLUMN label TEXT")

        # Classifica as medições antigas que ainda não têm label
        medicoes = conn.execute(
            "SELECT id, tensao FROM medicoes WHERE label IS NULL"
        ).fetchall()
        for id_medicao, tensao in medicoes:
            label = classificar_tensao(tensao)
            conn.execute(
                "UPDATE medicoes SET label = ? WHERE id = ?",
                (label, id_medicao)
            )


# Inicializa a base de dados no arranque do servidor
criar_base_dados()


# Rota principal para testar a comunicação
@app.get("/")
def inicio():
    return {"mensagem": "Servidor operacional"}


# Recebe uma medição do Arduino ou do simulador
@app.post("/medicoes")
def guardar_medicao(medicao: Medicao):
    data_hora = datetime.now(timezone.utc).isoformat()
    label = classificar_tensao(medicao.tensao)

    with sqlite3.connect(DB) as conn:
        # Guarda a medição e a classificação
        conn.execute(
            "INSERT INTO medicoes (data_hora, tensao, label) VALUES (?, ?, ?)",
            (data_hora, medicao.tensao, label)
        )

        # Processa os eventos na mesma transação da medição
        processar_evento(conn, label, data_hora, medicao.tensao)

    # Confirma o armazenamento ao cliente
    return {"estado": "guardado", "tensao": medicao.tensao, "label": label}


# Consulta as últimas 100 medições
@app.get("/medicoes")
def consultar_medicoes():
    with sqlite3.connect(DB) as conn:
        conn.row_factory = sqlite3.Row
        dados = conn.execute(
            "SELECT * FROM medicoes ORDER BY id DESC LIMIT 100"
        ).fetchall()
    return [dict(linha) for linha in dados]


# Consulta os últimos 100 eventos, incluindo os que estão em curso
@app.get("/eventos")
def consultar_eventos():
    with sqlite3.connect(DB) as conn:
        conn.row_factory = sqlite3.Row
        dados = conn.execute(
            "SELECT * FROM eventos ORDER BY id DESC LIMIT 100"
        ).fetchall()
    return [dict(linha) for linha in dados]


# Para executar localmente:
# py -m uvicorn main:app --reload

# Para receber medições do Arduino na rede privada:
# py -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
