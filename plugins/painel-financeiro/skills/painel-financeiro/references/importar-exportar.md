# Importar e exportar

Serve para levar todos os dados de um painel para outro: trocar de computador, passar do Claude Code para o Claude app (ou o contrário), juntar dois painéis, guardar um backup ou abrir os números numa planilha.

## O arquivo de exportação

Um único JSON com tudo, do primeiro ao último mês:

```json
{
  "formato": "painel-financeiro",
  "versao": 1,
  "exportado_em": "2026-12-05T01:30:00+00:00",
  "resumo": {"contas": 46, "entradas": 2, "meses": ["2026-10", "2026-11", "2026-12", "2027-01"], "saldos": 1, "linhas_de_credito": 9},
  "contas": [ ... ],
  "saldoConta": [ ... ],
  "credito": [ ... ]
}
```

Cada lista segue `modelo-de-dados.md`. Nome sugerido: `painel-financeiro-AAAA-MM-DD.json`.

Também dá para exportar em CSV (separador `;`, valores com vírgula decimal, abre direto no Excel): `contas.csv`, `saldo_conta.csv` e `credito.csv`.

## O que a importação aceita

| Origem | Como é lida |
|---|---|
| Arquivo `.json` exportado por este painel | Tudo: contas, entradas, saldos e crédito. |
| Pasta com `contas.json`, `saldo_conta.json`, `credito.json` | Tudo. |
| Lista JSON (`[...]`) | Só contas. |
| `.csv` | Contas; ou saldos, se tiver colunas `data` e `saldo`; ou crédito, se tiver `nome` e `disponivel`. Separador `;` ou `,`. |
| Link de outro painel vivo (artifact) da pessoa | Leia os três arquivos anexados a ele (veja abaixo). |

Valores em formato brasileiro (`1.234,56`) e datas `dd/mm/aaaa` ou meses `mm/aaaa` são convertidos.

## Modos

- **Juntar** (padrão): mantém o que já existe, adiciona o que é novo e atualiza o que mudou. A chave é `mes + item` para contas, `data` para saldos e `nome` para crédito.
- **Substituir**: apaga os dados atuais e fica só com o que veio no arquivo.

Antes de gravar, mostre o que vai mudar (no modo arquivo, `fin.py importar ... --simular`) e confirme com a pessoa quando o modo for **substituir** ou quando mais de 10 lançamentos forem atualizados. No modo arquivo, o script salva uma cópia de segurança antes de importar.

## Modo arquivo (Claude Code)

```bash
python fin.py exportar                                  # ~/financas/painel-financeiro-AAAA-MM-DD.json
python fin.py exportar --formato csv --saida ~/Desktop/financas-csv
python fin.py exportar --de 2026-10 --ate 2026-12       # só alguns meses
python fin.py importar ~/Downloads/painel-financeiro-2026-12-05.json --simular
python fin.py importar ~/Downloads/painel-financeiro-2026-12-05.json            # juntar
python fin.py importar ~/Downloads/painel-financeiro-2026-12-05.json --modo substituir
python fin.py painel                                     # gera o painel com os dados novos
```

## Modo painel vivo (Claude app)

**Exportar**

1. Leia os três datasets (`datasets/contas`, `datasets/saldoConta`, `datasets/credito`) para achar o `/_blob/<id>` de cada arquivo.
2. Baixe os três (`Artifact action: "read"`, `path: <id>`).
3. Monte o pacote do formato acima e entregue o arquivo à pessoa (grave em `/mnt/user-data/outputs/` ou envie com a ferramenta de arquivos). Se ela pedir CSV, gere os três CSVs.
4. Diga quantos lançamentos, de que mês a que mês, e que o arquivo tem dados pessoais: guardar em lugar seguro.

**Importar**

1. Receba o arquivo anexado (ou o link de outro painel vivo; nesse caso leia os datasets e arquivos dele como no exportar).
2. Normalize as linhas como `fin.py` faz (dá para baixar `scripts/fin.py`, gravar os dados atuais numa pasta temporária e rodar `importar` nela).
3. Mostre o resumo (novos, atualizados, ignorados) e pergunte "juntar" ou "substituir" se a pessoa não disse.
4. Envie os novos JSON como assets, atualize os três datasets com `if_version` (só `source.url`, `updated`, `edit`) e apague os assets antigos, como em `painel-vivo.md`.
5. Leia `data/users/me/check` para confirmar que o painel rodou.

Para criar um painel novo a partir de um arquivo exportado, siga o fluxo "Criar painel" usando os dados do arquivo em vez de perguntar as contas.
