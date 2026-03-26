from fastapi import FastAPI
from pydantic import BaseModel

class Tarefa(BaseModel):
    id: int
    titulo: str
    finalizado: bool = False

API = FastAPI()
TAREFAS =[]

@API.get('/tarefas')
def tarefas():
    return [
        Tarefa(id=0, titulo="Tarefa teste"),
        Tarefa(id=1, titulo="Tarefa teste2"),
    ]

@API.post('/tarefas')
def criar_tarefa(titulo: str):
    tarefa_nova = Tarefa(id=len(TAREFAS), titulo=titulo)
    TAREFAS.append(tarefa_nova)
    return "Tarefa '{titulo}' criada"

@API.delete('/tarefa/{id}')
def apagar_tarefa(id: int):
    if len(TAREFAS) > 0 and id < len(TAREFAS):
        t = TAREFAS.pop(id)

        return f"Tarefa '{t, titulo}' foi apagada"
    

@API.put('/tarefas/{id}')
def atualizar_tarefa(id: int, titulo: str, estado: bool):
    if len(TAREFAS)> 0 and id < len(TAREFAS):
        TAREFAS[id].titulo = titulo
        TAREFAS[id].finalizado = estado
        return f"tarefa atualizada"
    return "Tarefa não encontrada"

@API.get('/')
def root():
    return "OK"

@API.get('/autor')
def autor():
    return "Leticia Vieira"
