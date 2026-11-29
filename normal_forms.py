"""
normal_forms.py - Formas Normais (FNC e FND) por reescrita algébrica.

Cada passo aplica UMA equivalência da tabela e é registrado com o nome da lei.

Fases (nesta ordem de prioridade):
  1. Bicondicional      A <-> B  ≡  (A -> B) & (B -> A)
  2. Condicional        A -> B   ≡  ~A v B
  3. Dupla negação      ~~A      ≡  A
  4. De Morgan          ~(A & B) ≡  ~A v ~B      ~(A v B) ≡ ~A & ~B
  5. Distributividade   (FNC: v sobre &)  /  (FND: & sobre v)
  6. Simplificação      Idempotência, Complemento, Identidade, Absorção,
                        Comutatividade/Associatividade (ordenação)

Um "passo" é a tupla (nome_da_lei, lei_em_texto, formula_resultante).
"""
from __future__ import annotations

from parser import And, Const, Formula, Iff, Imp, Not, Or, Var, para_str

# ----------------------------------------------------------------------
# Regras de reescrita sobre a árvore
# ----------------------------------------------------------------------
LEIS = {
    "Bicondicional": "A <-> B  ≡  (A -> B) & (B -> A)",
    "Condicional": "A -> B  ≡  ~A v B",
    "Dupla negação": "~~A  ≡  A",
    "De Morgan": "~(A & B) ≡ ~A v ~B   |   ~(A v B) ≡ ~A & ~B",
}
LEI_DIST = {
    "FNC": "A v (B & C)  ≡  (A v B) & (A v C)",
    "FND": "A & (B v C)  ≡  (A & B) v (A & C)",
}


def _bicond(f):
    if isinstance(f, Iff):
        return And(Imp(f.a, f.b), Imp(f.b, f.a))


def _cond(f):
    if isinstance(f, Imp):
        return Or(Not(f.a), f.b)


def _dupla(f):
    if isinstance(f, Not) and isinstance(f.f, Not):
        return f.f.f


def _demorgan(f):
    if isinstance(f, Not):
        x = f.f
        if isinstance(x, And):
            return Or(Not(x.a), Not(x.b))
        if isinstance(x, Or):
            return And(Not(x.a), Not(x.b))


def _dist_fnc(f):  # A v (B & C)  ->  (A v B) & (A v C)
    if isinstance(f, Or):
        if isinstance(f.b, And):
            return And(Or(f.a, f.b.a), Or(f.a, f.b.b))
        if isinstance(f.a, And):
            return And(Or(f.a.a, f.b), Or(f.a.b, f.b))


def _dist_fnd(f):  # A & (B v C)  ->  (A & B) v (A & C)
    if isinstance(f, And):
        if isinstance(f.b, Or):
            return Or(And(f.a, f.b.a), And(f.a, f.b.b))
        if isinstance(f.a, Or):
            return Or(And(f.a.a, f.b), And(f.a.b, f.b))


def _aplicar(f: Formula, regra):
    """Aplica a regra na primeira posição (pré-ordem) onde ela casar. None se não casar."""
    r = regra(f)
    if r is not None:
        return r
    if isinstance(f, (Var, Const)):
        return None
    if isinstance(f, Not):
        n = _aplicar(f.f, regra)
        return None if n is None else Not(n)
    n = _aplicar(f.a, regra)
    if n is not None:
        return type(f)(n, f.b)
    n = _aplicar(f.b, regra)
    if n is not None:
        return type(f)(f.a, n)
    return None


def reescrever(f: Formula, modo: str):
    """Leva f até a estrutura de FNC/FND (ainda sem simplificar). Retorna (formula, passos)."""
    dist = _dist_fnc if modo == "FNC" else _dist_fnd
    regras = [
        ("Bicondicional", _bicond, LEIS["Bicondicional"]),
        ("Condicional", _cond, LEIS["Condicional"]),
        ("Dupla negação", _dupla, LEIS["Dupla negação"]),
        ("De Morgan", _demorgan, LEIS["De Morgan"]),
        ("Distributividade", dist, LEI_DIST[modo]),
    ]
    passos, atual = [], f
    while True:
        for nome, regra, lei in regras:
            novo = _aplicar(atual, regra)
            if novo is not None:
                passos.append((nome, lei, novo))
                atual = novo
                break
        else:
            return atual, passos


# ----------------------------------------------------------------------
# Conjuntos de cláusulas (FNC) / termos (FND)
#   literal  = (nome, positivo?)
#   cláusula = lista/conjunto de literais
# ----------------------------------------------------------------------
def _ord_lit(l):
    return (l[0], not l[1])  # positivo antes do negativo


def _chave(c):
    ls = sorted(c, key=_ord_lit)
    return (len(ls), [_ord_lit(l) for l in ls])


def _lit_formula(l):
    return Var(l[0]) if l[1] else Not(Var(l[0]))


def _fold(op, itens, vazio):
    if not itens:
        return vazio
    r = itens[0]
    for x in itens[1:]:
        r = op(r, x)
    return r


def construir(cs, modo: str) -> Formula:
    """Monta a fórmula a partir de uma lista de cláusulas (listas de literais)."""
    externo, interno = (And, Or) if modo == "FNC" else (Or, And)
    cls = [_fold(interno, [_lit_formula(l) for l in c], Const(modo == "FND")) for c in cs]
    return _fold(externo, cls, Const(modo == "FNC"))


def _folhas(f, tipo):
    if isinstance(f, tipo):
        return _folhas(f.a, tipo) + _folhas(f.b, tipo)
    return [f]


