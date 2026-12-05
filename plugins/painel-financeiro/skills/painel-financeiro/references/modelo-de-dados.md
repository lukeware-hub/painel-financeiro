# Modelo de dados

O painel lê três listas. No modo arquivo cada uma é um JSON na pasta de dados; no modo painel vivo cada uma é um arquivo anexado ao artifact e ligado a um dataset com o mesmo id.

| Lista        | Arquivo             | Dataset id   |
|--------------|---------------------|--------------|
| Contas       | `contas.json`       | `contas`     |
| Saldo        | `saldo_conta.json`  | `saldoConta` |
| Crédito      | `credito.json`      | `credito`    |

## contas

Uma linha por conta ou entrada.

```json
{"mes": "2026-12", "item": "Aluguel", "categoria": "Moradia", "status": "Pago", "valor": 1800.00, "detalhe": "Vence 05/12"}
{"mes": "2026-12", "item": "Salário", "categoria": "Salário", "status": "Recebido", "valor": 9800.00, "detalhe": "", "tipo": "receita"}
```

| Campo       | Regra |
|-------------|-------|
| `mes`       | `AAAA-MM`. Mês em que a conta pesa no orçamento. Compra no cartão vai no mês do vencimento da fatura. |
| `item`      | Nome curto que a pessoa reconhece. **Único dentro do mês** (o painel acha cada valor por `mes` + `item`). |
| `categoria` | Contas: `Moradia`, `Alimentação`, `Saúde`, `Educação`, `Transporte`, `Cartões`, `Empréstimos`, `Impostos`, `Trabalho`, `Família`, `Lazer`, `Outros`. Entradas: `Salário`, `Renda extra`, `Reembolso`, `Ajuste`. |
| `status`    | `Pago`, `A pagar` ou, nas entradas, `Recebido`. |
| `valor`     | Número com ponto decimal (`1234.56`), sempre positivo. |
| `detalhe`   | Texto livre. Use `Vence dd/mm` para a agenda de pagamentos. Ex.: `CPFL · Vence 14/12`, `Compra 04/12 no Cartão Azul · vence 10/01/2027`. |
| `tipo`      | Só nas entradas: `"receita"`. Contas não levam esse campo. |

O que o painel calcula a partir disso:

- **Saldo do mês** = entradas do mês − todas as contas do mês (pagas e a pagar).
- **Mês base do plano** = o mês com mais contas lançadas (empate: o mais recente).
- **Renda do plano** = soma das entradas do último mês que tem entradas (sem `Ajuste`).
- **Grupos**: Dívidas (Cartões, Empréstimos), Casa e saúde (Moradia, Alimentação, Saúde), Educação, Carro (Transporte), Trabalho e impostos, Família.
- **Gastos fixos** = Moradia, Educação, Transporte, Trabalho, Família e Saúde.
- **Cortes sugeridos no simulador**: Cartões 50%, Empréstimos 30%, Família 15%, Alimentação 10%, Educação 10%, Moradia 5%.

## saldoConta

```json
{"data": "2026-12-04", "saldo": 879.70, "obs": "Saldo informado por você"}
```

O painel usa a linha de data mais recente. "Falta pagar neste mês" e "Depois de pagar tudo" usam o mês dessa data.

## credito

```json
{"nome": "Cartão Azul", "tipo": "Cartão de crédito", "banco": "Banco Azul", "pessoa": "PF", "disponivel": 2350.00}
```

| Campo        | Regra |
|--------------|-------|
| `nome`       | Único. Atualizar = substituir a linha de mesmo nome. |
| `tipo`       | `Cartão de crédito`, `Empréstimo pré-aprovado` ou `Limite da conta (cheque especial)`. |
| `pessoa`     | `PF` ou `PJ`. |
| `disponivel` | Limite livre agora, número. |
