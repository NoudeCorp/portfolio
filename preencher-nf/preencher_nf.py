#!/usr/bin/env python3
"""
preencher_nf.py - Preenche a planilha CONTROLE NF a partir dos
"Relatórios de fechamento de conta" (PDF) emitidos por um sistema de gestão hoteleira.
Lê o relatório em português e também em inglês ("Closing account report").

O script lê TODOS os PDFs de uma pasta, do mais antigo baixado para o mais novo,
e vai completando a planilha nessa ordem (uma linha por fechamento).

Uso básico:
    python preencher_nf.py

Ele mostra o que vai escrever para cada PDF, pergunta uma vez antes de gravar
e faz uma cópia de segurança da planilha antes de gravar.

Opções úteis:
    --pasta CAMINHO      pasta com os PDFs (padrão: PASTA_PDFS, no início do script)
    --planilha CAMINHO   outra planilha (padrão: PLANILHA_PADRAO)
    --aba NOME           procura só nesta aba (padrão: a do mês de hoje e, se o
                         fechamento não estiver nela, as outras abas)
    --data DD/MM/AAAA    data a lançar (padrão: hoje)
    --ordem criacao|modificacao|nome
                         como ordenar os PDFs (padrão: criacao = quando foi baixado)
    --sim                grava sem perguntar
    --simular            só mostra, nunca grava
    --forcar             sobrescreve uma linha que já esteja preenchida
    --mover              depois de gravar, move os PDFs lançados para a
                         subpasta "processados"
    --mostrar-texto      mostra o texto lido de cada PDF (para diagnóstico)

Regras:
  * Lavanderia: não entra na planilha; só aparece como aviso.
  * Day-use, Taxa de Turismo, Receita Diversas, Aluguel de Salão, Equipamentos,
    Estacionamento e Diária: lançados na coluna correspondente.
  * Retenções além do ISS (IRRF, PIS, COFINS, CSLL...): NÃO entram na planilha;
    saem num relatório (RELATORIO_TRIBUTOS_*.txt) dizendo em qual reserva apareceram.
  * Linha que já tem dados não é sobrescrita, a menos que use --forcar.

Requisitos:  pip install openpyxl pdfplumber
"""
import argparse
import os
import re
import shutil
import sys
import unicodedata
from datetime import date, datetime, time
from pathlib import Path

try:
    import openpyxl
    import pdfplumber
except ImportError:
    sys.exit("Faltam bibliotecas. Rode:  pip install openpyxl pdfplumber")

PASTA = Path(__file__).resolve().parent
PASTA_PDFS = PASTA / "PDFs"                       # <<< troque pela sua pasta de downloads
PLANILHA_PADRAO = PASTA / "CONTROLE NF EXEMPLO.xlsx"   # <<< troque pela sua planilha

MESES = ["JANEIRO", "FEVEREIRO", "MARÇO", "ABRIL", "MAIO", "JUNHO", "JULHO",
         "AGOSTO", "SETEMBRO", "OUTUBRO", "NOVEMBRO", "DEZEMBRO"]

# Colunas da planilha
COL_DATA, COL_RPS, COL_RESERVA = "B", "D", "E"
COL_DIARIA, COL_ISS, COL_ISS_RET = "F", "G", "H"
COL_RET_FEDERAIS, COL_TOTAL = "O", "P"
COLS_EXTRAS = ["I", "J", "K", "L", "M", "N"]

# palavra (sem acento, minúscula, sem espaços/hífens) -> coluna
MAPEAMENTO = [
    ("diaria", COL_DIARIA),
    ("estacionamento", "I"),
    ("receitadiversa", "J"),
    ("diversas", "J"),
    ("dayuse", "K"),
    ("turismo", "L"),
    ("salao", "M"),
    ("equipamento", "N"),
]
IGNORAR = ["lavanderia"]          # avisa e não lança

DINHEIRO = r"-?[\d.]+,\d{2}"
NOMES = {"B": "Data", "E": "Reserva", "F": "Diária", "G": "ISS", "H": "ISS retido",
         "I": "Estacionamento", "J": "Receita diversas", "K": "Day use",
         "L": "Tx turismo", "M": "Aluguel salão", "N": "Equipamentos"}