def _literal(f):
    if isinstance(f, Var):
        return (f.nome, True)
    if isinstance(f, Not) and isinstance(f.f, Var):
        return (f.f.nome, False)
    raise ValueError(f"Não é literal: {para_str(f)}")


def extrair(f: Formula, modo: str):
    externo, interno = (And, Or) if modo == "FNC" else (Or, And)
    return [[_literal(l) for l in _folhas(c, interno)] for c in _folhas(f, externo)]


def _ordenado(cs):
    return [sorted(c, key=_ord_lit) for c in sorted(cs, key=_chave)]


# ----------------------------------------------------------------------
# Simplificação
# ----------------------------------------------------------------------
_LEIS_SIMPL = {
    "FNC": dict(
        idem_lit="A v A  ≡  A",
        comp="A v ~A  ≡  ⊤    e    B & ⊤  ≡  B",
        idem_cl="A & A  ≡  A",
        abs_="A & (A v B)  ≡  A",
    ),
    "FND": dict(
        idem_lit="A & A  ≡  A",
        comp="A & ~A  ≡  ⊥    e    B v ⊥  ≡  B",
        idem_cl="A v A  ≡  A",
        abs_="A v (A & B)  ≡  A",
    ),
}
_LEI_COM_ASSOC = "A v B ≡ B v A ;  (A v B) v C ≡ A v (B v C)   (idem. para &)"


def simplificar(lista, modo: str, formula_antes: Formula):
    L = _LEIS_SIMPL[modo]
    passos = []
    estado = [list(c) for c in lista]

    # 1. Idempotência dentro de cada cláusula
    novo, mudou = [], False
    for c in estado:
        vistos = []
        for l in c:
            if l not in vistos:
                vistos.append(l)
        mudou |= len(vistos) != len(c)
        novo.append(vistos)
    if mudou:
        estado = novo
        passos.append(("Idempotência", L["idem_lit"], construir(estado, modo)))

    # 2. Cláusulas tautológicas (FNC) / termos contraditórios (FND)
    sem = [c for c in estado if not any((n, not p) in c for n, p in c)]
    if len(sem) != len(estado):
        estado = sem
        passos.append(("Complemento e Identidade", L["comp"], construir(estado, modo)))

    # 3. Cláusulas repetidas
    vistos, novo = [], []
    for c in estado:
        fs = frozenset(c)
        if fs not in vistos:
            vistos.append(fs)
            novo.append(c)
    if len(novo) != len(estado):
        estado = novo
        passos.append(("Idempotência", L["idem_cl"], construir(estado, modo)))

    # 4. Absorção
    fss = [frozenset(c) for c in estado]
    mant = [c for c, fs in zip(estado, fss) if not any(o < fs for o in fss)]
    if len(mant) != len(estado):
        estado = mant
        passos.append(("Absorção", L["abs_"], construir(estado, modo)))

    # 5. Ordenação canônica (comutatividade/associatividade)
    final = _ordenado({frozenset(c) for c in estado})
    f_final = construir(final, modo)
    ultimo = passos[-1][2] if passos else formula_antes
    if para_str(f_final) != para_str(ultimo):
        passos.append(("Comutatividade e Associatividade", _LEI_COM_ASSOC, f_final))
    return [frozenset(c) for c in final], passos


def expandir(conjunto, atomos, modo: str):
    """
    Deixa toda cláusula com TODOS os átomos (forma normal completa, que é única).
    FNC: C ≡ C v ⊥ ≡ C v (X & ~X) ≡ (C v X) & (C v ~X)      (dual para FND)
    """
    lei = {
        "FNC": "C  ≡  C v (X & ~X)  ≡  (C v X) & (C v ~X)      [Identidade, Complemento, Distributividade]",
        "FND": "C  ≡  C & (X v ~X)  ≡  (C & X) v (C & ~X)      [Identidade, Complemento, Distributividade]",
    }[modo]
    passos, atual = [], set(conjunto)
    for x in atomos:
        novo, mudou = set(), False
        for c in atual:
            if any(n == x for n, _ in c):
                novo.add(c)
            else:
                mudou = True
                novo.add(c | {(x, True)})
                novo.add(c | {(x, False)})
        if mudou:
            atual = novo
            f = construir(_ordenado(atual), modo)
            passos.append((f"Expansão em {x}", lei.replace("X", x), f))
    return sorted(atual, key=_chave), passos


# ----------------------------------------------------------------------
# API pública
# ----------------------------------------------------------------------
def forma_normal(f: Formula, modo: str, atomos: list[str] | None = None):
    """
    modo: "FNC" ou "FND".
    atomos: se dado, expande até a forma COMPLETA sobre esses átomos (usado p/ comparar).
    Retorna (formula_resultante, passos, conjunto_de_clausulas).
    """
    estrutura, passos = reescrever(f, modo)
    conjunto, p2 = simplificar(extrair(estrutura, modo), modo, estrutura)
    passos += p2
    if atomos is not None:
        conjunto, p3 = expandir(conjunto, atomos, modo)
        passos += p3
    return construir(_ordenado(conjunto), modo), passos, conjunto


def formatar_passos(inicial: Formula, passos) -> str:
    linhas = [f"      {para_str(inicial)}"]
    for i, (nome, lei, f) in enumerate(passos, 1):
        linhas.append(f"{i:>3}.  ≡ {para_str(f)}")
        linhas.append(f"           └─ {nome}:  {lei}")
    return "\n".join(linhas)


def eh_fnc(f: Formula) -> bool:
    try:
        extrair(f, "FNC")
        return True
    except (ValueError, AttributeError):
        return isinstance(f, Const)


def eh_fnd(f: Formula) -> bool:
    try:
        extrair(f, "FND")
        return True
    except (ValueError, AttributeError):
        return isinstance(f, Const)
