#!/usr/bin/env python3
"""
fin.py — lança contas, entradas, saldo e crédito do Painel Financeiro e gera o painel.

Os dados ficam em uma pasta (padrão: ~/financas) com três arquivos JSON:
  contas.json       contas a pagar/pagas e entradas (tipo "receita")
  saldo_conta.json  saldo da conta bancária, com data
  credito.json      limites de crédito disponíveis

Exemplos:
  python fin.py init
  python fin.py conta --mes 2026-12 --item "Aluguel" --categoria Moradia --valor 950 --pago --detalhe "Vence 05/12"
  python fin.py conta --mes 2027-01 --item "Mercado" --categoria Alimentação --valor "1.234,56" --detalhe "Cartão Azul · vence 10/01/2027"
  python fin.py receita --mes 2026-12 --item "Salário" --valor "8.500,00"
  python fin.py pagar --mes 2026-12 --item "Aluguel"
  python fin.py editar --mes 2026-12 --item "Aluguel" --valor 980 --detalhe "Reajuste"
  python fin.py remover --mes 2026-12 --item "Aluguel"
  python fin.py saldo --valor "1.240,55" --data 2026-12-04
  python fin.py credito --nome "Cartão Azul" --tipo cartao --banco "Banco Azul" --pessoa PF --disponivel 1500
  python fin.py resumo --mes 2026-12
  python fin.py painel --saida ~/financas/painel.html
  python fin.py exportar --saida ~/painel-financeiro.json      (ou --formato csv)
  python fin.py importar ~/painel-financeiro.json --modo juntar   (ou --modo substituir, --simular)

Use --pasta para escolher outra pasta de dados.
"""
import argparse
import datetime as dt
import json
import os
import re
import shutil
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
ASSETS = AQUI.parent / "assets"
PASTA_PADRAO = Path(os.environ.get("PAINEL_FINANCEIRO_PASTA", Path.home() / "financas"))

CATEGORIAS = ["Moradia", "Alimentação", "Saúde", "Educação", "Transporte", "Cartões",
              "Empréstimos", "Impostos", "Trabalho", "Família", "Lazer", "Outros"]
TIPOS_CREDITO = {
    "cartao": "Cartão de crédito",
    "emprestimo": "Empréstimo pré-aprovado",
    "cheque": "Limite da conta (cheque especial)",
}


# ---------------------------------------------------------------- utilidades
def valor_br(txt):
    """Aceita 1234.56, 1.234,56, 1234,56, R$ 1.234,56."""
    if isinstance(txt, (int, float)):
        return round(float(txt), 2)
    s = str(txt).strip().replace("R$", "").replace(" ", "")
    if "," in s:
        s = s.replace(".", "").replace(",", ".")
    elif s.count(".") > 1:
        s = s.replace(".", "")
    elif re.fullmatch(r"\d{1,3}\.\d{3}", s):
        s = s.replace(".", "")  # 2.370 = dois mil trezentos e setenta
    try:
        return round(float(s), 2)
    except ValueError:
        sys.exit(f"Valor inválido: {txt!r}. Use, por exemplo, 1.234,56")


def brl(x):
    s = f"{abs(x):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return ("-" if x < 0 else "") + "R$ " + s


def mes_ok(m):
    if not re.fullmatch(r"\d{4}-\d{2}", m or ""):
        sys.exit(f"Mês inválido: {m!r}. Use AAAA-MM, por exemplo 2026-12")
    return m


def ler(pasta, nome, padrao):
    p = pasta / nome
    if not p.exists():
        return padrao
    return json.loads(p.read_text(encoding="utf-8"))


