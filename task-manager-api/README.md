# task-manager-api

API de Task Manager em Python/Flask usada como entrada do desafio `refactor-arch`. Diferente dos outros projetos, este já possui alguma separação de camadas (`models/`, `routes/`, `services/`, `utils/`), mas ainda contém problemas arquiteturais e de qualidade.

## Como rodar

```bash
pip install -r requirements.txt
python seed.py
python app.py
```

A aplicação sobe em `http://localhost:5000`. O `seed.py` popula o banco SQLite (`tasks.db`) com usuários, categorias e tasks de exemplo — **rode-o antes do primeiro boot**, caso contrário os endpoints vão retornar listas vazias.

## Segurança e Autorização

- `POST /login` emite tokens assinados com HMAC-SHA256 (`SECRET_KEY` via ambiente) e nunca expõe `password`.
- `POST /users`, `PUT /users/<id>`, `DELETE /users/<id>`, `PUT /categories/<id>` e `DELETE /categories/<id>` exigem `@requires_admin` (`Authorization: Bearer <token>` de um usuário com papel `admin`, retornando `401` sem token e `403` para não-admins).
- `UserController.create_user` e `UserController.update_user` também validam `actor.is_admin()` como defesa em profundidade contra escalação de privilégio via `role` no corpo.
- `PUT`/`DELETE /users/<id>` rejeitam (`409`) mudanças que removeriam o último administrador ativo (rebaixar, desativar ou deletar), evitando lockout da gestão de usuários — o seed cria um único admin e reexecutá-lo apaga os dados existentes.
- A contagem de admins ativos e a mutação rodam numa seção crítica por processo (`threading.Lock`), impedindo que requisições concorrentes removam o último admin. Vale para o deployment single-process atual (dev server threaded do Flask); um deployment multi-worker exigiria serialização no banco (ex.: SQLite `BEGIN IMMEDIATE`).
