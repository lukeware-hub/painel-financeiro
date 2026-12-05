# plugin-painel-financeiro

English | [Português](README.pt-BR.md)

A plugin and skill for **Claude** and **Claude Code** that builds and keeps a personal finance dashboard, in
Brazilian Portuguese. You talk in your own words ("paguei a luz 230 vence dia 14", "recebi o salário", "tenho 2 mil
de limite no cartão") and Claude records it, asks only what is missing, and updates the dashboard.

![Month overview](docs/visao-do-mes.png)

## Contents

- [How it works](#how-it-works)
- [Requirements](#requirements)
- [Install](#install)
- [Use it](#use-it)
- [What the dashboard has](#what-the-dashboard-has)
- [Import and export](#import-and-export)
- [Where your data lives](#where-your-data-lives)
- [Update and uninstall](#update-and-uninstall)
- [Renamed from painel-financeiro](#renamed-from-painel-financeiro)
- [Limits](#limits)
- [Privacy and safety](#privacy-and-safety)
- [Develop and test](#develop-and-test)
- [License](#license)

## How it works

1. **You ask in plain words.** For example "criar meu painel financeiro" or "paguei o aluguel 1.800, vence dia 5".
2. **Claude asks only what is missing.** For a new dashboard it asks the month, the income, the balance and the
   bills.
3. **It records the entry.** In Claude Code the data goes into JSON files in a local folder and a script
   (`scripts/fin.py`) builds `painel.html`. In the Claude app the dashboard is an artifact of type Dashboard, saved
   in your account.
4. **The dashboard updates.** It has three tabs: month overview, plan to get in the black, and available credit.

The dashboard and the skill talk in Brazilian Portuguese (pt-BR).

## Requirements

| need | why |
|------|-----|
| [Claude Code](https://claude.com/claude-code), or the Claude app (Cowork, claude.ai) | the skill runs inside it |
| Python 3.8 or newer, no dependencies | only in Claude Code, for `scripts/fin.py` |
| A web browser | to open the generated `painel.html` in Claude Code |

## Install

### Claude Code (plugin, global)

**Option A: inside Claude Code** (type these in the chat box):

```
/plugin marketplace add lukeware-hub/plugin-painel-financeiro
/plugin install plugin-painel-financeiro@plugin-painel-financeiro
```

**Option B: from a terminal:**

```
claude plugin marketplace add lukeware-hub/plugin-painel-financeiro
claude plugin install plugin-painel-financeiro@plugin-painel-financeiro
```

**Option C: ask Claude.** Say: "install the plugin-painel-financeiro plugin from the
lukeware-hub/plugin-painel-financeiro marketplace". Claude runs the commands of option B.

Then **start a new Claude Code session** (or restart the app) so the plugin is loaded. Check it with
`claude plugin list`: you should see `plugin-painel-financeiro@plugin-painel-financeiro`, status enabled. The skill
is then available in every project.

### Claude Code (the skill only, no plugin)

Copy the skill folder into the global skills folder:

```bash
git clone --depth 1 https://github.com/lukeware-hub/plugin-painel-financeiro.git
mkdir -p ~/.claude/skills
cp -r plugin-painel-financeiro/plugins/painel-financeiro/skills/painel-financeiro ~/.claude/skills/
```

On Windows (PowerShell):

```powershell
git clone --depth 1 https://github.com/lukeware-hub/plugin-painel-financeiro.git
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Copy-Item -Recurse plugin-painel-financeiro\plugins\painel-financeiro\skills\painel-financeiro "$HOME\.claude\skills\"
```

### Claude (app, Cowork, claude.ai)

1. Download the skill `.zip` from the [releases page](https://github.com/lukeware-hub/plugin-painel-financeiro/releases).
2. In **Settings → Capabilities → Skills**, upload the file.

In the Claude app the dashboard is created as an **artifact of type Dashboard**: it is saved in your account, opens
on your phone and you can share it.

## Use it

Just talk to Claude. Examples (the skill works in pt-BR, so the requests are in Portuguese):

| you say | what happens |
|---------|--------------|
| "criar meu painel financeiro" | Claude asks the month, income, balance and bills, and creates the dashboard. |
| "paguei o aluguel 1.800, vence dia 5" | Records it as paid in the current month, with a due date. |
| "falta pagar condomínio 650" | Records it as to pay. |
| "comprei 86,40 na farmácia no cartão Azul, fatura vence 10/01" | Records it in the invoice month, as to pay. |
| "recebi o salário 9.800" | Records the month's income. |
| "meu saldo na conta é 1.240,55" | Updates the account balance card. |
| "tenho 2.350 no cartão Azul e 8 mil de pré-aprovado" | Updates the credit tab. |
| "o INSS não é 900, é 1.200" | Fixes the value. |
| "como eu fecho o mês que vem no azul?" | A plan with the numbers of your dashboard. |
| "exporta todos os meus dados" | Makes a file with everything, to take to another dashboard. |
| "importa esse arquivo no meu painel" | Shows what will come in, asks merge or replace, and updates. |

In Claude Code there are also ready commands, all with the prefix `fin-`:

| command | what for |
|---------|----------|
| `/fin-criar-painel` | Creates the dashboard with questions |
| `/fin-lancar-conta` | A bill, to pay or paid |
| `/fin-lancar-receita` | Income (salary, extra income) |
| `/fin-lancar-saldo` | Account balance |
| `/fin-lancar-credito` | Credit limits |
| `/fin-plano-azul` | Guidance to close the month in the black |
| `/fin-import` | Imports all data from another dashboard (exported file, folder, CSV or link) |
| `/fin-export` | Exports all data, from the first to the last month (JSON or CSV) |

Type `/fin` and Claude Code lists only these commands. In the plugin namespace they are
`/plugin-painel-financeiro:fin-export` and so on; use the full name if another plugin has a command with the same
name. The skill is `plugin-painel-financeiro:painel-financeiro`.

## What the dashboard has

| tab | what it shows |
|-----|---------------|
| **Visão do mês** (month overview) | Balance in the account now, how much is left to pay and how much remains after. Income, month balance, total, paid, to pay, % settled, biggest category and biggest bill. Monthly evolution with the income line, month progress, donut by category, biggest bills, left to pay and paid bills. One tab per month, always opening on the current month. |
| **Plano para o azul** (plan to get in the black) | Diagnosis (biggest bottleneck, debts, cards in use, fixed costs), action plan to close the month, goals for the next month, where your income goes, a cuts simulator with instant result, the lists Eliminar, Economizar and Multiplicar, and a payment agenda by day. |
| **Crédito disponível** (available credit) | Total credit, cards, pre-approved loan and overdraft, how much is left to close the month, limits per line and the order of use from cheapest to most expensive. |

| Plano para o azul | Crédito disponível |
|---|---|
| ![Plano para o azul](docs/plano-para-o-azul.png) | ![Crédito disponível](docs/credito-disponivel.png) |

Want to see it working? Download [`docs/exemplo.html`](docs/exemplo.html) and open it in a browser. The data is
made up.

## Import and export

Take everything from one dashboard to another: another computer, from Claude Code to the Claude app or the other
way round, or just a backup.

- **Export** makes a file `painel-financeiro-YYYY-MM-DD.json` with the bills, income, balances and credit of all
  months. It also comes as CSV (opens in Excel).
- **Import** accepts that file, a folder with the three JSON files, a CSV or the link of another dashboard. Choose
  **merge** (adds and updates, the default) or **replace** (swaps everything). Before writing, Claude shows what
  will change and keeps a backup copy.

The exported file has your personal data: keep it in a safe place.

## Where your data lives

- **Claude Code**: in a local folder, by default `~/financas` (`contas.json`, `saldo_conta.json`, `credito.json`).
  The dashboard is built at `~/financas/painel.html`. Nothing is sent outside your computer. Change the folder with
  the variable `PAINEL_FINANCEIRO_PASTA` or by telling Claude.
- **Claude app**: inside the artifact, in your account. It is private until you share it.

This repository holds nobody's data. The files in `assets/exemplo/` are made up.

### Command line (optional)

The same script Claude uses also works on its own (Python 3.8+, no dependencies):

```bash
S=~/.claude/skills/painel-financeiro/scripts   # or the plugin folder
python $S/fin.py init
python $S/fin.py conta --mes 2026-12 --item "Aluguel" --categoria Moradia --valor "1.800,00" --pago --detalhe "Vence 05/12"
python $S/fin.py receita --mes 2026-12 --item "Salário" --valor "9.800,00"
python $S/fin.py saldo --valor "1.240,55"
python $S/fin.py credito --nome "Cartão Azul" --tipo cartao --banco "Banco Azul" --disponivel 2350
python $S/fin.py resumo
python $S/fin.py painel        # builds ~/financas/painel.html
python $S/fin.py exportar      # ~/financas/painel-financeiro-YYYY-MM-DD.json  (--formato csv)
python $S/fin.py importar arquivo.json --simular       # shows what would change
python $S/fin.py importar arquivo.json                  # merges (or --modo substituir)
```

## Update and uninstall

Update (then start a new session):

```
claude plugin marketplace update plugin-painel-financeiro
claude plugin update plugin-painel-financeiro@plugin-painel-financeiro
```

Uninstall:

```
claude plugin uninstall plugin-painel-financeiro@plugin-painel-financeiro
claude plugin marketplace remove plugin-painel-financeiro
```

Your data folder (`~/financas`) is not deleted. Delete it yourself if you want it gone.

## Renamed from painel-financeiro

Until 1.2.0 this plugin was `painel-financeiro`, installed from the marketplace `lukeware-hub`. If you installed it
under that name, remove the old install, then install it again with the commands above:

```
claude plugin uninstall painel-financeiro@lukeware-hub
claude plugin marketplace remove lukeware-hub
```

The skill and the commands are the same; only the plugin name changed, so they now show as
`plugin-painel-financeiro:painel-financeiro` and `/plugin-painel-financeiro:fin-export`. The short commands
(`/fin-export` and the others) stay. Your data is kept.

## Limits

- The dashboard and the skill are in Brazilian Portuguese only.
- The plan's guidance is general. It does not replace a financial planner, your accountant or your bank. Confirm
  rates, taxes and contracts before deciding.

See the [release notes](https://github.com/lukeware-hub/plugin-painel-financeiro/releases) and the
[CHANGELOG](CHANGELOG.md) for what each version changed.

## Privacy and safety

- In Claude Code, your data stays in a local folder and nothing is sent out of your computer.
- In the Claude app, the dashboard is inside an artifact in your account, private until you share it.
- The exported file has personal data: keep it safe.
- Import shows what will change and keeps a backup copy before writing.

## Develop and test

```
claude --plugin-dir .
claude plugin validate .
```

`claude --plugin-dir .` loads your clone. The repository has no automated tests.

Layout:

```
.claude-plugin/marketplace.json          marketplace plugin-painel-financeiro
plugins/painel-financeiro/
  .claude-plugin/plugin.json
  commands/                              /fin-criar-painel, /fin-lancar-*, /fin-plano-azul, /fin-import, /fin-export
  skills/painel-financeiro/
    SKILL.md                             the skill's instructions
    assets/painel.html                   the dashboard (3 tabs)
    assets/dash-shim.js                  runs the dashboard as plain HTML
    assets/exemplo/                      made-up data
    scripts/fin.py                       entries and dashboard building
    references/                          data, questions, live dashboard, import/export, guidance
docs/                                    images and example
```

## License

MIT. See [LICENSE](LICENSE).