# O relatório pode sair em português ou em inglês (hóspede/empresa estrangeira)
RETIDOS = ("Impostos Retidos", "Withheld Taxes")
FIM_RETIDOS = ("Total", "Net Total", "Pagamentos", "Payments")


class ErroPDF(Exception):
    pass


# ----------------------------------------------------------------- utilidades
def sem_acento(txt):
    return "".join(c for c in unicodedata.normalize("NFD", txt.lower())
                   if unicodedata.category(c) != "Mn")


def chave(txt):
    """'Day-Use' -> 'dayuse'; 'Receita Diversas' -> 'receitadiversas'."""
    return re.sub(r"[^a-z0-9]", "", sem_acento(txt))


def num(txt):
    return round(float(txt.replace(".", "").replace(",", ".")), 2)


def brl(v):
    s = f"{abs(v):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return ("-" if v < 0 else "") + "R$ " + s


def texto_pdf(caminho):
    with pdfplumber.open(caminho) as pdf:
        return "\n".join((p.extract_text() or "") for p in pdf.pages)


def momento_download(p):
    """Quando o arquivo foi baixado (criação). Windows: ctime; Mac: birthtime."""
    st = p.stat()
    if hasattr(st, "st_birthtime"):
        return st.st_birthtime
    return st.st_ctime if os.name == "nt" else st.st_mtime


def listar_pdfs(pasta, ordem):
    pdfs = [p for p in pasta.iterdir() if p.is_file() and p.suffix.lower() == ".pdf"]
    if ordem == "nome":
        return sorted(pdfs, key=lambda p: p.name.lower())
    f = momento_download if ordem == "criacao" else (lambda p: p.stat().st_mtime)
    return sorted(pdfs, key=lambda p: (f(p), p.name.lower()))


# ---------------------------------------------------------------- leitura PDF
def ler_relatorio(texto):
    r = {"avisos": []}
    linhas = texto.splitlines()

    m = re.search(r"(?:Fechamento n[úu]mero|Closing number)\s+(\d+)", texto)
    if not m:
        raise ErroPDF("não achei 'Fechamento número' / 'Closing number' no PDF (relatório errado?)")
    r["fechamento"] = int(m.group(1))

    m = re.search(r"(?:Reserva|Reservation)\s+(\d+)\b", texto)
    r["reserva"] = int(m.group(1)) if m else None
    if r["reserva"] is None:
        r["avisos"].append("Não achei o número da reserva no PDF.")

    m = re.search(r"(?:Data de Fechamento|Closing Date)\s+(\d{2}/\d{2}/\d{2})", texto)
    r["data_pdf"] = m.group(1) if m else None

    # Itens lançados (uma linha por item)
    item_re = re.compile(
        r"(\d{2}/\d{2}/\d{2})\s+(\d+)\s*-\s*(.+?)\s+(\d+(?:,\d+)?)\s+"
        rf"({DINHEIRO})\s+({DINHEIRO})\s*$")
    itens = []
    for linha in linhas:
        m = item_re.search(linha.strip())
        if m:
            itens.append({"nome": m.group(3).strip(), "total": num(m.group(6))})
    r["itens"] = itens

    # Taxas (seção "Taxas ... Cálculo ... Total")
    taxas = []
    em_taxas = False
    for linha in linhas:
        s = linha.strip()
        # PT: "Taxas Cálculo Total (R$)"  |  EN: "Rates Calculation Total (R$)"
        if s.startswith(("Taxas", "Rates", "Taxes")) and (
                "lculo" in s or "alcul" in s):
            em_taxas = True
            continue
        if em_taxas:
            if s.startswith(RETIDOS):
                break
            # nome = tudo entre o código e o valor (inclui a coluna "Cálculo")
            m = re.match(rf"^\d+\s*-\s*(.+?)\s+({DINHEIRO})$", s)
            if m:
                taxas.append({"nome": m.group(1).strip(), "total": num(m.group(2))})
    r["taxas"] = taxas

    # Impostos retidos
    m = re.search(rf"(?:Impostos Retidos|Withheld Taxes)\s*\(-\)\s*({DINHEIRO})", texto)
    r["retidos_total"] = num(m.group(1)) if m else 0.0
    m = re.search(rf"(?m)^ISSQN\s+({DINHEIRO})", texto)
    r["issqn_retido"] = num(m.group(1)) if m else 0.0

    # Demais retenções (IRRF, PIS, COFINS, CSLL...) - só para o relatório
    retencoes = []
    for i, linha in enumerate(linhas):
        if linha.strip().startswith(RETIDOS):
            achou = False
            for s in (l.strip() for l in linhas[i + 1:i + 12]):
                if s.startswith(FIM_RETIDOS):
                    break
                m = re.match(rf"^([A-Za-zÀ-ÿ][A-Za-zÀ-ÿ0-9 ./%-]*?)\s+({DINHEIRO})(?:\s|$)", s)
                if m:
                    achou = True
                    if not chave(m.group(1)).startswith("iss"):
                        retencoes.append((m.group(1).strip(), num(m.group(2))))
                elif achou:
                    break
            break
    if r["retidos_total"] <= 0.005:        # nada retido: não há o que relatar
        retencoes = []
    resto = round(r["retidos_total"] - r["issqn_retido"]
                  - sum(v for _, v in retencoes), 2)
    if resto > 0.005:
        retencoes.append(("Retenção não identificada", resto))
    r["retencoes"] = retencoes

    m = re.search(rf"(?:Desconto|Discount)\s*\(-\)\s*({DINHEIRO})", texto)
    r["desconto"] = num(m.group(1)) if m else 0.0

    # Totais do PDF (para conferência)
    m = re.search(rf"(?:Total de lan[çc]amentos|Total of entries)\s*\(\+\)\s*({DINHEIRO})", texto)
    r["total_lancamentos"] = num(m.group(1)) if m else None
    m = re.search(rf"(?:Total l[íi]quido|Net Total)\s*\(R\$\)\s*({DINHEIRO})", texto)
    r["total_liquido"] = num(m.group(1)) if m else None

    soma = round(sum(i["total"] for i in itens) + sum(t["total"] for t in taxas), 2)
    if r["total_lancamentos"] is not None and abs(soma - r["total_lancamentos"]) > 0.005:
        r["avisos"].append(
            f"A soma dos itens lidos ({brl(soma)}) não bate com o 'Total de "
            f"lançamentos' do PDF ({brl(r['total_lancamentos'])}). Pode haver "
            "um item que o script não conseguiu ler.")
    return r


