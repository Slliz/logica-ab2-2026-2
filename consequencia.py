"""
consequencia.py - Questão 2 (iii): validade por CONSEQUÊNCIA LÓGICA.

Um argumento  P1, ..., Pn ⊢ Q  é válido  sse  {P1,...,Pn} ⊨ Q  (Q é consequência lógica).

Os dois teoremas (ajuste os textos abaixo se os da sua turma forem diferentes):

  TEOREMA 1 (da Dedução):   {P1,...,Pn} ⊨ Q   sse   (P1 & ... & Pn) -> Q   é uma TAUTOLOGIA.
  TEOREMA 2 (do Absurdo):   {P1,...,Pn} ⊨ Q   sse   P1 & ... & Pn & ~Q     é uma CONTRADIÇÃO
                                                    (insatisfatível).
"""
from __future__ import annotations

from normal_forms import forma_normal
from parser import (And, Formula, Imp, Not, avaliar, classificar, para_str, valoracoes,
                    variaveis)
from sat import dpll

TEOREMA_1 = "{P1,...,Pn} ⊨ Q   sse   (P1 & ... & Pn) -> Q   é uma TAUTOLOGIA"
TEOREMA_2 = "{P1,...,Pn} ⊨ Q   sse   P1 & ... & Pn & ~Q   é uma CONTRADIÇÃO (insatisfatível)"
MAX_ATOMOS_TABELA = 6


def _conj(premissas):
    r = None
    for p in premissas:
        r = p if r is None else And(r, p)
    return r


def formula_teorema1(premissas, conclusao) -> Formula:
    c = _conj(premissas)
    return conclusao if c is None else Imp(c, conclusao)


def formula_teorema2(premissas, conclusao) -> Formula:
    c = _conj(premissas)
    return Not(conclusao) if c is None else And(c, Not(conclusao))


def argumento_valido(premissas, conclusao):
    """Decisão direta (força bruta). Retorna (válido?, contra-exemplo|None)."""
    atomos = sorted({a for f in premissas + [conclusao] for a in variaveis(f)})
    for v in valoracoes(atomos):
        if all(avaliar(p, v) for p in premissas) and not avaliar(conclusao, v):
            return False, v
    return True, None


def _tabela(colunas, atomos) -> str:
    cab = atomos + [t for t, _ in colunas]
    larg = [len(h) for h in cab]
    vf = lambda b: "V" if b else "F"
    linhas = [" | ".join(h.center(w) for h, w in zip(cab, larg)), "-+-".join("-" * w for w in larg)]
    for v in valoracoes(atomos):
        cel = [vf(v[a]) for a in atomos] + [vf(avaliar(f, v)) for _, f in colunas]
        linhas.append(" | ".join(c.center(w) for c, w in zip(cel, larg)))
    return "\n".join(linhas)


def _vf(v):
    return ", ".join(f"{k}={'V' if x else 'F'}" for k, x in v.items())


def relatorio_consequencia(premissas: list[Formula], conclusao: Formula):
    """Retorna (texto, válido_pelo_T1, válido_pelo_T2)."""
    atomos = sorted({a for f in premissas + [conclusao] for a in variaveis(f)})
    n = len(premissas)
    rot_conj = "(P1 & ... & Pn)" if n > 1 else "P1"
    out = []
    mostra = len(atomos) <= MAX_ATOMOS_TABELA

    out.append("Premissas:")
    for i, p in enumerate(premissas, 1):
        out.append(f"   P{i} = {para_str(p)}")
    out.append(f"Conclusão (o Q dos teoremas):  {para_str(conclusao)}")

    # ---------------- Teorema 1 ----------------
    f1 = formula_teorema1(premissas, conclusao)
    out += ["", "=" * 64, "  TEOREMA 1", "=" * 64, TEOREMA_1, f"Fórmula:  {para_str(f1)}", ""]
    if mostra:
        cols = [(f"P{i}", p) for i, p in enumerate(premissas, 1)] + [("Concl.", conclusao),
                                                                       (f"{rot_conj} -> Q", f1)]
        out.append(_tabela(cols, atomos))
        out.append("")
    cls1 = classificar(f1)
    ok1 = cls1 == "tautologia"
    if ok1:
        out.append("A última coluna é V em TODAS as linhas  =>  é tautologia  =>  Q é consequência lógica.")
    else:
        _, contra = argumento_valido(premissas, conclusao)
        out.append(f"A fórmula é {cls1}: é F em {_vf(contra)} (premissas V e Q F)  =>  NÃO é tautologia.")
    out.append("Resultado pelo Teorema 1:  " + ("ARGUMENTO VÁLIDO ✓" if ok1 else "ARGUMENTO INVÁLIDO ✗"))

    # ---------------- Teorema 2 ----------------
    f2 = formula_teorema2(premissas, conclusao)
    out += ["", "=" * 64, "  TEOREMA 2", "=" * 64, TEOREMA_2, f"Fórmula:  {para_str(f2)}", ""]
    if mostra:
        cols = [(f"P{i}", p) for i, p in enumerate(premissas, 1)] + [("~Concl.", Not(conclusao)),
                                                                       (f"{rot_conj} & ~Q", f2)]
        out.append(_tabela(cols, atomos))
        out.append("")
    cls2 = classificar(f2)
    ok2 = cls2 == "contradição"
    if ok2:
        out.append("A última coluna é F em TODAS as linhas  =>  é contradição  =>  Q é consequência lógica.")
    else:
        _, contra = argumento_valido(premissas, conclusao)
        out.append(f"A fórmula é {cls2}: é V em {_vf(contra)}  =>  NÃO é contradição.")

    # confirmação algorítmica com o SAT solver do item 1(iv)
    fnc, _, conjunto = forma_normal(f2, "FNC")
    modelo, _ = dpll(conjunto)
    out.append(f"Conferência com o DPLL sobre a FNC ({para_str(fnc)}):  "
               + ("INSATISFATÍVEL" if modelo is None else "SATISFATÍVEL"))
    out.append("Resultado pelo Teorema 2:  " + ("ARGUMENTO VÁLIDO ✓" if ok2 else "ARGUMENTO INVÁLIDO ✗"))

    out += ["", "-" * 64,
            "CONCLUSÃO: argumento " + ("VÁLIDO" if ok1 and ok2 else "INVÁLIDO")
            + ("  (os dois teoremas concordam)" if ok1 == ok2 else "  (!! os teoremas DISCORDAM: bug)")]
    return "\n".join(out), ok1, ok2
