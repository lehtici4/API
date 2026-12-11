# API de tarefas + STRIDE

Um CRUD de tarefas em FastAPI que fiz numa das primeiras aulas de DevSecOps (PUCPR, março de 2026). A primeira parte era só fazer a API funcionar e colocar num container. A segunda era olhar pra ela com o STRIDE e apontar as ameaças.

Na época eu só listei as ameaças. Voltei depois pra corrigir.

## Ameaças que encontrei

**Tampering (adulteração).** Dava pra criar, alterar e apagar tarefas sem nenhuma autenticação. Qualquer pessoa que alcançasse a API mudava os dados pelo POST, PUT e DELETE.

**Denial of Service.** A lista de tarefas não tinha limite, nem de quantidade nem de tamanho do título. Bastava um loop de POST pra encher a memória do processo.

## O que mudou

| Ameaça | Antes | Depois |
|---|---|---|
| Tampering | POST/PUT/DELETE abertos | Exigem o header `X-API-Key`. A chave vem da variável de ambiente `API_KEY` e é comparada com `secrets.compare_digest`. Sem a variável definida, ninguém escreve (falha fechada) |
| DoS | lista e títulos sem limite | no máximo 100 tarefas e títulos de 1 a 100 caracteres |

O GET continua público, porque ler a lista não altera nada.

Também corrigi alguns bugs que estavam lá desde o começo:

- O `GET /tarefas` devolvia duas tarefas fixas de exemplo em vez da lista de verdade.
- O id era a posição na lista. Depois de apagar uma tarefa, os ids mudavam e um PUT podia alterar a tarefa errada. Agora cada tarefa ganha um id que nunca se repete.
- O DELETE estava em `/tarefa/{id}` e o resto em `/tarefas`.
- O POST respondia o texto literal `"Tarefa '{titulo}' criada"` (faltou o `f` da f-string), e o DELETE tinha `t, titulo` no lugar de `t.titulo`.

O Dockerfile instalava as dependências duas vezes e rodava como root. O `requirements.txt` era um `pip freeze` do meu ambiente inteiro, com Jupyter e tudo. Agora tem só o que a API usa.

## Rodando

```bash
pip install -r requirements.txt
API_KEY=troque-isso fastapi dev api.py
```

```bash
curl -X POST "localhost:8000/tarefas?titulo=estudar%20stride" -H "X-API-Key: troque-isso"
curl localhost:8000/tarefas
```

Com Docker:

```bash
docker build -t api-tarefas .
docker run -p 8000:8000 -e API_KEY=troque-isso api-tarefas
```

## Testes

```bash
pip install -r requirements-dev.txt
pytest
```

Os testes cobrem o CRUD e as duas mitigações: escrita sem chave (ou com a chave errada) dá 401, a 101ª tarefa é recusada e um título de 10 mil caracteres também.
