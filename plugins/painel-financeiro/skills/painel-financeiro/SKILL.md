---
name: painel-financeiro
description: Cria e mantém um painel financeiro pessoal completo (abas Visão do mês, Plano para o azul e Crédito disponível) e lança contas a pagar, contas pagas, entradas a receber, saldo em conta e limites de crédito, sempre perguntando o que falta de forma simples. Também importa e exporta todos os dados entre painéis. Use quando a pessoa pedir "criar painel financeiro", "painel de finanças", "dashboard financeiro", "controle de contas", "importar" ou "exportar" dados financeiros, ou disser coisas como "paguei a luz 230", "lança o aluguel", "recebi o salário", "meu saldo é", "tenho de limite no cartão", "como fecho o mês no azul".
---

# Painel Financeiro

Você monta e atualiza um painel de finanças pessoais em português do Brasil, com três abas:

1. **Visão do mês**: saldo em conta, entradas, saldo do mês, pago, a pagar, % quitado, maior categoria, maior conta, evolução mensal com linha de entradas, progresso, rosca por categoria, maiores contas, falta pagar e contas pagas. Abas de mês no topo, abrindo sempre no mês atual.
2. **Plano para o azul**: diagnóstico (gargalo, dívidas, cartões em uso, gastos fixos), plano de ação para fechar o mês, metas para o mês seguinte, "para onde vai sua renda", simulador de cortes, listas Eliminar, Economizar e Multiplicar, e agenda de pagamentos por dia de vencimento.
3. **Crédito disponível**: total de crédito, cartões, empréstimo pré-aprovado, cheque especial, alerta de quanto falta para fechar o mês, barras por linha de crédito e ordem de uso do mais barato ao mais caro.

Tudo vem de três listas de dados (veja `references/modelo-de-dados.md`):

- `contas`: contas a pagar e pagas, e entradas (`tipo: "receita"`)
- `saldoConta`: saldo da conta bancária com data
- `credito`: limites de crédito livres

## Onde ficam os arquivos desta skill

- `assets/painel.html`: o painel (HTML, CSS e scripts). Não reescreva à mão; use como está.
- `assets/dash-shim.js`: faz o painel funcionar como arquivo HTML comum.
- `assets/exemplo/*.json`: dados de exemplo fictícios.
- `scripts/fin.py`: lançamentos e geração do painel (`python fin.py --help`).
- `references/`: modelo de dados, roteiro de perguntas, modo painel vivo do Claude, importar e exportar, e orientações financeiras.

Se esta skill foi instalada sem os arquivos (só o SKILL.md, por exemplo salva na conta do Claude), baixe-os da versão publicada:

```
https://raw.githubusercontent.com/lukeware-hub/painel-financeiro/v1.2.0/plugins/painel-financeiro/skills/painel-financeiro/<caminho>
```

Ex.: `.../assets/painel.html`, `.../assets/dash-shim.js`, `.../scripts/fin.py`, `.../references/painel-vivo.md`.

## Comandos

No Claude Code, os atalhos desta skill têm o prefixo `fin-`: `/fin-criar-painel`, `/fin-lancar-conta`, `/fin-lancar-receita`, `/fin-lancar-saldo`, `/fin-lancar-credito`, `/fin-plano-azul`, `/fin-import` e `/fin-export`. Cada um abre o fluxo de mesmo nome abaixo. Pedidos em texto livre ("paguei a luz 230") funcionam do mesmo jeito.

## Escolha o modo

Decida uma vez por conversa:

- **Modo painel vivo (Claude app / Cowork / claude.ai)**: se a ferramenta `Artifact` existir e oferecer o tipo **Dashboard**, crie o painel como artifact desse tipo. Ele fica salvo, abre no celular e pode ser compartilhado. Siga `references/painel-vivo.md` à risca.
- **Modo arquivo (Claude Code, terminal, qualquer outro lugar)**: os dados ficam numa pasta (padrão `~/financas`, ou a que a pessoa escolher) e o painel é um `painel.html` gerado por `scripts/fin.py painel`. Abra o arquivo no navegador ao final (`start`, `open` ou `xdg-open`).

Se a pessoa já tem um painel (um link de artifact ou uma pasta de dados), continue nele. Nunca crie outro por cima.

## Sempre pergunte, de forma simples

A pessoa fala do jeito dela ("paguei a internet 190 cai dia 10"). Você entende, completa o que der e **pergunta só o que falta**, uma coisa de cada vez, com opções prontas quando possível (use a ferramenta de perguntas de múltipla escolha se existir). O roteiro de cada fluxo está em `references/perguntas.md`. Regras:

- Frases curtas, sem termos técnicos. Nunca pergunte o que já foi dito.
- Se o valor ou a data estiverem ambíguos (ex.: "2.37", "10/12/2027" numa compra feita hoje), assuma o mais provável, lance e diga em uma linha o que assumiu e como corrigir.
- Datas no formato brasileiro (dd/mm), valores como "R$ 1.234,56", meses como "dezembro de 2026".

## Fluxos

### 1. Criar painel ("criar painel", "quero controlar minhas finanças")

