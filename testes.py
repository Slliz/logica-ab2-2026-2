"""
testes.py - Teste automático da Questão 1.
Gera fórmulas aleatórias e confere cada módulo contra a tabela-verdade (força bruta).
Rode:  python testes.py
"""
import random

from equivalencias import verificar_equivalencia
from normal_forms import eh_fnc, eh_fnd, forma_normal
from parser import (And, Iff, Imp, Not, Or, Var, avaliar, equivalentes_por_tabela,
                    parse, para_str, valoracoes, variaveis)
from sat import verificar_satisfatibilidade

random.seed(2026)
ATOMOS = ["P", "Q", "R"]


def aleatoria(prof):
    if prof == 0 or random.random() < 0.15:
        return Var(random.choice(ATOMOS))
    if random.random() < 0.2:
        return Not(aleatoria(prof - 1))
    op = random.choice([And, Or, Imp, Iff])
    return op(aleatoria(prof - 1), aleatoria(prof - 1))


def satisfatível_forca_bruta(f):
    return any(avaliar(f, v) for v in valoracoes(variaveis(f)))


N = 400
for i in range(N):
    f, g = aleatoria(3), aleatoria(3)

    # 1. parse(para_str(f)) == f
    assert parse(para_str(f)) == f, f"round-trip falhou: {para_str(f)}"

    # 2. FNC e FND são equivalentes à original e têm a estrutura certa
    for modo, teste in (("FNC", eh_fnc), ("FND", eh_fnd)):
        r, _, _ = forma_normal(f, modo)
        assert teste(r), f"{modo} com estrutura errada: {para_str(f)} => {para_str(r)}"
        assert equivalentes_por_tabela(f, r)[0], f"{modo} NÃO equivalente: {para_str(f)} => {para_str(r)}"

    # 3. Álgebra concorda com tabela-verdade
    _, eq_t, eq_a = verificar_equivalencia(f, g)
    assert eq_t == eq_a, f"discordância: {para_str(f)}  vs  {para_str(g)}  (tabela={eq_t}, álgebra={eq_a})"

    # 4. SAT concorda com força bruta
    _, sat, modelo = verificar_satisfatibilidade(f)
    assert sat == satisfatível_forca_bruta(f), f"SAT errado para {para_str(f)}"
    if sat:
        assert avaliar(f, modelo)

# Casos clássicos (equivalências conhecidas)
pares = [
    ("P -> Q", "~Q -> ~P", True),
    ("P -> Q", "~P v Q", True),
    ("~(P & Q)", "~P v ~Q", True),
    ("P <-> Q", "(P -> Q) & (Q -> P)", True),
    ("P & (Q v R)", "(P & Q) v (P & R)", True),
    ("P v (P & Q)", "P", True),
    ("(P v Q) & (~P v Q)", "Q", True),
    ("P -> Q", "Q -> P", False),
    ("P & ~P", "Q & ~Q", True),
    ("P v ~P", "Q v ~Q", True),
    ("P v Q", "P & Q", False),
]
for a, b, esperado in pares:
    _, eq_t, eq_a = verificar_equivalencia(parse(a), parse(b))
    assert eq_t == eq_a == esperado, f"{a} vs {b}: tabela={eq_t}, álgebra={eq_a}, esperado={esperado}"

print(f"OK: {N} fórmulas aleatórias e {len(pares)} casos clássicos passaram.")
print("    (FNC, FND, equivalência algébrica e SAT conferidos com a tabela-verdade)")