# --------------------------------------------------------- regras de negócio
def classificar(nome):
    k = chave(nome)
    if any(p in k for p in IGNORAR):
        return "ignorar", None
    for palavra, col in MAPEAMENTO:
        if palavra in k:
            return "col", col
    return "nada", None


def montar_valores(rel):
    """Devolve (soma por coluna, ISS, não lançados, ignorados)."""
    soma, nao_lancados, ignorados = {}, [], []
    iss = 0.0

    def lancar(nome, total, sufixo=""):
        tipo, col = classificar(nome)
        if tipo == "col":
            soma[col] = round(soma.get(col, 0) + total, 2)
        elif tipo == "ignorar":
            ignorados.append((nome + sufixo, total))
        else:
            nao_lancados.append((nome + sufixo, total))

    for it in rel["itens"]:
        lancar(it["nome"], it["total"])
    for t in rel["taxas"]:
        if "iss" in sem_acento(t["nome"]).split():
            iss = round(iss + t["total"], 2)
        else:
            lancar(t["nome"], t["total"], " (taxa)")
    return soma, iss, nao_lancados, ignorados


def total_da_planilha(plano, ws, n):
    """Replica a fórmula da coluna Total (P) com os valores que serão gravados."""
    def g(c):
        x = plano.get(c)
        return x if isinstance(x, (int, float)) else 0
    o = ws[f"{COL_RET_FEDERAIS}{n}"].value
    o = o if isinstance(o, (int, float)) else 0
    base = g(COL_DIARIA) + sum(g(c) for c in COLS_EXTRAS) - o
    if g(COL_ISS_RET) > 0:
        return round(base - g(COL_ISS_RET), 2)
    return round(base + g(COL_ISS), 2)


# ------------------------------------------------------------------ planilha
def achar_linha(ws, rps):
    for row in ws.iter_rows(min_row=2, max_col=4):
        if row[3].value == rps:
            return row[0].row
    return None


def localizar(wb, rps, aba_pref, so_pref):
    """Acha (aba, linha) do RPS: primeiro na aba preferida, depois nas outras."""
    nomes = list(wb.sheetnames)
    ordem = [s for s in nomes if s.strip() == aba_pref.strip()]
    if not so_pref:
        ordem += [s for s in reversed(nomes) if s not in ordem]
    for s in ordem:
        n = achar_linha(wb[s], rps)
        if n:
            return s, n
    return None, None