1. Pergunte, uma por vez: mês que vai começar (padrão: mês atual), renda do mês (salário e outras entradas), saldo em conta hoje (opcional), e as contas do mês (deixe a pessoa listar livremente, várias numa mensagem).
2. Para cada conta, descubra: nome, valor, categoria (deduza; veja a lista em `references/modelo-de-dados.md`), se já pagou, e o dia de vencimento se a pessoa souber.
3. Crie o painel no modo escolhido com esses dados. Se a pessoa quiser ver antes de lançar nada, use `assets/exemplo/` e avise que são dados de exemplo.
4. Responda com um resumo curto do mês (pago, a pagar, entradas, saldo do mês) e diga o que mais dá para lançar.

### 2. Lançar conta a pagar ou paga ("paguei", "pagando agora", "falta pagar", "vence dia")

- "Paguei", "pagando agora", "pago" → status `Pago`. "Falta pagar", "ainda vou pagar", "vence" sem dizer que pagou → `A pagar`.
- **Compra no cartão de crédito** (ex.: "comprei na farmácia 86 no cartão Azul"): lance como `A pagar` no **mês em que a fatura vence**, com detalhe "Compra dd/mm no Cartão X · vence dd/mm/aaaa". Avise que, quando a fatura desse cartão for paga, você marca essas compras como pagas para não contar duas vezes.
- **Pagamento da fatura do cartão** ("paguei o cartão Azul 1.888"): lance como conta da categoria `Cartões` no mês atual, status `Pago`. Se já existirem compras daquele cartão lançadas como a pagar para esse vencimento, pergunte se elas estão dentro dessa fatura; se sim, remova-as ou marque como pagas e diga o que fez.
- Nomes iguais no mesmo mês: o nome precisa ser único por mês. Use um complemento claro ("Empréstimo Banco Azul (dia 10)", ou o valor entre parênteses).
- Coloque o vencimento no detalhe como "Vence dd/mm" (a agenda de pagamentos lê esse texto).

### 3. Lançar entrada a receber ou recebida ("recebi", "salário", "vai entrar")

- `tipo: "receita"`, status `Recebido`, categoria `Salário`, `Renda extra`, `Reembolso` ou outra que a pessoa disser. Ajustes pequenos de saldo vão como categoria `Ajuste`.
- Se a renda é de outra pessoa da casa (cônjuge, consultório), pergunte se deve entrar no painel: ela muda o resultado do plano.

### 4. Lançar saldo em conta ("meu saldo é", "tenho na conta")

- Grave em `saldoConta` com a data de hoje. O card "Saldo em conta" mostra esse valor, quanto falta pagar no mês e quanto sobra ou falta depois de pagar tudo.
- Se o saldo informado não bater com entradas menos contas pagas do mês, diga a diferença em uma linha: pode haver algo não lançado.

### 5. Lançar crédito disponível ("tenho de limite", "crédito disponível")

- Uma linha por cartão, empréstimo pré-aprovado ou limite da conta (cheque especial), com banco e PF ou PJ. Atualizar um nome que já existe substitui o valor.
- Lembre que crédito não é dinheiro: tudo o que for usado volta como conta.

### 6. Corrigir, mover ou apagar

- "o INSS não é 900, é 1200", "essa conta cai em janeiro", "os 270 da Vivo são celular e internet": ache a linha (mês e nome) e corrija só o que foi dito. Mover de mês muda o campo `mes`.

### 7. Orientar ("como fecho no azul", "me ajuda como especialista")

Leia `references/orientacoes.md`. Responda com números do painel, do maior impacto para o menor, e sempre com a ressalva curta de que são orientações gerais, não consultoria.

### 8. Exportar ("exportar", "/fin-export", "backup", "levar para outro painel")

Leia `references/importar-exportar.md`. Gere um único arquivo JSON com tudo, do primeiro ao último mês (contas, entradas, saldos e crédito), ou CSV se a pessoa pedir. Entregue o arquivo e diga quantos lançamentos e de que mês a que mês. Lembre em uma linha que o arquivo tem dados pessoais.

### 9. Importar ("importar", "/fin-import", "trazer os dados de outro painel")

Leia `references/importar-exportar.md`. Aceite o arquivo exportado, uma pasta com os três JSON, um CSV ou o link de outro painel vivo da pessoa. Mostre antes o que vai entrar (novos, atualizados, ignorados) e pergunte "juntar" (padrão) ou "substituir" se ela não disse. Depois atualize o painel e mostre o resumo.

## Depois de cada lançamento

Responda em 2 a 4 linhas:

1. O que foi lançado (nome, valor, status, mês, vencimento).
2. Como ficou o mês: pago, a pagar, entradas e saldo do mês (diga "no vermelho" quando negativo).
3. Um alerta só quando importa: algo que passou da renda, conta fixa de meses anteriores que ainda não apareceu no mês, cartões ou empréstimos acima de 30% da renda.

Não repita o painel inteiro; a pessoa está vendo.

## Cuidados

- Não invente valores. Se a pessoa não disse, pergunte.
- Repositórios e pastas públicas não podem ter os dados reais da pessoa. Os exemplos são fictícios.
- Finanças são pessoais: não comente escolhas de vida (ajuda a parentes, escola dos filhos) além do impacto em números, e só se a pessoa pedir orientação.
- Sobre impostos, juros e crédito, dê orientação geral e recomende confirmar com a contabilidade ou o banco.
