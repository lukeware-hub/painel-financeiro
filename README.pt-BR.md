# plugin-painel-financeiro

[English](README.md) | Português

Um plugin e skill para o **Claude** e o **Claude Code** que monta e mantém um painel de finanças pessoais em
português. Você conversa do seu jeito ("paguei a luz 230 vence dia 14", "recebi o salário", "tenho 2 mil de limite
no cartão") e o Claude lança, pergunta só o que faltar e atualiza o painel.

![Visão do mês](docs/visao-do-mes.png)

## Sumário

- [Como funciona](#como-funciona)
- [Requisitos](#requisitos)
- [Instalação](#instalação)
- [Como usar](#como-usar)
- [O que tem no painel](#o-que-tem-no-painel)
- [Importar e exportar](#importar-e-exportar)
- [Onde ficam seus dados](#onde-ficam-seus-dados)
- [Atualizar e desinstalar](#atualizar-e-desinstalar)
- [Nome antigo: painel-financeiro](#nome-antigo-painel-financeiro)
- [Limites](#limites)
- [Privacidade e segurança](#privacidade-e-segurança)
- [Desenvolver e testar](#desenvolver-e-testar)
- [Licença](#licença)

## Como funciona

1. **Você pede com palavras simples.** Por exemplo "criar meu painel financeiro" ou "paguei o aluguel 1.800, vence
   dia 5".
2. **O Claude pergunta só o que faltar.** Para um painel novo, ele pergunta o mês, a renda, o saldo e as contas.
3. **Ele lança.** No Claude Code os dados vão para arquivos JSON numa pasta local e um script (`scripts/fin.py`)
   gera o `painel.html`. No Claude app o painel é um artifact do tipo Dashboard, salvo na sua conta.
4. **O painel se atualiza.** Ele tem três abas: visão do mês, plano para o azul e crédito disponível.

## Requisitos

| precisa de | para quê |
|------------|----------|
| [Claude Code](https://claude.com/claude-code), ou o Claude app (Cowork, claude.ai) | a skill roda dentro dele |
| Python 3.8 ou mais novo, sem dependências | só no Claude Code, para o `scripts/fin.py` |
| Um navegador | para abrir o `painel.html` gerado no Claude Code |

## Instalação

### Claude Code (plugin, global)

**Opção A: dentro do Claude Code** (digite na caixa de mensagem):

```
/plugin marketplace add lukeware-hub/plugin-painel-financeiro
/plugin install plugin-painel-financeiro@plugin-painel-financeiro
```

**Opção B: pelo terminal:**

```
claude plugin marketplace add lukeware-hub/plugin-painel-financeiro
claude plugin install plugin-painel-financeiro@plugin-painel-financeiro
```

**Opção C: peça ao Claude.** Diga: "instala o plugin plugin-painel-financeiro do marketplace
lukeware-hub/plugin-painel-financeiro". O Claude roda os comandos da opção B.

Depois **abra uma sessão nova do Claude Code** (ou reinicie o app) para o plugin carregar. Para conferir, rode
`claude plugin list`: deve aparecer `plugin-painel-financeiro@plugin-painel-financeiro`, ativo. A skill fica
disponível em todos os projetos.

### Claude Code (só a skill, sem plugin)

Copie a pasta da skill para a pasta global de skills:

```bash
git clone --depth 1 https://github.com/lukeware-hub/plugin-painel-financeiro.git
mkdir -p ~/.claude/skills
cp -r plugin-painel-financeiro/plugins/painel-financeiro/skills/painel-financeiro ~/.claude/skills/
```

No Windows (PowerShell):

```powershell
git clone --depth 1 https://github.com/lukeware-hub/plugin-painel-financeiro.git
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Copy-Item -Recurse plugin-painel-financeiro\plugins\painel-financeiro\skills\painel-financeiro "$HOME\.claude\skills\"
```

### Claude (app, Cowork, claude.ai)

1. Baixe o `.zip` da skill na [página de releases](https://github.com/lukeware-hub/plugin-painel-financeiro/releases).
2. Em **Configurações → Capacidades → Skills**, envie o arquivo.

No Claude app o painel é criado como um **artifact do tipo Dashboard**: fica salvo na sua conta, abre no celular e
você pode compartilhar.

## Como usar

Basta falar com o Claude. Exemplos:

| você diz | o que acontece |
|----------|----------------|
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

| comando | para quê |
|---------|----------|
| `/fin-criar-painel` | Cria o painel com perguntas |
| `/fin-lancar-conta` | Conta a pagar ou paga |
| `/fin-lancar-receita` | Entrada (salário, renda extra) |
| `/fin-lancar-saldo` | Saldo da conta |
| `/fin-lancar-credito` | Limites de crédito |
| `/fin-plano-azul` | Orientações para fechar no azul |
| `/fin-import` | Importa todos os dados de outro painel (arquivo exportado, pasta, CSV ou link) |
| `/fin-export` | Exporta todos os dados, do primeiro ao último mês (JSON ou CSV) |

Digite `/fin` e o Claude Code lista só esses comandos. No namespace do plugin eles são
`/plugin-painel-financeiro:fin-export` e assim por diante; use o nome completo se outro plugin tiver um comando com
o mesmo nome. A skill é `plugin-painel-financeiro:painel-financeiro`.

## O que tem no painel

| aba | o que mostra |
|-----|--------------|
| **Visão do mês** | Saldo em conta agora, quanto falta pagar e quanto sobra depois. Entradas, saldo do mês, total, pago, a pagar, % quitado, maior categoria e maior conta. Evolução mensal com a linha das entradas, progresso do mês, rosca por categoria, maiores contas, falta pagar e contas pagas. Abas por mês, abrindo sempre no mês atual. |
| **Plano para o azul** | Diagnóstico (maior gargalo, dívidas, cartões em uso, gastos fixos), plano de ação para fechar o mês, metas para o próximo mês, para onde vai sua renda, simulador de cortes com resultado na hora, listas Eliminar, Economizar e Multiplicar, e agenda de pagamentos por dia. |
| **Crédito disponível** | Total de crédito, cartões, empréstimo pré-aprovado e cheque especial, quanto falta para fechar o mês, limites por linha e a ordem de uso do mais barato ao mais caro. |

| Plano para o azul | Crédito disponível |
|---|---|
| ![Plano para o azul](docs/plano-para-o-azul.png) | ![Crédito disponível](docs/credito-disponivel.png) |

Quer ver funcionando? Baixe [`docs/exemplo.html`](docs/exemplo.html) e abra no navegador. Os dados são fictícios.

## Importar e exportar

Leve tudo de um painel para outro: outro computador, do Claude Code para o Claude app ou o contrário, ou só para
guardar um backup.

- **Exportar** gera um arquivo `painel-financeiro-AAAA-MM-DD.json` com contas, entradas, saldos e crédito de todos
  os meses. Também sai em CSV (abre no Excel).
- **Importar** aceita esse arquivo, uma pasta com os três JSON, um CSV ou o link de outro painel. Escolha
  **juntar** (soma e atualiza, padrão) ou **substituir** (troca tudo). Antes de gravar, o Claude mostra o que vai
  mudar e guarda uma cópia de segurança.

O arquivo exportado tem seus dados pessoais: guarde em lugar seguro.

## Onde ficam seus dados

- **Claude Code**: numa pasta local, por padrão `~/financas` (`contas.json`, `saldo_conta.json`, `credito.json`).
  O painel é gerado em `~/financas/painel.html`. Nada é enviado para fora do seu computador. Mude a pasta com a
  variável `PAINEL_FINANCEIRO_PASTA` ou dizendo ao Claude.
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

## Atualizar e desinstalar

Atualizar (depois abra uma sessão nova):

```
claude plugin marketplace update plugin-painel-financeiro
claude plugin update plugin-painel-financeiro@plugin-painel-financeiro
```

Desinstalar:

```
claude plugin uninstall plugin-painel-financeiro@plugin-painel-financeiro
claude plugin marketplace remove plugin-painel-financeiro
```

A sua pasta de dados (`~/financas`) não é apagada. Apague você mesmo se quiser.

## Nome antigo: painel-financeiro

Até a versão 1.2.0 este plugin se chamava `painel-financeiro`, instalado pelo marketplace `lukeware-hub`. Se você
instalou com esse nome, tire a instalação antiga e instale de novo com os comandos acima:

```
claude plugin uninstall painel-financeiro@lukeware-hub
claude plugin marketplace remove lukeware-hub
```

A skill e os comandos são os mesmos; só o nome do plugin mudou, então agora aparecem como
`plugin-painel-financeiro:painel-financeiro` e `/plugin-painel-financeiro:fin-export`. Os comandos curtos
(`/fin-export` e os outros) continuam. Seus dados são mantidos.

## Limites

- O painel e a skill funcionam só em português do Brasil.
- As orientações do plano são gerais e não substituem um planejador financeiro, a sua contabilidade ou o seu banco.
  Confirme taxas, impostos e contratos antes de decidir.

As [notas de release](https://github.com/lukeware-hub/plugin-painel-financeiro/releases) e o
[CHANGELOG](CHANGELOG.md) dizem o que mudou em cada versão.

## Privacidade e segurança

- No Claude Code, os seus dados ficam numa pasta local e nada sai do seu computador.
- No Claude app, o painel fica dentro de um artifact na sua conta, privado até você compartilhar.
- O arquivo exportado tem dados pessoais: guarde em lugar seguro.
- A importação mostra o que vai mudar e guarda uma cópia de segurança antes de gravar.

## Desenvolver e testar

```
claude --plugin-dir .
claude plugin validate .
```

O `claude --plugin-dir .` carrega a sua cópia do repositório. O repositório não tem testes automáticos.

Estrutura:

```
.claude-plugin/marketplace.json          marketplace plugin-painel-financeiro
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

## Licença

MIT. Veja [LICENSE](LICENSE).