def gravar(pasta, nome, dados):
    pasta.mkdir(parents=True, exist_ok=True)
    tmp = pasta / (nome + ".tmp")
    tmp.write_text(json.dumps(dados, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(pasta / nome)


def nome_unico(contas, mes, item, valor):
    usados = {c["item"] for c in contas if c["mes"] == mes}
    if item not in usados:
        return item
    cand = f"{item} ({brl(valor)})"
    n = 2
    while cand in usados:
        cand = f"{item} ({n})"
        n += 1
    return cand


def achar(contas, mes, item):
    exatos = [c for c in contas if c["mes"] == mes and c["item"] == item]
    if exatos:
        return exatos[0]
    parecidos = [c for c in contas if c["mes"] == mes and item.lower() in c["item"].lower()]
    if len(parecidos) == 1:
        return parecidos[0]
    if not parecidos:
        sys.exit(f"Não achei '{item}' em {mes}.")
    sys.exit(f"Mais de uma conta parecida com '{item}' em {mes}: " + ", ".join(c["item"] for c in parecidos))


# ---------------------------------------------------------------- comandos
def cmd_init(a):
    pasta = a.pasta
    pasta.mkdir(parents=True, exist_ok=True)
    origem = ASSETS / "exemplo"
    for nome, padrao in (("contas.json", []), ("saldo_conta.json", []), ("credito.json", [])):
        destino = pasta / nome
        if destino.exists():
            print(f"Já existe: {destino}")
            continue
        if a.exemplo:
            shutil.copy(origem / nome, destino)
        else:
            gravar(pasta, nome, padrao)
        print(f"Criado: {destino}")


def cmd_conta(a):
    contas = ler(a.pasta, "contas.json", [])
    mes = mes_ok(a.mes)
    valor = valor_br(a.valor)
    if a.categoria not in CATEGORIAS:
        print(f"Aviso: categoria '{a.categoria}' fora da lista padrão ({', '.join(CATEGORIAS)}).", file=sys.stderr)
    item = nome_unico(contas, mes, a.item.strip(), valor)
    linha = {"mes": mes, "item": item, "categoria": a.categoria, "status": "Pago" if a.pago else "A pagar",
             "valor": valor, "detalhe": a.detalhe or ""}
    contas.append(linha)
    gravar(a.pasta, "contas.json", contas)
    print(f"Lançado: {item} · {brl(valor)} · {linha['status']} · {mes}")
    resumo_mes(contas, mes)


def cmd_receita(a):
    contas = ler(a.pasta, "contas.json", [])
    mes = mes_ok(a.mes)
    valor = valor_br(a.valor)
    item = nome_unico(contas, mes, a.item.strip(), valor)
    contas.append({"mes": mes, "item": item, "categoria": a.categoria, "status": "Recebido",
                   "valor": valor, "detalhe": a.detalhe or "", "tipo": "receita"})
    gravar(a.pasta, "contas.json", contas)
    print(f"Entrada lançada: {item} · {brl(valor)} · {mes}")
    resumo_mes(contas, mes)


def cmd_pagar(a):
    contas = ler(a.pasta, "contas.json", [])
    c = achar(contas, mes_ok(a.mes), a.item)
    c["status"] = "Pago"
    if a.valor:
        c["valor"] = valor_br(a.valor)
    if a.detalhe:
        c["detalhe"] = a.detalhe
    gravar(a.pasta, "contas.json", contas)
    print(f"Marcado como pago: {c['item']} · {brl(c['valor'])}")
    resumo_mes(contas, c["mes"])


def cmd_editar(a):
    contas = ler(a.pasta, "contas.json", [])
    c = achar(contas, mes_ok(a.mes), a.item)
    if a.valor is not None:
        c["valor"] = valor_br(a.valor)
    if a.novo_item:
        c["item"] = a.novo_item
    if a.categoria:
        c["categoria"] = a.categoria
    if a.detalhe is not None:
        c["detalhe"] = a.detalhe
    if a.status:
        c["status"] = a.status
    if a.novo_mes:
        c["mes"] = mes_ok(a.novo_mes)
    gravar(a.pasta, "contas.json", contas)
    print(f"Atualizado: {c['item']} · {brl(c['valor'])} · {c['status']} · {c['mes']}")
    resumo_mes(contas, c["mes"])


def cmd_remover(a):
    contas = ler(a.pasta, "contas.json", [])
    c = achar(contas, mes_ok(a.mes), a.item)
    contas.remove(c)
    gravar(a.pasta, "contas.json", contas)
    print(f"Removido: {c['item']} ({c['mes']})")


def cmd_saldo(a):
    saldos = ler(a.pasta, "saldo_conta.json", [])
    data = a.data or dt.date.today().isoformat()
    saldos = [s for s in saldos if s["data"] != data]
    saldos.append({"data": data, "saldo": valor_br(a.valor), "obs": a.obs or "Saldo informado por você"})
    saldos.sort(key=lambda s: s["data"])
    gravar(a.pasta, "saldo_conta.json", saldos)
    print(f"Saldo em conta: {brl(valor_br(a.valor))} em {data}")


def cmd_credito(a):
    cred = ler(a.pasta, "credito.json", [])
    tipo = TIPOS_CREDITO.get(a.tipo, a.tipo)
    if a.remover:
        cred = [c for c in cred if c["nome"] != a.nome]
        gravar(a.pasta, "credito.json", cred)
        print(f"Removido: {a.nome}")
        return
    linha = {"nome": a.nome, "tipo": tipo, "banco": a.banco or "", "pessoa": a.pessoa or "PF",
             "disponivel": valor_br(a.disponivel)}
    cred = [c for c in cred if c["nome"] != a.nome] + [linha]
    cred.sort(key=lambda c: -c["disponivel"])
    gravar(a.pasta, "credito.json", cred)
    total = sum(c["disponivel"] for c in cred)
    print(f"Crédito: {a.nome} · {brl(linha['disponivel'])} ({tipo}). Total disponível: {brl(total)}")


def resumo_mes(contas, mes):
    m = [c for c in contas if c["mes"] == mes]
    desp = [c for c in m if c.get("tipo") != "receita"]
    pago = sum(c["valor"] for c in desp if c["status"] == "Pago")
    aberto = sum(c["valor"] for c in desp if c["status"] != "Pago")
    entradas = sum(c["valor"] for c in m if c.get("tipo") == "receita")
    saldo = entradas - pago - aberto
    print(f"\nResumo {mes}: pago {brl(pago)} · a pagar {brl(aberto)} · entradas {brl(entradas)} · "
          f"saldo do mês {brl(saldo)}" + (" (no vermelho)" if saldo < 0 and entradas else ""))


def cmd_resumo(a):
    contas = ler(a.pasta, "contas.json", [])
    meses = sorted({c["mes"] for c in contas})
    for mes in ([mes_ok(a.mes)] if a.mes else meses):
        resumo_mes(contas, mes)
    saldos = ler(a.pasta, "saldo_conta.json", [])
    if saldos:
        print(f"\nSaldo em conta: {brl(saldos[-1]['saldo'])} ({saldos[-1]['data']})")
    cred = ler(a.pasta, "credito.json", [])
    if cred:
        print(f"Crédito disponível: {brl(sum(c['disponivel'] for c in cred))} em {len(cred)} linhas")


def cmd_painel(a):
    saida = Path(a.saida or (a.pasta / "painel.html")).expanduser()
    dados = {
        "contas": ler(a.pasta, "contas.json", []),
        "saldoConta": ler(a.pasta, "saldo_conta.json", []),
        "credito": ler(a.pasta, "credito.json", []),
    }
    html = gerar_html(dados, a.titulo)
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_text(html, encoding="utf-8")
    print(f"Painel gerado: {saida}")


# ---------------------------------------------------------------- exportar / importar
FORMATO = "painel-financeiro"
VERSAO_FORMATO = 1
CAMPOS_CSV = {
    "contas": ["mes", "item", "categoria", "status", "valor", "detalhe", "tipo"],
    "saldoConta": ["data", "saldo", "obs"],
    "credito": ["nome", "tipo", "banco", "pessoa", "disponivel"],
}
ARQUIVOS = {"contas": "contas.json", "saldoConta": "saldo_conta.json", "credito": "credito.json"}


def pacote(contas, saldos, credito):
    return {
        "formato": FORMATO,
        "versao": VERSAO_FORMATO,
        "exportado_em": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(),
        "resumo": {
            "contas": sum(1 for c in contas if c.get("tipo") != "receita"),
            "entradas": sum(1 for c in contas if c.get("tipo") == "receita"),
            "meses": sorted({c["mes"] for c in contas}),
            "saldos": len(saldos),
            "linhas_de_credito": len(credito),
        },
        "contas": contas,
        "saldoConta": saldos,
        "credito": credito,
    }


def norm_conta(r):
    r = {k: (v.strip() if isinstance(v, str) else v) for k, v in r.items() if v not in (None, "")}
    mes = str(r.get("mes", ""))
    if re.fullmatch(r"\d{2}/\d{4}", mes):
        mes = mes[3:] + "-" + mes[:2]
    if not re.fullmatch(r"\d{4}-\d{2}", mes) or not r.get("item"):
        raise ValueError(f"conta sem mês (AAAA-MM) ou sem nome: {r}")
    receita = str(r.get("tipo", "")).lower() in ("receita", "entrada")
    out = {"mes": mes, "item": str(r["item"]), "categoria": r.get("categoria") or ("Salário" if receita else "Outros"),
           "status": r.get("status") or ("Recebido" if receita else "A pagar"), "valor": valor_br(r.get("valor", 0)),
           "detalhe": r.get("detalhe", "")}
    if receita:
        out["tipo"] = "receita"
    return out


def norm_saldo(r):
    data = str(r.get("data", "")).strip()
    if re.fullmatch(r"\d{2}/\d{2}/\d{4}", data):
        data = f"{data[6:]}-{data[3:5]}-{data[:2]}"
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", data):
        raise ValueError(f"saldo sem data (AAAA-MM-DD): {r}")
    return {"data": data, "saldo": valor_br(r.get("saldo", 0)), "obs": r.get("obs") or ""}


def norm_credito(r):
    if not r.get("nome"):
        raise ValueError(f"crédito sem nome: {r}")
    tipo = TIPOS_CREDITO.get(str(r.get("tipo", "")).lower(), r.get("tipo") or "Cartão de crédito")
    return {"nome": str(r["nome"]).strip(), "tipo": tipo, "banco": r.get("banco") or "",
            "pessoa": (r.get("pessoa") or "PF").upper(), "disponivel": valor_br(r.get("disponivel", 0))}


def ler_csv(caminho):
    import csv
    texto = Path(caminho).read_text(encoding="utf-8-sig")
    amostra = texto[:2000]
    sep = ";" if amostra.count(";") > amostra.count(",") else ","
    return list(csv.DictReader(texto.splitlines(), delimiter=sep))


def ler_origem(origem):
    """Aceita: pacote .json do painel, pasta com os três JSON, lista JSON de contas, ou .csv de contas."""
    origem = Path(origem).expanduser()
    if origem.is_dir():
        return {k: ler(origem, nome, []) for k, nome in ARQUIVOS.items()}
    if origem.suffix.lower() == ".csv":
        linhas = ler_csv(origem)
        cab = set(linhas[0].keys()) if linhas else set()
        if {"nome", "disponivel"} <= cab:
            return {"contas": [], "saldoConta": [], "credito": linhas}
        if {"data", "saldo"} <= cab:
            return {"contas": [], "saldoConta": linhas, "credito": []}
        return {"contas": linhas, "saldoConta": [], "credito": []}
    dados = json.loads(origem.read_text(encoding="utf-8"))
    if isinstance(dados, list):
        return {"contas": dados, "saldoConta": [], "credito": []}
    if dados.get("formato") not in (None, FORMATO):
        sys.exit(f"Arquivo não é do Painel Financeiro (formato: {dados.get('formato')!r}).")
    return {"contas": dados.get("contas", []),
            "saldoConta": dados.get("saldoConta", dados.get("saldo_conta", [])),
            "credito": dados.get("credito", [])}


def juntar_dados(atual, novo, modo):
    """modo 'substituir' troca tudo; 'juntar' atualiza por chave e mantém o resto."""
    if modo == "substituir":
        return novo, {"contas": len(novo["contas"]), "saldoConta": len(novo["saldoConta"]), "credito": len(novo["credito"])}, {}
    chaves = {"contas": lambda r: (r["mes"], r["item"]), "saldoConta": lambda r: r["data"], "credito": lambda r: r["nome"]}
    final, novos, atualizados = {}, {}, {}
    for k, chave in chaves.items():
        idx = {chave(r): i for i, r in enumerate(atual[k])}
        lista = list(atual[k])
        novos[k] = atualizados[k] = 0
        for r in novo[k]:
            if chave(r) in idx:
                if lista[idx[chave(r)]] != r:
                    lista[idx[chave(r)]] = r
                    atualizados[k] += 1
            else:
                idx[chave(r)] = len(lista)
                lista.append(r)
                novos[k] += 1
        final[k] = lista
    final["saldoConta"].sort(key=lambda s: s["data"])
    final["credito"].sort(key=lambda c: -c["disponivel"])
    return final, novos, atualizados


def cmd_exportar(a):
    contas = ler(a.pasta, "contas.json", [])
    if a.de:
        contas = [c for c in contas if c["mes"] >= mes_ok(a.de)]
    if a.ate:
        contas = [c for c in contas if c["mes"] <= mes_ok(a.ate)]
    saldos = ler(a.pasta, "saldo_conta.json", [])
    credito = ler(a.pasta, "credito.json", [])
    hoje = dt.date.today().isoformat()
    if a.formato == "csv":
        import csv
        pasta = Path(a.saida or (a.pasta / f"exportacao-{hoje}")).expanduser()
        pasta.mkdir(parents=True, exist_ok=True)
        for k, linhas in (("contas", contas), ("saldoConta", saldos), ("credito", credito)):
            with open(pasta / ARQUIVOS[k].replace(".json", ".csv"), "w", newline="", encoding="utf-8-sig") as f:
                w = csv.DictWriter(f, fieldnames=CAMPOS_CSV[k], delimiter=";", extrasaction="ignore")
                w.writeheader()
                for r in linhas:
                    w.writerow({**r, **({"valor": f"{r['valor']:.2f}".replace('.', ',')} if 'valor' in r else {}),
                                **({"saldo": f"{r['saldo']:.2f}".replace('.', ',')} if 'saldo' in r else {}),
                                **({"disponivel": f"{r['disponivel']:.2f}".replace('.', ',')} if 'disponivel' in r else {})})
        print(f"Exportado em CSV: {pasta}")
    else:
        saida = Path(a.saida or (a.pasta / f"painel-financeiro-{hoje}.json")).expanduser()
        saida.parent.mkdir(parents=True, exist_ok=True)
        saida.write_text(json.dumps(pacote(contas, saldos, credito), ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"Exportado: {saida}")
    meses = sorted({c["mes"] for c in contas})
    print(f"{len(contas)} lançamentos" + (f" de {meses[0]} a {meses[-1]}" if meses else "") +
          f", {len(saldos)} saldos, {len(credito)} linhas de crédito.")


def cmd_importar(a):
    bruto = ler_origem(a.origem)
    novo, erros = {"contas": [], "saldoConta": [], "credito": []}, []
    for k, f in (("contas", norm_conta), ("saldoConta", norm_saldo), ("credito", norm_credito)):
        for r in bruto.get(k, []):
            try:
                novo[k].append(f(dict(r)))
            except ValueError as e:
                erros.append(str(e))
    # nomes repetidos no mesmo mês dentro do próprio arquivo
    vistos = {}
    for c in novo["contas"]:
        base, n = c["item"], 2
        while (c["mes"], c["item"]) in vistos:
            c["item"] = f"{base} ({n})"; n += 1
        vistos[(c["mes"], c["item"])] = True
    atual = {k: ler(a.pasta, nome, []) for k, nome in ARQUIVOS.items()}
    final, novos, atualizados = juntar_dados(atual, novo, a.modo)
    if a.simular:
        print("Simulação (nada foi gravado):")
    else:
        if any(atual.values()) and not a.sem_backup:
            backup = a.pasta / f"backup-antes-de-importar-{dt.datetime.now().strftime('%Y%m%d-%H%M%S')}.json"
            backup.write_text(json.dumps(pacote(*atual.values()), ensure_ascii=False, indent=1), encoding="utf-8")
            print(f"Cópia de segurança: {backup}")
        for k, nome in ARQUIVOS.items():
            gravar(a.pasta, nome, final[k])
    if a.modo == "substituir":
        print(f"Substituído: {novos['contas']} lançamentos, {novos['saldoConta']} saldos, {novos['credito']} linhas de crédito.")
    else:
        print(f"Contas: {novos['contas']} novas, {atualizados['contas']} atualizadas · "
              f"Saldos: {novos['saldoConta']} novos, {atualizados['saldoConta']} atualizados · "
              f"Crédito: {novos['credito']} novas, {atualizados['credito']} atualizadas.")
    if erros:
        print(f"{len(erros)} linha(s) ignorada(s):", file=sys.stderr)
        for e in erros[:10]:
            print("  - " + e, file=sys.stderr)


def gerar_html(dados, titulo="Finanças do Mês"):
    modelo = (ASSETS / "painel.html").read_text(encoding="utf-8")
    shim = (ASSETS / "dash-shim.js").read_text(encoding="utf-8")
    js_dados = json.dumps(dados, ensure_ascii=False).replace("</", "<\\/")
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{titulo}</title>
<style>
:root {{ color-scheme: dark; --font-anthropic-sans: "Inter", "Segoe UI", system-ui, -apple-system, Roboto, sans-serif;
  --font-anthropic-serif: Georgia, "Times New Roman", serif; --cds-ease-out: cubic-bezier(.2,.7,.2,1); --cds-dur-slow: .5s; }}
html, body {{ margin: 0; height: 100%; background: #0a0920; }}
body {{ font: 14px/1.4 var(--font-anthropic-sans); -webkit-font-smoothing: antialiased; }}
#dash-root {{ min-height: 100%; }}
[hidden] {{ display: none !important; }}
</style>
<script src="https://cdnjs.cloudflare.com/ajax/libs/d3/7.9.0/d3.min.js"></script>
<script>window.__DADOS__ = {js_dados};</script>
<script>
{shim}
</script>
</head>
<body>
<div id="dash-root" lang="pt-BR">
{modelo}
</div>
<script>dash.__iniciar();</script>
</body>
</html>
"""


# ---------------------------------------------------------------- CLI
def main():
    p = argparse.ArgumentParser(description="Painel Financeiro: lançamentos e geração do painel.")
    p.add_argument("--pasta", type=lambda s: Path(s).expanduser(), default=PASTA_PADRAO,
                   help=f"pasta dos dados (padrão: {PASTA_PADRAO})")
    sp = p.add_subparsers(dest="cmd", required=True)

    s = sp.add_parser("init", help="cria a pasta de dados")
    s.add_argument("--exemplo", action="store_true", help="começa com dados de exemplo")
    s.set_defaults(fn=cmd_init)

    s = sp.add_parser("conta", help="lança uma conta (a pagar ou paga)")
    s.add_argument("--mes", required=True); s.add_argument("--item", required=True)
    s.add_argument("--categoria", default="Outros"); s.add_argument("--valor", required=True)
    s.add_argument("--pago", action="store_true"); s.add_argument("--detalhe", default="")
    s.set_defaults(fn=cmd_conta)

    s = sp.add_parser("receita", help="lança uma entrada (salário, renda extra)")
    s.add_argument("--mes", required=True); s.add_argument("--item", required=True)
    s.add_argument("--categoria", default="Salário"); s.add_argument("--valor", required=True)
    s.add_argument("--detalhe", default="")
    s.set_defaults(fn=cmd_receita)

    s = sp.add_parser("pagar", help="marca uma conta como paga")
    s.add_argument("--mes", required=True); s.add_argument("--item", required=True)
    s.add_argument("--valor"); s.add_argument("--detalhe")
    s.set_defaults(fn=cmd_pagar)

    s = sp.add_parser("editar", help="corrige uma conta")
    s.add_argument("--mes", required=True); s.add_argument("--item", required=True)
    s.add_argument("--valor"); s.add_argument("--novo-item"); s.add_argument("--categoria")
    s.add_argument("--detalhe"); s.add_argument("--status", choices=["Pago", "A pagar", "Recebido"])
    s.add_argument("--novo-mes")
    s.set_defaults(fn=cmd_editar)

    s = sp.add_parser("remover", help="apaga uma conta")
    s.add_argument("--mes", required=True); s.add_argument("--item", required=True)
    s.set_defaults(fn=cmd_remover)

    s = sp.add_parser("saldo", help="informa o saldo da conta bancária")
    s.add_argument("--valor", required=True); s.add_argument("--data"); s.add_argument("--obs")
    s.set_defaults(fn=cmd_saldo)

    s = sp.add_parser("credito", help="informa um limite de crédito disponível")
    s.add_argument("--nome", required=True)
    s.add_argument("--tipo", default="cartao", help="cartao | emprestimo | cheque")
    s.add_argument("--banco"); s.add_argument("--pessoa", choices=["PF", "PJ"], default="PF")
    s.add_argument("--disponivel", default="0"); s.add_argument("--remover", action="store_true")
    s.set_defaults(fn=cmd_credito)

    s = sp.add_parser("resumo", help="mostra os totais")
    s.add_argument("--mes")
    s.set_defaults(fn=cmd_resumo)

    s = sp.add_parser("painel", help="gera o painel.html com os dados atuais")
    s.add_argument("--saida"); s.add_argument("--titulo", default="Finanças do Mês")
    s.set_defaults(fn=cmd_painel)

    s = sp.add_parser("exportar", help="exporta todos os dados para um arquivo (JSON ou CSV)")
    s.add_argument("--saida", help="arquivo .json (ou pasta, com --formato csv)")
    s.add_argument("--formato", choices=["json", "csv"], default="json")
    s.add_argument("--de", help="primeiro mês (AAAA-MM)"); s.add_argument("--ate", help="último mês (AAAA-MM)")
    s.set_defaults(fn=cmd_exportar)

    s = sp.add_parser("importar", help="importa dados de outro painel (JSON exportado, pasta ou CSV)")
    s.add_argument("origem", help="arquivo .json exportado, pasta com os três JSON, ou .csv")
    s.add_argument("--modo", choices=["juntar", "substituir"], default="juntar",
                   help="juntar (padrão): soma e atualiza; substituir: troca tudo pelo arquivo")
    s.add_argument("--simular", action="store_true", help="mostra o que mudaria, sem gravar")
    s.add_argument("--sem-backup", action="store_true", help="não salva cópia antes de importar")
    s.set_defaults(fn=cmd_importar)

    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
