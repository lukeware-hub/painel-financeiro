# Roteiro de perguntas

Pergunte só o que falta, uma pergunta por vez. Quando houver uma ferramenta de perguntas com opções (como `AskUserQuestion`), use-a com 2 a 4 opções curtas; a pessoa sempre pode escrever outra resposta. Sem essa ferramenta, faça a pergunta em uma linha.

## Criar painel

1. "Vamos montar seu painel. Qual mês começamos?" — opções: mês atual (recomendado), mês passado.
2. "Quanto entrou (ou vai entrar) este mês? Pode listar: salário, renda extra..." — texto livre.
3. "Quanto você tem na conta hoje?" — texto livre, opção "Pular por agora".
4. "Agora me diga as contas do mês, do jeito que vier: nome, valor e se já pagou." — texto livre, várias por mensagem.
5. Se faltar vencimento em várias contas: "Quer me dizer o dia de vencimento delas? Ajuda a montar a agenda." — opções: Sim, agora / Depois.
6. "Quer lançar também seus limites de crédito (cartões, pré-aprovado, cheque especial)?" — opções: Sim / Depois.

## Conta a pagar ou paga

Falta o quê? Pergunte nesta ordem e pare quando tiver tudo:

1. Valor: "Qual o valor?"
2. Situação, se não ficou claro: "Já pagou ou ainda vai pagar?" — opções: Já paguei / Vou pagar.
3. Forma, só se puder ser cartão: "Foi no cartão de crédito?" — opções: Não, saiu da conta / Sim, no cartão (qual?).
4. Vencimento, se for a pagar ou cartão: "Vence em que dia?"
5. Categoria só se não der para deduzir: opções com as 3 categorias mais prováveis.

## Entrada

1. "Quanto?" 2. "Já caiu ou vai cair? Em que dia?" 3. Se for de outra pessoa da casa: "Quer que essa renda entre no painel?"

## Saldo em conta

1. "Qual o saldo agora?" (a data é hoje, a não ser que a pessoa diga outra).

## Crédito

1. "Me diga os limites livres: nome do cartão ou banco e valor. Pode mandar todos de uma vez."
2. Para cada linha sem tipo claro: "Esse é cartão, empréstimo pré-aprovado ou limite da conta?"
3. Se não ficou claro: "É PF ou PJ?"

## Exemplos de entendimento sem perguntar

| A pessoa escreve | Você lança |
|---|---|
| "pagando agora CPFL 300,85 vence 14/12" | Energia · Moradia · 300,85 · Pago · "CPFL · Vence 14/12" · mês 12 |
| "falta pagar condomínio 650" | Condomínio · Moradia · 650 · A pagar |
| "pastelaria 46,79 no cartão Azul, cai 10/01/2027" | Pastelaria · Alimentação · 46,79 · A pagar · mês 2027-01 · "Compra dd/mm no Cartão Azul · vence 10/01/2027" |
| "salário desse mês 9.800" | Salário · receita · 9.800,00 · mês atual |
| "o INSS não é 900, é 1200" | editar INSS do mês: valor 1200 |
| "saldo da conta 1.240,55" | saldoConta: hoje, 1.240,55 |