def linha_ja_preenchida(ws, n):
    return any(ws[f"{c}{n}"].value not in (None, "")
               for c in [COL_DATA, COL_RESERVA] + COLS_EXTRAS)


def plano_da_linha(ws, n, rel, data, soma, iss):
    """Valores que serão escritos na linha n (None = deixar vazio)."""
    f = soma.get(COL_DIARIA, 0)
    k = soma.get("K", 0)
    p = {COL_DATA: data, COL_RESERVA: rel["reserva"], COL_DIARIA: f}

    if rel["issqn_retido"] > 0:                    # ISS retido
        p[COL_ISS] = 0
        p[COL_ISS_RET] = rel["issqn_retido"]
    elif iss > 0:                                  # ISS normal
        # mantém uma fórmula da planilha quando ela dá exatamente o valor do PDF
        candidatas = [(f"=(F{n}+K{n})*0.02", (f + k) * 0.02),
                      (f"=F{n}*0.02", f * 0.02)]
        atual = ws[f"{COL_ISS}{n}"].value
        p[COL_ISS] = iss
        for forma, valor in sorted(
                candidatas, key=lambda c: not (isinstance(atual, str) and
                                               atual.replace(" ", "") == c[0])):
            if abs(iss - valor) <= 0.0051:
                p[COL_ISS] = forma
                break
        p[COL_ISS_RET] = None
    else:                                          # relatório sem ISS
        atual = ws[f"{COL_ISS}{n}"].value
        manter = isinstance(atual, str) and atual.startswith("=") and f + k == 0
        p[COL_ISS] = atual if manter else 0
        p[COL_ISS_RET] = None

    for c in COLS_EXTRAS:
        p[c] = soma.get(c) or None
    return p


def valor_iss_numerico(plano, iss):
    return 0 if plano[COL_ISS_RET] else iss


def fmt(x):
    if x is None:
        return "(vazio)"
    if isinstance(x, datetime):
        return x.strftime("%d/%m/%Y")
    if isinstance(x, float):
        return f"{x:.2f}".replace(".", ",")
    return str(x)


def igual(a, b):
    vazio = (None, "", 0)
    if a in vazio and b in vazio:
        return True
    if isinstance(a, str) and isinstance(b, str):
        return a.replace(" ", "") == b.replace(" ", "")
    if isinstance(a, datetime) and isinstance(b, datetime):
        return a.date() == b.date()
    try:
        return abs(float(a) - float(b)) < 0.005
    except (TypeError, ValueError):
        return a == b


# ------------------------------------------------------------- um PDF por vez
def analisar(pdf, wb, a, hoje, aba_pref, usadas):
    """Lê um PDF e devolve um dicionário com tudo que será mostrado/gravado."""
    texto = texto_pdf(pdf)
    if a.mostrar_texto:
        print(texto, "\n" + "-" * 60)
    rel = ler_relatorio(texto)

    nome_aba, n = localizar(wb, rel["fechamento"], aba_pref, bool(a.aba))
    if n is None:
        raise ErroPDF(f"RPS {rel['fechamento']} não está na planilha"
                      f"{' (aba ' + a.aba + ')' if a.aba else ''}.")
    ws = wb[nome_aba]

    soma, iss, nao_lancados, ignorados = montar_valores(rel)
    plano = plano_da_linha(ws, n, rel, hoje, soma, iss)

    preenchida = linha_ja_preenchida(ws, n)
    motivo_pulo = None
    if (nome_aba, n) in usadas:
        motivo_pulo = (f"o RPS {rel['fechamento']} já foi lançado nesta execução "
                       f"pelo PDF '{usadas[(nome_aba, n)]}'")
    elif preenchida and not a.forcar:
        motivo_pulo = f"a linha {n} já está preenchida (use --forcar para sobrescrever)"

    total = total_da_planilha(
        {**plano, COL_ISS: valor_iss_numerico(plano, iss)}, ws, n)
    return dict(pdf=pdf, rel=rel, aba=nome_aba, n=n, ws=ws, plano=plano,
                preenchida=preenchida, motivo_pulo=motivo_pulo, total=total,
                nao_lancados=nao_lancados, ignorados=ignorados)


