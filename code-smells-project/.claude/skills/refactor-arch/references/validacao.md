# Validação (Fase 3)

"Subiu e respondeu" não basta: o que foi prometido precisa ser exercitado, inclusive o caminho em que
deve ser recusado.

## Ambiente de teste

- Trabalhe numa pasta temporária fora do projeto para scripts, cópias e bancos de teste.
- Instale as dependências declaradas de forma isolada (venv, `npm ci`), sem instalar nada global.
- Use banco e serviços locais e descartáveis. Se a configuração aponta para um banco, gateway ou e-mail
  real, não execute contra ele: substitua por um local e diga o que ficou sem verificar.
- **Nunca teste na porta padrão do projeto** (3000, 5000, 8000, 8080...). São justamente as que outros
  serviços da máquina costumam ocupar, e o seu teste manda `DELETE` e escritas para quem responder.
  Sorteie uma porta livre e aplique-a na cópia (variável de ambiente ou alteração do código copiado).
- Desligue na cópia a recarga automática (reloader, watch): ela cria processos filhos que sobrevivem ao
  `kill`.
- Suba sempre por uma função que **aborta** o script se a porta não for do processo que você iniciou.
  Só imprimir o resultado de uma checagem não protege nada: o script segue em frente.

```bash
PORTA=$(python3 -c 'import socket;s=socket.socket();s.bind(("",0));print(s.getsockname()[1])')

subir() {   # uso: subir <log> <comando...>   (a aplicação precisa escutar em $PORTA)
  local log=$1; shift
  if lsof -nP -iTCP:$PORTA -sTCP:LISTEN >/dev/null; then echo "porta $PORTA ocupada"; return 1; fi
  "$@" > "$log" 2>&1 & APP_PID=$!
  for _ in $(seq 50); do
    lsof -nP -a -p $APP_PID -iTCP:$PORTA -sTCP:LISTEN >/dev/null && return 0
    kill -0 $APP_PID 2>/dev/null || break
    sleep 0.2
  done
  echo "a aplicação não subiu na porta $PORTA"; cat "$log"; kill $APP_PID 2>/dev/null; return 1
}

subir app.log <comando de inicialização> || exit 1   # nenhuma requisição antes desta linha passar
```

  Sem `lsof` (ou sem Node ou Python), use o equivalente da plataforma (`ss -ltnp`, `netstat`) com a
  mesma regra: sem confirmação, nenhuma requisição é enviada.
- Encerre somente com `kill $APP_PID`. Nada de `pkill` por nome nem de matar "quem está na porta".

## 1. Linha de base, antes de editar

Copie o projeto original para a pasta temporária, suba a cópia e exercite **todas** as rotas, com
sucesso e com os erros principais. Registre método, caminho, corpo enviado, status e formato da
resposta, num script que possa ser repetido e que receba a URL base como parâmetro. Rode com avisos de
deprecation ligados e anote os que aparecerem.

Se o original já falha em algum caso, registre: não é regressão sua, e vira finding ou observação.

## 2. Depois de refatorar

1. **Boot limpo.** Sem banco anterior e sem nenhuma variável de ambiente, a aplicação sobe. Depois,
   com as variáveis documentadas, os fluxos de admin funcionam.
2. **Repetição da linha de base**, com o token onde agora é exigido. Toda diferença precisa de um item
   `Rnn.n` que a justifique e entra em "Contract changes". Diferença sem item é regressão: corrija.
3. **Testes negativos**, um por item de segurança: sem token (401); token adulterado e expirado (401);
   usuário comum em rota de admin (403); recurso de outro usuário (403); `role` enviado no cadastro
   (ignorado); tentativa de injeção (sem efeito); senha ou hash em alguma resposta (nenhuma).
4. **Matriz de acesso contra o framework.** Liste as rotas registradas na aplicação em execução e
   compare com a matriz. Cada linha é testada sem token e com usuário comum.
5. **Concorrência.** Em cada rota que escreve em várias etapas ou que confere antes de gravar, dispare
   ao menos 10 requisições em paralelo: nenhum 5xx, e os invariantes valem (estoque não negativo, sem
   duplicata, total confere).
6. **Repetição de estado.** Repita e desfaça cada mudança de estado (cancelar, reabrir, cancelar de
   novo; excluir duas vezes). Nenhum efeito é aplicado duas vezes e nenhum valor inválido é aceito.
7. **Literais.** Para cada senha ou segredo que o relatório citou, busque o valor no projeto inteiro,
   incluindo exemplos e documentação (fora `.git`, dependências e `.claude`): zero ocorrências. Busque
   também atribuições e valores de reserva em nomes sensíveis.
8. **Documentação.** Siga o README do projeto ao pé da letra numa instalação limpa. Toda instrução
   precisa ser verdadeira, inclusive as sobre `.env`.
9. **Releitura.** Percorra o catálogo de novo sobre o código novo. Problema novo, inclusive criado pela
   própria refatoração, é corrigido e testado.

## 3. Matriz de conformidade

Uma linha para **cada** item do relatório, na ordem. Releia o texto do item antes de dar o resultado:
cada palavra dele é uma exigência. Se o item diz "todas as rotas", a evidência cobre todas; se diz "sem
valor padrão", a busca confirma que não há nenhum.

`PASS` = verificação executada e resultado observado. `FAIL` volta para a refatoração. `NÃO VERIFICADO`
vem com o motivo.

## 4. Limpeza

Encerre os processos que iniciou; apague a pasta temporária e o que a validação criou dentro do projeto
(bancos, caches, `__pycache__`). Dependências instaladas dentro do projeto que não existiam antes também
saem.
