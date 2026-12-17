# Playbook de refatoração

Os exemplos usam uma biblioteca (livros, leitores, empréstimos) para mostrar a transformação. Aplique
a mesma forma na linguagem e no domínio do projeto.

1. Segredos fora do código
2. Consultas parametrizadas
3. God file em camadas
4. Hash de senha
5. Token assinado e guard
6. Regra de negócio fora do handler, dependências injetadas
7. Transação segura sob concorrência
8. N+1
9. Validação e erros centralizados
10. Histórico protegido contra exclusão
11. APIs deprecated
12. Constantes e nomes

## 1. Segredos fora do código (AP-01)

Antes:
```python
SECRET_KEY = "biblioteca-2019"
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin")
```
```js
const config = { jwtKey: process.env.JWT_KEY || 'dev-key', adminPassword: process.env.ADMIN_PASSWORD || '123' };
```

Depois:
```python
SECRET_KEY = os.getenv("SECRET_KEY") or secrets.token_urlsafe(32)   # aleatória: avise no log
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD")                        # None => sem admin

def seed_admin(users):
    if not ADMIN_PASSWORD:
        log.warning("ADMIN_PASSWORD não definida: nenhum admin foi criado")
        return
    users.create("admin", hash_password(ADMIN_PASSWORD), role="admin")
```
```js
const config = {
  secretKey: process.env.SECRET_KEY || crypto.randomBytes(32).toString('hex'),
  adminPassword: process.env.ADMIN_PASSWORD || null,
};
```

`getenv(nome, literal)` e `env.X || 'literal'` continuam sendo segredo no código. Contas de exemplo que
o seed cria sem variável recebem `secrets.token_urlsafe(32)` como senha, nunca impressa. Exemplos de
requisição usam marcador (`@adminPassword = <defina>`), e `.env.example` traz a variável **vazia**.

## 2. Consultas parametrizadas (AP-02)

Antes:
```python
cur.execute("SELECT * FROM livros WHERE titulo LIKE '%" + termo + "%' ORDER BY " + ordem)
```

Depois:
```python
ORDENS = {"titulo": "titulo", "ano": "ano"}
cur.execute(
    f"SELECT * FROM livros WHERE titulo LIKE ? ORDER BY {ORDENS.get(ordem, 'titulo')}",
    (f"%{termo}%",),
)
```
```js
db.all('SELECT * FROM livros WHERE titulo LIKE ?', [`%${termo}%`]);
```

## 3. God file em camadas (AP-03)

Antes:
```js
class Sistema {
  constructor() { this.db = new Database(':memory:'); }
  rotas(app) {
    app.post('/emprestimos', (req, res) => { /* valida, calcula multa, grava, responde */ });
  }
}
```

Depois:
```js
// routes/emprestimos.js
module.exports = (ctrl, auth) => express.Router().post('/', auth.required, ctrl.criar);
// controllers/emprestimoController.js
module.exports = (service) => ({
  criar: async (req, res) => res.status(201).json(await service.emprestar(req.user.id, req.body)),
});
// services/emprestimoService.js   -> regra e transação
// models/emprestimoModel.js       -> SQL
// app.js                          -> cria db, models, services, controllers, rotas
```

No Express 4, erro em handler `async` não chega sozinho ao middleware de erro: envolva com
`const wrap = fn => (req, res, next) => fn(req, res, next).catch(next);`.

## 4. Hash de senha (AP-06)

Antes:
```python
senha_hash = hashlib.md5(senha.encode()).hexdigest()
```

Depois (Flask já traz o werkzeug):
```python
from werkzeug.security import generate_password_hash, check_password_hash
senha_hash = generate_password_hash(senha)
ok = check_password_hash(senha_hash, senha)
```
Node, sem dependência nova:
```js
const scrypt = util.promisify(crypto.scrypt);
async function hashPassword(plain) {
  const salt = crypto.randomBytes(16);
  return `${salt.toString('hex')}:${(await scrypt(plain, salt, 64)).toString('hex')}`;
}
async function verifyPassword(plain, stored) {
  const [salt, hash] = stored.split(':');
  const candidate = await scrypt(plain, Buffer.from(salt, 'hex'), 64);
  return crypto.timingSafeEqual(candidate, Buffer.from(hash, 'hex'));
}
```

## 5. Token assinado e guard (AP-05)

Antes:
```js
if (req.headers.authorization !== 'Bearer token-admin') return res.sendStatus(401);
```
```python
@bp.post("/leitores")
def criar_leitor():
    return service.criar(**request.json)   # aceita {"role": "admin"} de qualquer um
```

Depois:
```js
const sign = (data) => crypto.createHmac('sha256', config.secretKey).update(data).digest('base64url');

function issueToken(user) {
  const body = Buffer.from(JSON.stringify({ sub: user.id, exp: Date.now() + TTL_MS })).toString('base64url');
  return `${body}.${sign(body)}`;
}

function readToken(token = '') {
  const [body, signature] = token.split('.');
  if (!body || !signature) return null;
  const expected = Buffer.from(sign(body));
  const received = Buffer.from(signature);
  if (expected.length !== received.length || !crypto.timingSafeEqual(expected, received)) return null;
  const claims = JSON.parse(Buffer.from(body, 'base64url'));
  return claims.exp > Date.now() ? claims : null;
}
```
O guard lê o token, **busca o usuário no banco** (existe, ativo) e usa o papel de lá.

