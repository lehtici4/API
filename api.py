import os
import secrets

from fastapi import Depends, FastAPI, Header, HTTPException, Query, status
from pydantic import BaseModel

# DoS: sem limite, qualquer um podia encher a lista até acabar a memória
MAX_TAREFAS = 100
MAX_TITULO = 100

# Tampering: escrita só com chave. Sem API_KEY definida, ninguém escreve
API_KEY = os.getenv("API_KEY", "")


class Tarefa(BaseModel):
    id: int
    titulo: str
    finalizado: bool = False


API = FastAPI(title="API de tarefas")
TAREFAS: dict[int, Tarefa] = {}
proximo_id = 0


def exige_chave(x_api_key: str = Header(default="")):
    if not API_KEY or not secrets.compare_digest(x_api_key, API_KEY):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "chave inválida ou ausente")


def busca(id: int) -> Tarefa:
    if id not in TAREFAS:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "tarefa não encontrada")
    return TAREFAS[id]


Titulo = Query(min_length=1, max_length=MAX_TITULO)


@API.get("/tarefas")
def listar_tarefas() -> list[Tarefa]:
    return list(TAREFAS.values())


@API.post("/tarefas", status_code=status.HTTP_201_CREATED, dependencies=[Depends(exige_chave)])
def criar_tarefa(titulo: str = Titulo) -> Tarefa:
    global proximo_id
    if len(TAREFAS) >= MAX_TAREFAS:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, f"limite de {MAX_TAREFAS} tarefas atingido")

    # id sequencial que nunca se repete, mesmo depois de apagar tarefas
    tarefa = Tarefa(id=proximo_id, titulo=titulo)
    TAREFAS[tarefa.id] = tarefa
    proximo_id += 1
    return tarefa


@API.put("/tarefas/{id}", dependencies=[Depends(exige_chave)])
def atualizar_tarefa(id: int, estado: bool, titulo: str = Titulo) -> Tarefa:
    tarefa = busca(id)
    tarefa.titulo = titulo
    tarefa.finalizado = estado
    return tarefa


@API.delete("/tarefas/{id}", dependencies=[Depends(exige_chave)])
def apagar_tarefa(id: int):
    tarefa = busca(id)
    del TAREFAS[id]
    return {"mensagem": f"tarefa '{tarefa.titulo}' apagada"}
