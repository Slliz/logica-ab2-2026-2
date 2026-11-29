"""
parser.py - Núcleo do sistema de lógica proposicional.

Notação aceita (o professor usa a primeira de cada par):
    negação        ~   (ou ¬)
    conjunção      &   (ou ∧)
    disjunção      v   (ou ∨)      <- 'v' minúsculo é SEMPRE o "ou"
    condicional    ->  (ou →)
    bicondicional  <-> (ou ↔)
    átomos         letras MAIÚSCULAS: P, Q, R, ...   (por isso 'v' não conflita)

Precedência (da mais forte para a mais fraca):
    ~  >  &  >  v  >  ->  >  <->
    '->' é associativo à direita:  P -> Q -> R  ==  P -> (Q -> R)
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from itertools import product


# ----------------------------------------------------------------------
# AST
# ----------------------------------------------------------------------
@dataclass(frozen=True)
class Var:
    nome: str


@dataclass(frozen=True)
class Not:
    f: "Formula"


@dataclass(frozen=True)
class And:
    a: "Formula"
    b: "Formula"


@dataclass(frozen=True)
class Or:
    a: "Formula"
    b: "Formula"


@dataclass(frozen=True)
class Imp:
    a: "Formula"
    b: "Formula"


@dataclass(frozen=True)
class Iff:
    a: "Formula"
    b: "Formula"


@dataclass(frozen=True)
class Const:
    """⊤ (True) ou ⊥ (False). Só aparece em resultados internos; o parser não as lê."""
    valor: bool


Formula = Var | Not | And | Or | Imp | Iff | Const


# ----------------------------------------------------------------------
# Tokenizer
# ----------------------------------------------------------------------
class ErroSintaxe(Exception):
    pass


_SUBSTITUICOES = {"¬": "~", "∧": "&", "∨": "v", "→": "->", "↔": "<->", "⇒": "->", "⇔": "<->"}
_TOKEN = re.compile(r"\s*(<->|->|[~&()]|v|[A-Z])")


def tokenizar(texto: str) -> list[str]:
    for k, v in _SUBSTITUICOES.items():
        texto = texto.replace(k, v)
    tokens, pos = [], 0
    texto = texto.rstrip()
    while pos < len(texto):
        m = _TOKEN.match(texto, pos)
        if not m:
            trecho = texto[pos:].strip()[:1]
            raise ErroSintaxe(f"Símbolo inválido '{trecho}' (átomos são letras MAIÚSCULAS).")
        tokens.append(m.group(1))
        pos = m.end()
    return tokens


# ----------------------------------------------------------------------
# Parser (descida recursiva)
#   bicond := cond ('<->' cond)*
#   cond   := disj ('->' cond)?
#   disj   := conj ('v' conj)*
#   conj   := neg  ('&' neg)*
#   neg    := '~' neg | '(' bicond ')' | ATOMO
# ----------------------------------------------------------------------
class _Parser:
    def __init__(self, tokens: list[str]):
        self.t = tokens
        self.i = 0

    def _ver(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def _consome(self, esperado=None):
        tok = self._ver()
        if tok is None:
            raise ErroSintaxe("Fórmula terminou inesperadamente.")
        if esperado and tok != esperado:
            raise ErroSintaxe(f"Esperava '{esperado}', mas encontrei '{tok}'.")
        self.i += 1
        return tok

    def bicond(self):
        esq = self.cond()
        while self._ver() == "<->":
            self._consome()
            esq = Iff(esq, self.cond())
        return esq

    def cond(self):
        esq = self.disj()
        if self._ver() == "->":
            self._consome()
            return Imp(esq, self.cond())
        return esq

    def disj(self):
        esq = self.conj()
        while self._ver() == "v":
            self._consome()
            esq = Or(esq, self.conj())
        return esq

    def conj(self):
        esq = self.neg()
        while self._ver() == "&":
            self._consome()
            esq = And(esq, self.neg())
        return esq

    def neg(self):
        tok = self._ver()
        if tok == "~":
            self._consome()
            return Not(self.neg())
        if tok == "(":
            self._consome()
            f = self.bicond()
            self._consome(")")
            return f
        if tok is not None and re.fullmatch(r"[A-Z]", tok):
            self._consome()
            return Var(tok)
        raise ErroSintaxe(f"Token inesperado: {tok!r}.")


def parse(texto: str) -> Formula:
    """Converte texto em AST. Levanta ErroSintaxe se a fórmula for inválida."""
    tokens = tokenizar(texto)
    if not tokens:
        raise ErroSintaxe("Fórmula vazia.")
    p = _Parser(tokens)
    f = p.bicond()
    if p._ver() is not None:
        raise ErroSintaxe(f"Sobrou '{p._ver()}' no final da fórmula.")
    return f


# ----------------------------------------------------------------------
# Impressão (com o mínimo de parênteses, sem mudar o significado)
# ----------------------------------------------------------------------
_PREC = {Iff: 1, Imp: 2, Or: 3, And: 4, Not: 5, Var: 6, Const: 6}


def para_str(f: Formula) -> str:
    def par(filho, cond):
        s = para_str(filho)
        return f"({s})" if cond else s

    p = _PREC[type(f)]
    match f:
        case Var(n):
            return n
        case Const(v):
            return "⊤" if v else "⊥"
        case Not(x):
            return "~" + par(x, _PREC[type(x)] < 5)
        case And(a, b):
            return f"{par(a, _PREC[type(a)] < p)} & {par(b, _PREC[type(b)] <= p)}"
        case Or(a, b):
            return f"{par(a, _PREC[type(a)] < p)} v {par(b, _PREC[type(b)] <= p)}"
        case Imp(a, b):
            return f"{par(a, _PREC[type(a)] <= p)} -> {par(b, _PREC[type(b)] < p)}"
        case Iff(a, b):
            return f"{par(a, _PREC[type(a)] <= p)} <-> {par(b, _PREC[type(b)] <= p)}"


# ----------------------------------------------------------------------
# Semântica
# ----------------------------------------------------------------------
def variaveis(f: Formula) -> list[str]:
    """Átomos da fórmula, em ordem alfabética."""
    match f:
        case Var(n):
            return [n]
        case Const(_):
            return []
        case Not(x):
            return variaveis(x)
        case And(a, b) | Or(a, b) | Imp(a, b) | Iff(a, b):
            return sorted(set(variaveis(a)) | set(variaveis(b)))


def avaliar(f: Formula, v: dict[str, bool]) -> bool:
    match f:
        case Var(n):
            return v[n]
        case Const(c):
            return c
        case Not(x):
            return not avaliar(x, v)
        case And(a, b):
            return avaliar(a, v) and avaliar(b, v)
        case Or(a, b):
            return avaliar(a, v) or avaliar(b, v)
        case Imp(a, b):
            return (not avaliar(a, v)) or avaliar(b, v)
        case Iff(a, b):
            return avaliar(a, v) == avaliar(b, v)


def valoracoes(atomos: list[str]):
    """Gera todas as valorações, na ordem usual (V...V primeiro)."""
    for vals in product([True, False], repeat=len(atomos)):
        yield dict(zip(atomos, vals))


def subformulas(f: Formula) -> list[Formula]:
    """Subfórmulas em ordem de avaliação (das menores para a maior), sem repetição."""
    vistas, out = set(), []

    def rec(x):
        match x:
            case Var(_) | Const(_):
                pass
            case Not(a):
                rec(a)
            case And(a, b) | Or(a, b) | Imp(a, b) | Iff(a, b):
                rec(a)
                rec(b)
        if x not in vistas:
            vistas.add(x)
            out.append(x)

    rec(f)
    return out


def tabela_verdade(*formulas: Formula, passo_a_passo: bool = False) -> str:
    """
    Monta a tabela-verdade como texto.
    - Com várias fórmulas: uma coluna para cada uma (útil p/ equivalência).
    - Com passo_a_passo=True: uma coluna para cada subfórmula (didático).
    """
    atomos = sorted({a for f in formulas for a in variaveis(f)})
    if passo_a_passo:
        colunas = []
        for f in formulas:
            for s in subformulas(f):
                if not isinstance(s, (Var, Const)) and s not in colunas:
                    colunas.append(s)
    else:
        colunas = list(formulas)

    cab = atomos + [para_str(c) for c in colunas]
    larg = [max(len(h), 1) for h in cab]
    vf = lambda b: "V" if b else "F"

    linhas = [" | ".join(h.center(w) for h, w in zip(cab, larg))]
    linhas.append("-+-".join("-" * w for w in larg))
    for val in valoracoes(atomos):
        cel = [vf(val[a]) for a in atomos] + [vf(avaliar(c, val)) for c in colunas]
        linhas.append(" | ".join(c.center(w) for c, w in zip(cel, larg)))
    return "\n".join(linhas)


def classificar(f: Formula) -> str:
    """'tautologia', 'contradição' ou 'contingência'."""
    res = {avaliar(f, v) for v in valoracoes(variaveis(f))}
    if res == {True}:
        return "tautologia"
    if res == {False}:
        return "contradição"
    return "contingência"


def equivalentes_por_tabela(f: Formula, g: Formula) -> tuple[bool, dict | None]:
    """Retorna (equivalentes?, contra-exemplo ou None)."""
    atomos = sorted(set(variaveis(f)) | set(variaveis(g)))
    for val in valoracoes(atomos):
        if avaliar(f, val) != avaliar(g, val):
            return False, val
    return True, None


if __name__ == "__main__":
    f = parse("P -> Q")
    g = parse("~Q -> ~P")
    print(para_str(f), "  e  ", para_str(g))
    print(tabela_verdade(f, g))
    ok, ce = equivalentes_por_tabela(f, g)
    print("Equivalentes!" if ok else f"Não equivalentes. Contra-exemplo: {ce}")