```python
from itsdangerous import URLSafeTimedSerializer, BadData   # já vem com o Flask

def require_admin(view):
    @wraps(view)
    def guarded(*args, **kwargs):
        user = current_user()          # 401 se não houver token válido
        if user.role != "admin":
            abort(403)
        return view(*args, **kwargs)
    return guarded

@bp.post("/leitores")                  # cadastro público
def criar_leitor():
    data = validate_leitor(request.get_json(silent=True))
    return service.criar(nome=data["nome"], email=data["email"], senha=data["senha"], role="leitor"), 201
```
Mudar papel é uma operação separada, só de admin. Recurso com dono:
`if emprestimo.leitor_id != user.id and user.role != "admin": abort(403)`.

Se a aplicação não tinha login, crie o endpoint: sem ele, proteger rotas as torna inalcançáveis.

## 6. Regra fora do handler, dependências injetadas (AP-08, AP-09)

Antes:
```python
db = sqlite3.connect("biblioteca.db", check_same_thread=False)   # global

@app.post("/devolucoes")
def devolver():
    emprestimo = db.execute("SELECT ...").fetchone()
    dias = (date.today() - emprestimo["prazo"]).days
    multa = dias * 0.5 if dias > 0 else 0
```

Depois:
```python
class EmprestimoService:
    def __init__(self, emprestimos, calendario):
        self.emprestimos, self.calendario = emprestimos, calendario

    def devolver(self, emprestimo_id):
        emprestimo = self.emprestimos.buscar(emprestimo_id)
        atraso = max((self.calendario.hoje() - emprestimo.prazo).days, 0)
        return self.emprestimos.encerrar(emprestimo_id, multa=atraso * MULTA_DIARIA)
```
A conexão é aberta por requisição (`flask.g` e `teardown_appcontext`) e a composição acontece na
factory.

## 7. Transação segura sob concorrência (AP-10)

Antes, com uma conexão compartilhada:
```js
await db.run('BEGIN');                    // segunda requisição: "cannot start a transaction within a transaction"
const livro = await db.get('SELECT estoque FROM livros WHERE id = ?', [id]);
if (livro.estoque > 0) await db.run('UPDATE livros SET estoque = estoque - 1 WHERE id = ?', [id]);
await db.run('COMMIT');
```

Depois, fila de transações e escrita condicional:
```js
let queue = Promise.resolve();
function transaction(work) {
  const result = queue.then(async () => {
    await db.run('BEGIN IMMEDIATE');
    try { const value = await work(); await db.run('COMMIT'); return value; }
    catch (error) { await db.run('ROLLBACK'); throw error; }
  });
  queue = result.catch(() => {});
  return result;
}

await transaction(async () => {
  const { changes } = await db.run('UPDATE livros SET estoque = estoque - 1 WHERE id = ? AND estoque > 0', [id]);
  if (!changes) throw new HttpError(409, 'Sem estoque');
});
```
Escritas fora da fila, na mesma conexão, entram na transação em andamento e somem num rollback: todas
passam pela fila. Com pool (Postgres, MySQL), use uma conexão dedicada por transação. No Python, uma
conexão por requisição, `BEGIN IMMEDIATE` no SQLite e a mesma escrita condicional.

Unicidade: restrição `UNIQUE` no banco e erro traduzido para 409; "consultar antes de inserir" não
resiste a requisições paralelas.

## 8. N+1 (AP-12)

Antes:
```python
for emprestimo in Emprestimo.query.all():
    emprestimo.livro = Livro.query.get(emprestimo.livro_id)
```

Depois:
```python
stmt = select(Emprestimo).options(joinedload(Emprestimo.livro))
emprestimos = db.session.scalars(stmt).all()
```
Em SQL puro, um `JOIN` e agrupamento em memória.

## 9. Validação e erros centralizados (AP-13, AP-14, AP-15)

Antes:
```python
try:
    qtd = request.json["quantidade"]        # KeyError, texto ou -3 passam
    ...
except Exception as e:
    return {"erro": str(e)}, 500
```

Depois:
```python
def positive_int(data, field):
    value = data.get(field)
    if type(value) is not int or value <= 0:
        raise ValidationError(f"{field} deve ser um inteiro maior que zero")
    return value

@app.errorhandler(ValidationError)
def invalid(error):
    return {"erro": str(error)}, 400

@app.errorhandler(Exception)
def unexpected(error):
    if isinstance(error, HTTPException):
        return {"erro": error.description}, error.code
    app.logger.exception(error)
    return {"erro": "Erro interno"}, 500
```
No Express, um único middleware `(err, req, res, next)` registrado por último, que também trata JSON
malformado (`err.type === 'entity.parse.failed'` → 400).

## 10. Histórico protegido contra exclusão (AP-16)

Antes:
```sql
FOREIGN KEY (leitor_id) REFERENCES leitores(id) ON DELETE CASCADE   -- apaga os empréstimos junto
```

Depois:
```python
if emprestimos.existem_para(leitor_id):
    raise Conflict("Leitor tem empréstimos; desative em vez de excluir")   # 409
```
Ou coluna `ativo` e exclusão lógica. Cascata só para dados que não têm sentido sem o pai e não são
histórico.

## 11. APIs deprecated (AP-17)

Antes:
```python
criado_em = datetime.utcnow()
livro = Livro.query.get(id)
```

Depois:
```python
criado_em = datetime.now(timezone.utc)
livro = db.session.get(Livro, id)
```
Datas com e sem fuso não se comparam: se o banco devolve datas sem fuso, converta num ponto só antes de
comparar.

## 12. Constantes e nomes (AP-18, AP-19)

Antes:
```js
if (u.t === 2 && d > 14) f = d * 0.5;
```

Depois:
```js
const ROLE_STUDENT = 2, LOAN_DAYS = 14, DAILY_FINE = 0.5;
if (user.type === ROLE_STUDENT && days > LOAN_DAYS) fine = days * DAILY_FINE;
```
Campos da API mantêm o nome externo; renomeie só dentro do código.
