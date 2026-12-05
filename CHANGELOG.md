# Changelog

## v1.0.0 — 2026-12-05

Primeira versão.

- Skill `painel-financeiro` com fluxos para criar o painel e lançar contas, entradas, saldo e crédito, sempre perguntando o que falta.
- Painel com três abas: Visão do mês, Plano para o azul e Crédito disponível.
- Modo painel vivo (Artifact do tipo Dashboard no Claude) e modo arquivo (`painel.html` gerado localmente).
- `scripts/fin.py` para lançamentos pela linha de comando e geração do painel.
- Comandos `/criar-painel`, `/lancar-conta`, `/lancar-receita`, `/lancar-saldo`, `/lancar-credito` e `/plano-azul`.
- Dados de exemplo fictícios.