def mostrar(r, i, qtd):
    rel, ws, n, plano = r["rel"], r["ws"], r["n"], r["plano"]
    print("=" * 72)
    print(f"[{i}/{qtd}] {r['pdf'].name}")
    print(f"Fechamento (RPS) {rel['fechamento']}  |  Reserva {rel['reserva']}  |  "
          f"Aba: {r['aba'].strip()}  |  Linha {n}\n")

    print(f"  {'Coluna':<19}{'Hoje na planilha':<22}{'Será escrito'}")
    for c, novo in plano.items():
        atual = ws[f"{c}{n}"].value
        marca = ""
        if r["preenchida"] and not igual(atual, novo):
            marca = "  <-- diferente"
        print(f"  {c} {NOMES[c]:<16}{fmt(atual):<22}{fmt(novo)}{marca}")

    print(f"\n  Total que a planilha vai mostrar: {brl(r['total'])}")
    if rel["total_lancamentos"] is not None:
        ign = round(sum(v for _, v in r["ignorados"]), 2)
        nl = round(sum(v for _, v in r["nao_lancados"]), 2)
        ref = round(rel["total_lancamentos"] - rel["desconto"] - rel["retidos_total"], 2)
        dif = round(ref - (r["total"] + ign + nl), 2)
        print(f"  Lançamentos - desconto - retidos (PDF): {brl(ref)}")
        if nl:
            print(f"  Itens não lançados (sem coluna): {brl(nl)}")
        if abs(dif) > 0.005:
            print(f"  >> ATENÇÃO: sobra uma diferença de {brl(dif)} que não é "
                  "explicada por itens ignorados/não lançados. Confira este PDF.")

    avisos = list(rel["avisos"])
    for nome, v in r["ignorados"]:
        avisos.append(f"IGNORADO (não entra na planilha): '{nome}' = {brl(v)}.")
    grupos = {}
    for nome, v in r["nao_lancados"]:
        q, t = grupos.get(nome, (0, 0.0))
        grupos[nome] = (q + 1, round(t + v, 2))
    for nome, (q, t) in grupos.items():
        avisos.append(f"NÃO LANÇADO: '{nome}' ({q}x) = {brl(t)} (sem coluna definida).")
    for nome, v in rel["retencoes"]:
        avisos.append(f"TRIBUTO NÃO LANÇADO: '{nome}' = {brl(v)} "
                      "(vai para o relatório de tributos).")
    if avisos:
        print("\n  Avisos:")
        for t in avisos:
            print("   - " + t)
    if r["motivo_pulo"]:
        print(f"\n  >> PULADO: {r['motivo_pulo']}.")


def gerar_relatorio_tributos(resultados):
    linhas = []
    for r in resultados:
        for nome, v in r["rel"]["retencoes"]:
            linhas.append(
                f"Fechamento (RPS) {r['rel']['fechamento']} | Reserva "
                f"{r['rel']['reserva']} | {r['aba'].strip()} linha {r['n']} | "
                f"{nome}: {brl(v)} | PDF: {r['pdf'].name}")
    if not linhas:
        return None
    destino = PASTA / f"RELATORIO_TRIBUTOS_{datetime.now():%Y%m%d-%H%M%S}.txt"
    destino.write_text(
        "Reservas/fechamentos com tributos retidos (NÃO lançados na planilha)\n"
        + "-" * 70 + "\n" + "\n".join(linhas) + "\n", encoding="utf-8")
    return destino, linhas


