# Painel Financeiro

Skill e plugin para o **Claude** e o **Claude Code** que monta e mantém um painel de finanças pessoais em português. Você conversa do seu jeito ("paguei a luz 230 vence dia 14", "recebi o salário", "tenho 2 mil de limite no cartão") e o Claude lança, pergunta só o que faltar e atualiza o painel.

![Visão do mês](docs/visao-do-mes.png)

## O que tem no painel

| Aba | O que mostra |
|---|---|
| **Visão do mês** | Saldo em conta agora, quanto falta pagar e quanto sobra depois. Entradas, saldo do mês, total, pago, a pagar, % quitado, maior categoria e maior conta. Evolução mensal com a linha das entradas, progresso do mês, rosca por categoria, maiores contas, falta pagar e contas pagas. Abas por mês, abrindo sempre no mês atual. |
| **Plano para o azul** | Diagnóstico (maior gargalo, dívidas, cartões em uso, gastos fixos), plano de ação para fechar o mês, metas para o próximo mês, para onde vai sua renda, simulador de cortes com resultado na hora, listas Eliminar, Economizar e Multiplicar, e agenda de pagamentos por dia. |
| **Crédito disponível** | Total de crédito, cartões, empréstimo pré-aprovado e cheque especial, quanto falta para fechar o mês, limites por linha e a ordem de uso do mais barato ao mais caro. |

| Plano para o azul | Crédito disponível |
|---|---|
| ![Plano para o azul](docs/plano-para-o-azul.png) | ![Crédito disponível](docs/credito-disponivel.png) |

Quer ver funcionando? Baixe [`docs/exemplo.html`](docs/exemplo.html) e abra no navegador. Os dados são fictícios.

## Instalação

### Claude Code (plugin, global)

Dentro do Claude Code:

```
/plugin marketplace add lukeware-hub/painel-financeiro
/plugin install painel-financeiro@lukeware-hub
```

Pronto. A skill fica disponível em todos os projetos. Para atualizar depois:

```
/plugin marketplace update lukeware-hub
```

Também dá para pedir ao próprio Claude Code: *"instale o plugin painel-financeiro do marketplace lukeware-hub/painel-financeiro"*.

### Claude Code (só a skill, sem plugin)

Copie a pasta da skill para a pasta global de skills:

```bash
git clone --depth 1 --branch v1.2.0 https://github.com/lukeware-hub/painel-financeiro.git
mkdir -p ~/.claude/skills
cp -r painel-financeiro/plugins/painel-financeiro/skills/painel-financeiro ~/.claude/skills/
```

No Windows (PowerShell):

```powershell
git clone --depth 1 --branch v1.2.0 https://github.com/lukeware-hub/painel-financeiro.git
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Copy-Item -Recurse painel-financeiro\plugins\painel-financeiro\skills\painel-financeiro "$HOME\.claude\skills\"
```

### Claude (app, Cowork, claude.ai)

