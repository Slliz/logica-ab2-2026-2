"""
sat.py - Questão 1 (iv): satisfatibilidade usando a FNC (algoritmo DPLL).

DPLL = busca com três ideias:
  1. Propagação unitária: cláusula com 1 literal força esse literal.
  2. Literal puro: se um átomo só aparece positivo (ou só negativo), fixa-se assim.
  3. Decisão com retrocesso: escolhe um átomo, tenta V; se falhar, tenta F.
"""
from __future__ import annotations

from normal_forms import _ordenado, forma_normal, formatar_passos
from parser import Formula, avaliar, para_str, variaveis


def _lit_str(l):
    return l[0] if l[1] else "~" + l[0]


def _clausula_str(c):
    return "{" + ", ".join(_lit_str(l) for l in sorted(c, key=lambda l: (l[0], not l[1]))) + "}"


def _conjunto_str(cs):
    return "  ".join(_clausula_str(c) for c in _ordenado(cs)) if cs else "(nenhuma cláusula)"


def _simplifica(cs, lit):
    """Torna 'lit' verdadeiro: some com cláusulas que o contêm e remove o oposto das demais."""
    oposto = (lit[0], not lit[1])
    novo = []
    for c in cs:
        if lit in c:
            continue
        novo.append(c - {oposto} if oposto in c else c)
    return novo


def _resolver(cs, atrib, log, ind):
    pad = "    " * ind
    atrib = dict(atrib)
    while True:
        if any(len(c) == 0 for c in cs):
            log.append(f"{pad}✗ Conflito: apareceu a cláusula vazia {{}}.")
            return None
        if not cs:
            log.append(f"{pad}✓ Nenhuma cláusula restante: todas satisfeitas.")
            return atrib

        unit = next((c for c in _ordenado(cs) if len(c) == 1), None)
        if unit is not None:
            lit = next(iter(unit))
            atrib[lit[0]] = lit[1]
            log.append(f"{pad}• Propagação unitária: {_clausula_str(unit)} força {lit[0]} = {'V' if lit[1] else 'F'}")
            cs = _simplifica(cs, lit)
            log.append(f"{pad}    restam: {_conjunto_str(cs)}")
            continue

        lits = set().union(*cs)
        puro = next((l for l in sorted(lits, key=lambda l: (l[0], not l[1])) if (l[0], not l[1]) not in lits), None)
        if puro is not None:
            atrib[puro[0]] = puro[1]
            log.append(f"{pad}• Literal puro: {puro[0]} só aparece {'positivo' if puro[1] else 'negado'} "
                       f"=> {puro[0]} = {'V' if puro[1] else 'F'}")
            cs = _simplifica(cs, puro)
            log.append(f"{pad}    restam: {_conjunto_str(cs)}")
            continue
        break

    var = sorted({l[0] for c in cs for l in c})[0]
    for val in (True, False):
        log.append(f"{pad}? Decisão: tentar {var} = {'V' if val else 'F'}")
        r = _resolver(_simplifica(cs, (var, val)), {**atrib, var: val}, log, ind + 1)
        if r is not None:
            return r
        log.append(f"{pad}↩ Retrocesso: {var} = {'V' if val else 'F'} falhou.")
    return None


def dpll(clausulas):
    """clausulas: lista de frozensets de literais (nome, positivo?). Retorna (modelo|None, log)."""
    log = [f"Cláusulas: {_conjunto_str(clausulas)}", ""]
    modelo = _resolver([frozenset(c) for c in clausulas], {}, log, 0)
    return modelo, log


def verificar_satisfatibilidade(f: Formula):
    """Gera a FNC (passos), roda o DPLL e devolve (texto, satisfatível?, modelo)."""
    out = []
    fnc, passos, conjunto = forma_normal(f, "FNC")
    out.append("=" * 60)
    out.append("  PASSO 1: FNC da fórmula")
    out.append("=" * 60)
    out.append(formatar_passos(f, passos))
    out.append(f"\nFNC:  {para_str(fnc)}")
    out.append("")
    out.append("=" * 60)
    out.append("  PASSO 2: DPLL sobre a FNC")
    out.append("=" * 60)
    modelo, log = dpll(conjunto)
    out.extend(log)
    out.append("")

    if modelo is None:
        out.append("RESULTADO: INSATISFATÍVEL (nenhuma valoração torna a fórmula verdadeira).")
        return "\n".join(out), False, None

    livres = [a for a in variaveis(f) if a not in modelo]
    completo = {a: modelo.get(a, True) for a in variaveis(f)}
    assert avaliar(f, completo), "BUG: modelo do DPLL não satisfaz a fórmula original!"
    vf = {True: "V", False: "F"}
    out.append("RESULTADO: SATISFATÍVEL")
    out.append("Modelo: " + ", ".join(f"{a}={vf[v]}" for a, v in sorted(completo.items())))
    if livres:
        out.append(f"(átomos livres, qualquer valor serve: {', '.join(livres)}; usei V)")
    out.append(f"Conferência: a fórmula vale {vf[avaliar(f, completo)]} nessa valoração.")
    return "\n".join(out), True, completo
