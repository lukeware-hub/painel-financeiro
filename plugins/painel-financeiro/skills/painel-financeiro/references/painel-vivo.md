# Modo painel vivo (Artifact do tipo Dashboard)

Use quando a ferramenta `Artifact` existir e o tipo **Dashboard** estiver disponível (Claude app, Cowork, claude.ai). O painel fica salvo na conta da pessoa, abre em qualquer aparelho e se atualiza quando os dados mudam.

As instruções que o próprio tipo Dashboard devolve ao criar o artifact valem sempre que conflitarem com esta página. Siga-as.

## Criar

1. `Artifact` com `action: "quickstart"`, `intent: "other"` para obter o `type_url` do Dashboard.
2. Publique com esse `type_url`, `title: "Finanças do Mês"` e `auto_open: "after_first_write"`. Guarde a `url` devolvida.
3. Monte os três arquivos de dados (`contas.json`, `saldo_conta.json`, `credito.json`) no formato de `modelo-de-dados.md`, com os dados que a pessoa deu. Lista vazia `[]` é válida.
4. Envie cada um como asset: `Artifact` com `url`, `file_path` e `asset: true`. Guarde o `/_blob/<id>` de cada um.
5. Baixe `assets/painel.html` desta skill (ou leia do disco) e grave-o como `{"text": <conteúdo>, "edit": {"via": "claude", "at": <agora UTC>}}` num JSON local.
6. Escreva tudo de uma vez com `ArtifactData` `action: "batch"` na `url` do artifact:
   - `dash/meta` → `{"title": "Finanças do Mês", "lang": "pt-BR"}`
   - `datasets/contas` → `{"title": "Contas e entradas", "description": "Contas e entradas de cada mês, informadas por você.", "source": {"kind": "file", "url": "/_blob/<id>", "name": "contas.json", "format": "json"}, "fixed": true, "updated": {"at": <agora>, "by": "Claude"}, "edit": {"via": "claude", "at": <agora>}}`
   - `datasets/saldoConta` → igual, com `saldo_conta.json`, título "Saldo em conta"
   - `datasets/credito` → igual, com `credito.json`, título "Crédito disponível"
   - `files/index.html` → `file_path` do JSON do passo 5
7. Espere uns segundos e leia `data/users/me` (`check`, `runs`, `page`) para ver se o painel rodou sem erro. `passed` = ok. Se `runs` listar marcas que não batem, corrija o que ele aponta.

## Lançar ou corrigir

O painel não tem formulário: os dados mudam pelo arquivo anexado.

1. Leia o dataset (`ArtifactData get datasets/contas`) para pegar a `version` e a `url` do arquivo atual.
2. Tenha a cópia local mais recente do JSON. Se não tiver, baixe com `Artifact read` `path: <id do asset>`.
3. Altere a lista (adicionar, marcar pago, editar, mover de mês, remover). Pode usar `scripts/fin.py --pasta <pasta local>` para isso.
4. Envie o JSON novo como asset (`asset: true`).
5. `ArtifactData update datasets/contas` com `if_version` igual à versão lida, mudando só `source.url`, `updated` e `edit`.
6. Apague o asset antigo (`Artifact action: "delete"`, `path: <id antigo>`) depois que o update deu certo.

O mesmo vale para `saldoConta` e `credito`.

## Mudar o visual

Leia `files/index.html` antes de mudar (alguém pode ter editado). Faça a alteração no texto, grave com `set` e `if_version`. Depois leia `check` de novo.

## Observações

- O painel abre na aba de mês do mês atual. Mês sem contas mostra um aviso para escolher outro mês.
- Os arquivos anexados podem ser lidos por quem tiver acesso ao artifact. Ele é privado até a pessoa compartilhar.
- O link do artifact é o que a pessoa usa para abrir o painel. Informe-o quando ela perguntar.