1. Baixe o `.zip` da skill na [página da release v1.2.0](https://github.com/lukeware-hub/painel-financeiro/releases/tag/v1.2.0) (`painel-financeiro-skill-v1.2.0.zip`).
2. Em **Configurações → Capacidades → Skills**, envie o arquivo.

No Claude app o painel é criado como um **artifact do tipo Dashboard**: fica salvo na sua conta, abre no celular e você pode compartilhar.

## Como usar

Basta falar com o Claude. Exemplos:

| Você diz | O que acontece |
|---|---|
| "criar meu painel financeiro" | O Claude pergunta o mês, a renda, o saldo e as contas, e cria o painel. |
| "paguei o aluguel 1.800, vence dia 5" | Lança como pago no mês atual, com vencimento. |
| "falta pagar condomínio 650" | Lança como a pagar. |
| "comprei 86,40 na farmácia no cartão Azul, fatura vence 10/01" | Lança no mês da fatura, como a pagar. |
| "recebi o salário 9.800" | Lança a entrada do mês. |
| "meu saldo na conta é 1.240,55" | Atualiza o card de saldo em conta. |
| "tenho 2.350 no cartão Azul e 8 mil de pré-aprovado" | Atualiza a aba de crédito. |
| "o INSS não é 900, é 1.200" | Corrige o valor. |
| "como eu fecho o mês que vem no azul?" | Plano com números do seu painel. |
| "exporta todos os meus dados" | Gera o arquivo com tudo para levar a outro painel. |
| "importa esse arquivo no meu painel" | Mostra o que vai entrar, pergunta juntar ou substituir e atualiza. |

No Claude Code também há comandos prontos, todos com o prefixo `fin-`:

| Comando | Para quê |
|---|---|
| `/fin-criar-painel` | Cria o painel com perguntas |
| `/fin-lancar-conta` | Conta a pagar ou paga |
| `/fin-lancar-receita` | Entrada (salário, renda extra) |
| `/fin-lancar-saldo` | Saldo da conta |
| `/fin-lancar-credito` | Limites de crédito |
| `/fin-plano-azul` | Orientações para fechar no azul |
| `/fin-import` | Importa todos os dados de outro painel (arquivo exportado, pasta, CSV ou link) |
| `/fin-export` | Exporta todos os dados, do primeiro ao último mês (JSON ou CSV) |

Todos os comandos começam com **`fin-`**: digite `/fin` e o Claude Code lista só os comandos do painel. Se outro plugin tiver um comando com o mesmo nome, use o nome completo, por exemplo `/painel-financeiro:fin-export`.

## Importar e exportar

Leve tudo de um painel para outro: outro computador, do Claude Code para o Claude app ou o contrário, ou só para guardar um backup.

- **Exportar** gera um arquivo `painel-financeiro-AAAA-MM-DD.json` com contas, entradas, saldos e crédito de todos os meses. Também sai em CSV (abre no Excel).
- **Importar** aceita esse arquivo, uma pasta com os três JSON, um CSV ou o link de outro painel. Escolha **juntar** (soma e atualiza, padrão) ou **substituir** (troca tudo). Antes de gravar, o Claude mostra o que vai mudar e guarda uma cópia de segurança.

O arquivo exportado tem seus dados pessoais: guarde em lugar seguro.

## Onde ficam seus dados

- **Claude Code**: numa pasta local, por padrão `~/financas` (`contas.json`, `saldo_conta.json`, `credito.json`). O painel é gerado em `~/financas/painel.html`. Nada é enviado para fora do seu computador. Mude a pasta com a variável `PAINEL_FINANCEIRO_PASTA` ou dizendo ao Claude.
- **Claude app**: dentro do artifact, na sua conta. É privado até você compartilhar.

Este repositório não guarda dados de ninguém. Os arquivos em `assets/exemplo/` são fictícios.

### Linha de comando (opcional)

O mesmo script que o Claude usa funciona sozinho (Python 3.8+, sem dependências):

```bash
S=~/.claude/skills/painel-financeiro/scripts   # ou a pasta do plugin
python $S/fin.py init
python $S/fin.py conta --mes 2026-12 --item "Aluguel" --categoria Moradia --valor "1.800,00" --pago --detalhe "Vence 05/12"
python $S/fin.py receita --mes 2026-12 --item "Salário" --valor "9.800,00"
python $S/fin.py saldo --valor "1.240,55"
python $S/fin.py credito --nome "Cartão Azul" --tipo cartao --banco "Banco Azul" --disponivel 2350
python $S/fin.py resumo
python $S/fin.py painel        # gera ~/financas/painel.html
python $S/fin.py exportar      # ~/financas/painel-financeiro-AAAA-MM-DD.json  (--formato csv)
python $S/fin.py importar arquivo.json --simular       # mostra o que mudaria
python $S/fin.py importar arquivo.json                  # junta (ou --modo substituir)
```

## Estrutura

```
.claude-plugin/marketplace.json          marketplace lukeware-hub
plugins/painel-financeiro/
  .claude-plugin/plugin.json
  commands/                              /fin-criar-painel, /fin-lancar-*, /fin-plano-azul, /fin-import, /fin-export
  skills/painel-financeiro/
    SKILL.md                             instruções da skill
    assets/painel.html                   o painel (3 abas)
    assets/dash-shim.js                  roda o painel como HTML comum
    assets/exemplo/                      dados fictícios
    scripts/fin.py                       lançamentos e geração do painel
    references/                          dados, perguntas, painel vivo, importar/exportar, orientações
docs/                                    imagens e exemplo
```

## Aviso

As orientações do plano são gerais e não substituem um planejador financeiro, a sua contabilidade ou o seu banco. Confirme taxas, impostos e contratos antes de decidir.

## Licença

MIT. Veja [LICENSE](LICENSE).