# ---------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description="Preenche o CONTROLE NF a partir dos PDFs.")
    ap.add_argument("--pasta", default=str(PASTA_PDFS))
    ap.add_argument("--planilha", default=str(PLANILHA_PADRAO))
    ap.add_argument("--aba")
    ap.add_argument("--data")
    ap.add_argument("--ordem", choices=["criacao", "modificacao", "nome"],
                    default="criacao")
    ap.add_argument("--sim", action="store_true")
    ap.add_argument("--simular", action="store_true")
    ap.add_argument("--forcar", action="store_true")
    ap.add_argument("--mover", action="store_true")
    ap.add_argument("--mostrar-texto", action="store_true")
    a = ap.parse_args()

    pasta, plan = Path(a.pasta), Path(a.planilha)
    if not pasta.is_dir():
        sys.exit(f"Pasta de PDFs não encontrada: {pasta}")
    if not plan.exists():
        sys.exit(f"Planilha não encontrada: {plan}")
    pdfs = listar_pdfs(pasta, a.ordem)
    if not pdfs:
        sys.exit(f"Nenhum PDF na pasta: {pasta}")

    hoje = (datetime.strptime(a.data, "%d/%m/%Y") if a.data
            else datetime.combine(date.today(), time()))
    aba_pref = a.aba or f"CONTROLE {MESES[hoje.month - 1]} {hoje.year}"

    wb = openpyxl.load_workbook(plan)
    if a.aba and a.aba.strip() not in [s.strip() for s in wb.sheetnames]:
        sys.exit(f"Aba '{a.aba}' não existe. Abas: {', '.join(wb.sheetnames)}")

    print(f"\nPlanilha: {plan.name}  |  Pasta: {pasta}  |  {len(pdfs)} PDF(s), "
          f"ordem: {a.ordem} (do mais antigo ao mais novo)")

    resultados, erros, usadas = [], [], {}
    for i, pdf in enumerate(pdfs, 1):
        try:
            r = analisar(pdf, wb, a, hoje, aba_pref, usadas)
        except ErroPDF as e:
            print("=" * 72)
            print(f"[{i}/{len(pdfs)}] {pdf.name}\n  >> ERRO: {e}")
            erros.append((pdf.name, str(e)))
            continue
        except Exception as e:                      # PDF corrompido etc.
            print("=" * 72)
            print(f"[{i}/{len(pdfs)}] {pdf.name}\n  >> ERRO ao ler o PDF: {e}")
            erros.append((pdf.name, str(e)))
            continue
        mostrar(r, i, len(pdfs))
        if not r["motivo_pulo"]:
            usadas[(r["aba"], r["n"])] = pdf.name
        resultados.append(r)

    a_gravar = [r for r in resultados if not r["motivo_pulo"]]
    pulados = [r for r in resultados if r["motivo_pulo"]]

    print("\n" + "=" * 72)
    print(f"RESUMO: {len(a_gravar)} para gravar, {len(pulados)} pulado(s), "
          f"{len(erros)} com erro.")
    for nome, e in erros:
        print(f"  - ERRO em {nome}: {e}")

    # relatório de tributos (nunca vai para a planilha)
    if not a.simular:
        rt = gerar_relatorio_tributos(resultados)
        if rt:
            print(f"\nTributos retidos encontrados (não lançados). Relatório: {rt[0].name}")
            for l in rt[1]:
                print("  - " + l)
    else:
        for r in resultados:
            for nome, v in r["rel"]["retencoes"]:
                print(f"  - Tributo: RPS {r['rel']['fechamento']} / reserva "
                      f"{r['rel']['reserva']}: {nome} {brl(v)}")

    if a.simular:
        print("\n(Modo simular: nada foi gravado.)")
        return
    if not a_gravar:
        print("\nNada novo para gravar.")
        return
    if not a.sim:
        if input(f"\nGravar {len(a_gravar)} linha(s) na planilha? (s/n): "
                 ).strip().lower() not in ("s", "sim"):
            print("Cancelado. Nada foi gravado.")
            return

    backup = plan.with_name(
        f"{plan.stem}.backup-{datetime.now():%Y%m%d-%H%M%S}{plan.suffix}")
    shutil.copy2(plan, backup)
    for r in a_gravar:
        for c, novo in r["plano"].items():
            r["ws"][f"{c}{r['n']}"].value = novo
    try:
        wb.save(plan)
    except PermissionError:
        sys.exit("Não consegui salvar. Feche a planilha no Excel e rode de novo.")
    print(f"\nGravado: {len(a_gravar)} linha(s). Cópia de segurança: {backup.name}")

    if a.mover:
        destino = pasta / "processados"
        destino.mkdir(exist_ok=True)
        for r in a_gravar:
            alvo = destino / r["pdf"].name
            k = 1
            while alvo.exists():
                alvo = destino / f"{r['pdf'].stem} ({k}){r['pdf'].suffix}"
                k += 1
            shutil.move(str(r["pdf"]), str(alvo))
        print(f"PDFs lançados movidos para: {destino}")


if __name__ == "__main__":
    main()
