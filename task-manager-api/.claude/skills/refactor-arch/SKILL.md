---
name: refactor-arch
description: Analisa, audita e refatora uma aplicação para o padrão MVC em qualquer linguagem ou framework, em três fases (análise da stack, relatório de auditoria com pausa para confirmação, refatoração validada em execução). Use quando o usuário pedir auditoria de arquitetura, code smells, anti-patterns ou falhas de segurança num projeto, quiser reorganizar código legado em camadas ou MVC, ou invocar /refactor-arch, mesmo que não diga a palavra "refatorar".
---

# refactor-arch

Três fases em sequência sobre o projeto da pasta atual: **analisar**, **auditar**, **refatorar**.

O relatório da Fase 2 é um contrato. Quem avalia o trabalho vai ler cada `Recommendation` e conferir
no código se ela foi aplicada por inteiro. Uma recomendação aplicada pela metade (o guard existe, mas
com token fixo; a senha saiu do código, mas sobrou um valor padrão) conta como não aplicada. Por isso
a Fase 2 só escreve o que a Fase 3 consegue cumprir e comprovar, e a Fase 3 comprova item a item.

## Arquivos de referência

Leia cada um no começo da fase que o usa, não de memória.

| Arquivo | Fase | Conteúdo |
|---|---|---|
| `references/analise-de-projeto.md` | 1 | como detectar stack, banco, domínio e arquitetura |
| `references/catalogo-anti-patterns.md` | 2 e 3 | anti-patterns, sinais de detecção, severidade, APIs deprecated |
| `references/template-relatorio.md` | 1, 2 e 3 | formato exato das três saídas |
| `references/arquitetura-mvc.md` | 3 | camadas alvo e responsabilidades |
| `references/playbook.md` | 3 | transformações com código antes e depois |
| `references/validacao.md` | 3 | linha de base, testes, matriz de conformidade |

Escreva a prosa dos relatórios em português do Brasil, a menos que o usuário escreva em outro idioma.
Os cabeçalhos (`PHASE 1: PROJECT ANALYSIS`, `ARCHITECTURE AUDIT REPORT`, `PHASE 3: REFACTORING
COMPLETE`) e os rótulos (`File:`, `Description:`, `Impact:`, `Recommendation:`) ficam como estão no
template.

## Fase 1: análise

Somente leitura.

1. Leia `references/analise-de-projeto.md`.
2. Leia **todos** os arquivos de código, configuração, manifesto e documentação do projeto. Ignore
   dependências instaladas, artefatos gerados e a pasta `.claude/`. Auditoria por amostragem deixa
   passar justamente o que o avaliador encontra depois.
3. Imprima o bloco da Fase 1 no formato do template e siga direto para a Fase 2.

## Fase 2: auditoria

Somente leitura. Nada no projeto é criado, alterado ou executado de forma que grave arquivos.

1. Leia `references/catalogo-anti-patterns.md` e percorra **cada** entrada contra o código, mesmo as
   que parecem não se aplicar. Use busca textual para os sinais e depois leia o trecho para confirmar.
2. Para cada finding, confira o número das linhas relendo o arquivo. Linha errada derruba a confiança
   no relatório inteiro.
3. Se o projeto tem rotas HTTP, monte a **matriz de acesso**: todas as rotas, sem exceção, com o nível
   que cada uma deve exigir e o motivo. Ela pertence ao finding de autenticação/autorização. Proteger
   "as rotas sensíveis" sem listá-las é como rotas ficam abertas.
4. Escreva cada `Recommendation` como itens numerados (`R01.1`, `R01.2`, ...), cada um:
   - imperativo e concreto, sem "considere", "idealmente" ou "avaliar";
   - verificável por uma execução ou por uma busca no código;
   - atômico: uma exigência por item;
   - possível de cumprir na Fase 3. O que ficar de fora vai para "Observações", não para a
     recomendação.
   Cubra a causa inteira: se o problema é senha no código, os itens alcançam configuração, seed,
   exemplos e documentação, não só a linha apontada.
5. Agrupe ocorrências da mesma causa num único finding, listando todos os `arquivo:linhas`.
6. Ordene por severidade (CRITICAL, HIGH, MEDIUM, LOW) e imprima o relatório no formato do template,
   completo, na resposta final.
7. Termine com a pergunta exata `Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]` e
   **encerre o turno**. Não chame mais nenhuma ferramenta depois dela.

Só entre na Fase 3 quando a próxima mensagem do usuário confirmar. Qualquer outra resposta encerra
sem alterar o projeto.

## Fase 3: refatoração

Leia `references/arquitetura-mvc.md`, `references/playbook.md` e `references/validacao.md`.

1. **Linha de base, antes de editar qualquer arquivo.** Suba a aplicação original numa cópia
   temporária, numa porta sorteada (nunca a padrão do projeto), e registre a resposta de todas as rotas
   conforme `validacao.md`. Sem isso não há como afirmar que nada quebrou.
2. **Plano curto.** Estrutura de pastas alvo e, para cada item `Rnn.n`, onde será aplicado.
3. **Refatore.** Preserve o comando de inicialização, a porta padrão e os caminhos das rotas. Quando um
   item de segurança conflita com o contrato antigo, a segurança vence e a mudança é registrada.
   Não acrescente funcionalidade que nenhum finding pede: comportamento novo é onde nascem defeitos
   novos.
4. **Valide em execução** conforme `validacao.md`: boot, repetição da linha de base, testes negativos,
   concorrência, repetição de mudanças de estado, buscas por literais e releitura com o catálogo.
5. **Matriz de conformidade.** Uma linha por item `Rnn.n`, com evidência `arquivo:linha`, verificação
   executada e resultado. Item reprovado: corrija e verifique de novo.
6. **Entrega.** Atualize o README e os exemplos do projeto para o que passou a valer, apague os
   artefatos temporários e imprima o bloco da Fase 3.

Só declare `REFACTORING COMPLETE` com todos os itens CRITICAL e HIGH aprovados. Se algum não puder ser
cumprido ou verificado, diga qual e por quê, em vez de marcá-lo como feito.
