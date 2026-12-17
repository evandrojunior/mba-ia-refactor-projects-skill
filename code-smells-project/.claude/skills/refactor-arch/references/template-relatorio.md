# Formato das três saídas

Os blocos abaixo são o formato exato. O que está entre `<>` é preenchido; o resto é literal. A saída é
Markdown e precisa continuar legível quando salva num arquivo `.md`: os blocos de texto alinhado vão
entre cercas ```` ```text ````, como mostrado.

## Fase 1

````
```text
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      <linguagem>
Framework:     <framework e versão>
Dependencies:  <principais dependências>
Domain:        <o que o sistema faz (entidades)>
Architecture:  <como está organizado hoje>
Source files:  <n> files analyzed (<linhas> lines)
DB tables:     <tabelas>
================================
```
````

## Fase 2

````
```text
================================
ARCHITECTURE AUDIT REPORT
================================
Project: <pasta do projeto>
Stack:   <linguagem + framework>
Files:   <n> analyzed | ~<linhas> lines of code
```

## Summary
CRITICAL: <n> | HIGH: <n> | MEDIUM: <n> | LOW: <n>

## Findings

### [CRITICAL] <nome do anti-pattern> (AP-nn)
File: <arquivo:linhas>; <arquivo:linhas>
Description: <o que o código faz, com o trecho relevante>
Impact: <consequência concreta: quem consegue fazer o quê>
Recommendation:
  - R01.1 <item atômico e verificável>
  - R01.2 <item atômico e verificável>

### [HIGH] ...
Recommendation:
  - R02.1 ...

## Matriz de acesso
| Método | Rota | Hoje | Deve exigir | Motivo |
|---|---|---|---|---|

## APIs deprecated
<lista com arquivo:linha, situação (legado, deprecated ou removido) e equivalente moderno; ou
"Nenhuma encontrada" com o que foi procurado>

## Observações
<riscos fora do escopo da refatoração, se houver; senão "Nenhuma">

================================
Total: <n> findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
````

Regras:

- Número do finding e dos itens seguem a ordem do relatório (`R01.*` é o primeiro finding).
- A matriz de acesso aparece sempre que houver rotas HTTP e lista todas elas. O finding de
  autenticação tem um item que manda cumpri-la por inteiro.
- APIs deprecated encontradas também são findings, com severidade.
- Nada de texto depois da pergunta final.

## Fase 3

````
================================
PHASE 3: REFACTORING COMPLETE
================================
## New Project Structure
<árvore de pastas e arquivos>

## Recommendation compliance
| Item | Severidade | Evidência (arquivo:linha) | Verificação executada | Resultado |
|---|---|---|---|---|
| R01.1 | CRITICAL | ... | ... | PASS |

## Contract changes
| Rota | Antes | Depois | Item que exige |
|---|---|---|---|

## Como rodar
<comandos e variáveis de ambiente>

## Validation
  ✓ Application boots without errors (<como foi verificado>)
  ✓ All endpoints respond correctly (<n de n rotas>)
  ✓ Negative tests: <n de n>
  ✓ Concurrency: <o que foi disparado, quantos 5xx>
  ✓ Secret literals: <quantas ocorrências restam>
  ✓ Re-audit: <CRITICAL/HIGH restantes>
================================
````

Regras:

- Use `✗` e explique quando uma verificação falhar ou não puder ser feita.
- `PASS` exige verificação executada. Item puramente estrutural pode ter "leitura do código".
