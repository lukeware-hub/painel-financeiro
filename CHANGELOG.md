# Changelog

## v1.4.0 — 2026-12-05

- Painel mais responsivo no celular: em telas de até 600px as abas e os botões ficam um embaixo do outro, com largura total e 44px de altura; cards, listas e simulador viram uma coluna só.

## v1.3.0 — 2026-12-04

- Repositório, marketplace e plugin renomeados para `plugin-painel-financeiro` (antes o marketplace se chamava `lukeware-hub`). Instale com `claude plugin install plugin-painel-financeiro@plugin-painel-financeiro`.
- README reescrito (EN e pt-BR).

## v1.2.0 — 2026-12-05

- Todos os comandos agora têm o prefixo `fin-`, para achar fácil e não conflitar com comandos do Claude Code ou de outros plugins:
  `/fin-criar-painel`, `/fin-lancar-conta`, `/fin-lancar-receita`, `/fin-lancar-saldo`, `/fin-lancar-credito`, `/fin-plano-azul`, `/fin-import`, `/fin-export`.
- Os nomes antigos (`/criar-painel`, `/import`, `/export`...) deixam de existir.

## v1.1.0 — 2026-12-05

- Novo: importar e exportar todos os dados entre painéis.
  - Comandos `/import` e `/export` (no Claude Code, também `/painel-financeiro:import` e `/painel-financeiro:export`).
  - `fin.py exportar` gera um JSON com tudo, do primeiro ao último mês, ou CSV para planilha; aceita `--de` e `--ate`.
  - `fin.py importar` aceita o JSON exportado, uma pasta com os três JSON, lista JSON ou CSV; modos `juntar` e `substituir`, `--simular` e cópia de segurança automática.
  - Fluxos de exportar e importar no painel vivo do Claude app.
- Nova referência `references/importar-exportar.md`.

## v1.0.0 — 2026-12-05

Primeira versão.

- Skill `painel-financeiro` com fluxos para criar o painel e lançar contas, entradas, saldo e crédito, sempre perguntando o que falta.
- Painel com três abas: Visão do mês, Plano para o azul e Crédito disponível.
- Modo painel vivo (Artifact do tipo Dashboard no Claude) e modo arquivo (`painel.html` gerado localmente).
- `scripts/fin.py` para lançamentos pela linha de comando e geração do painel.
- Comandos `/criar-painel`, `/lancar-conta`, `/lancar-receita`, `/lancar-saldo`, `/lancar-credito` e `/plano-azul`.
- Dados de exemplo fictícios.
