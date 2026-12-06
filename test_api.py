import pytest
from fastapi.testclient import TestClient

import api

CHAVE = {"X-API-Key": "chave-de-teste"}


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(api, "API_KEY", "chave-de-teste")
    api.TAREFAS.clear()
    api.proximo_id = 0
    return TestClient(api.API)


def test_lista_comeca_vazia(client):
    assert client.get("/tarefas").json() == []


def test_escrever_sem_chave_da_401(client):
    assert client.post("/tarefas", params={"titulo": "x"}).status_code == 401
    assert client.post("/tarefas", params={"titulo": "x"}, headers={"X-API-Key": "errada"}).status_code == 401
    assert client.get("/tarefas").json() == []


def test_sem_api_key_configurada_ninguem_escreve(client, monkeypatch):
    monkeypatch.setattr(api, "API_KEY", "")
    assert client.post("/tarefas", params={"titulo": "x"}, headers={"X-API-Key": ""}).status_code == 401


def test_crud_completo(client):
    r = client.post("/tarefas", params={"titulo": "estudar k8s"}, headers=CHAVE)
    assert r.status_code == 201
    id = r.json()["id"]

    r = client.put(f"/tarefas/{id}", params={"titulo": "estudar k8s", "estado": True}, headers=CHAVE)
    assert r.json()["finalizado"] is True

    assert client.delete(f"/tarefas/{id}", headers=CHAVE).status_code == 200
    assert client.get("/tarefas").json() == []


def test_ids_nao_se_repetem_depois_de_apagar(client):
    a = client.post("/tarefas", params={"titulo": "a"}, headers=CHAVE).json()["id"]
    client.post("/tarefas", params={"titulo": "b"}, headers=CHAVE)
    client.delete(f"/tarefas/{a}", headers=CHAVE)
    c = client.post("/tarefas", params={"titulo": "c"}, headers=CHAVE).json()["id"]
    assert c != a
    assert sorted(t["titulo"] for t in client.get("/tarefas").json()) == ["b", "c"]


def test_tarefa_inexistente_da_404(client):
    assert client.delete("/tarefas/99", headers=CHAVE).status_code == 404


def test_limite_de_tarefas(client):
    for i in range(api.MAX_TAREFAS):
        client.post("/tarefas", params={"titulo": f"t{i}"}, headers=CHAVE)
    r = client.post("/tarefas", params={"titulo": "uma a mais"}, headers=CHAVE)
    assert r.status_code == 400


def test_titulo_gigante_e_recusado(client):
    r = client.post("/tarefas", params={"titulo": "a" * 10_000}, headers=CHAVE)
    assert r.status_code == 422
