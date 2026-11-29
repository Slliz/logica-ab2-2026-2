"""
testes_q2.py - Teste automático da Questão 2.   Rode:  python testes_q2.py
"""
import random

from consequencia import argumento_valido, relatorio_consequencia
from deducao import demonstrar, relatorio_deducao
from parser import And, Iff, Imp, Not, Or, Var, para_str
from traducao import parse_argumento_logico, traduzir, unir, negar

# ----------------------------------------------------------------------
# 1. Tradução: frases -> argumento esperado
# ----------------------------------------------------------------------
casos_traducao = [
    ("Se chove, então a rua fica molhada. Chove. Logo, a rua fica molhada.", "P -> Q,  P  ⊢  Q"),
    ("Se estuda, passa. Não passa. Portanto, não estuda.", "P -> Q,  ~Q  ⊢  ~P"),
    ("Se chove, então a rua molha. Se a rua molha, então o carro suja. Logo, se chove, então o carro suja.",
     "P -> Q,  Q -> R  ⊢  P -> R"),
    ("Ou vai ao cinema ou vai ao teatro. Não vai ao cinema. Logo, vai ao teatro.", "P v Q,  ~P  ⊢  Q"),
    ("Chove e faz frio. Logo, faz frio.", "P & Q  ⊢  Q"),
    ("Passa somente se estuda. Passa. Logo, estuda.", "P -> Q,  P  ⊢  Q"),
    ("Estuda se descansa. Descansa. Logo, estuda.", "Q -> P,  Q  ⊢  P"),
    ("Passa se e somente se estuda. Estuda. Logo, passa.", "P <-> Q,  Q  ⊢  P"),
    ("Nem chove nem neva. Logo, não chove.", "~P & ~Q  ⊢  ~P"),
    ("Se não chove, então vai à praia. Não vai à praia. Logo, chove.", "~P -> Q,  ~Q  ⊢  P"),
    ("Chove, logo a rua molha. Chove. Portanto a rua molha.", None),  # só não pode quebrar
]
for texto, esperado in casos_traducao:
    tr = traduzir(texto)
    obtido = para_str(tr.premissas[0]) if False else None
    from traducao import argumento_str
    s = argumento_str(tr.premissas, tr.conclusao)
    if esperado is not None:
        assert s == esperado, f"\n{texto}\n  esperado: {esperado}\n  obtido:   {s}"

# correções do usuário
tr = traduzir("Se estudo, passo. Não passei. Portanto, não estudei.")
assert len(tr.atomos) == 4
unir(tr, "Q", "R")      # passo == passei
unir(tr, "P", "S")      # estudo == estudei
from traducao import argumento_str
assert argumento_str(tr.premissas, tr.conclusao) == "P -> Q,  ~Q  ⊢  ~P", argumento_str(tr.premissas, tr.conclusao)
tr = traduzir("Vai à praia, a menos que chova. Não chove. Portanto, vai à praia.")
unir(tr, "Q", "R")      # chova == chove (subjuntivo x indicativo)
assert argumento_str(tr.premissas, tr.conclusao) == "~Q -> P,  ~Q  ⊢  P"
tr = traduzir("Se chove, a rua molha. A rua está seca. Logo, não chove.")
negar(tr, "Q", "R")     # seca == não molha
assert argumento_str(tr.premissas, tr.conclusao) == "P -> Q,  ~Q  ⊢  ~P"

# ----------------------------------------------------------------------
# 2. Dedução: argumentos clássicos
# ----------------------------------------------------------------------
classicos = [
    ("P -> Q ; P |- Q", True),                          # MP
    ("P -> Q ; ~Q |- ~P", True),                        # MT
    ("P -> Q ; Q -> R |- P -> R", True),                # SH
    ("P v Q ; ~P |- Q", True),                          # SD
    ("P ; Q |- P & Q", True),                           # I&
    ("P & Q |- Q", True),                               # E&
    ("P -> Q ; Q -> R ; P |- R", True),                 # SH + MP
    ("P -> (Q & R) ; P |- R", True),                    # MP + E&
    ("(P & Q) -> R ; P ; Q |- R", True),                # I& para montar antecedente
    ("P -> Q ; P -> R ; P |- Q & R", True),             # I& na conclusão
    ("P v Q ; ~P ; Q -> R |- R", True),                 # SD + MP
    ("P -> Q ; ~Q ; ~P -> R |- R", True),               # MT + MP
    ("P -> Q ; Q |- P", False),                         # falácia (inválido)
    ("P v Q |- P", False),                              # inválido
    ("P v Q ; ~Q |- P", False),                         # válido, mas SD estrito não prova
    ("~~P |- P", False),                                # válido, mas sem dupla negação
]
for texto, deve_provar in classicos:
    prem, concl = parse_argumento_logico(texto)
    provado, linhas, _ = demonstrar(prem, concl)
    assert provado == deve_provar, f"{texto}: provado={provado}, esperado={deve_provar}"
    if provado:
        assert argumento_valido(prem, concl)[0]
        assert linhas[-1][1] == concl, "a última linha deve ser a conclusão"
        for n, f, just in linhas:  # referências só para linhas anteriores
            if just != "Premissa":
                refs = [int(x) for x in just.split()[1].split(",")]
                assert all(r < n for r in refs), f"{texto}: referência a linha futura em {n}"
    relatorio_deducao(prem, concl)  # não pode quebrar

# ----------------------------------------------------------------------
# 3. Aleatório: toda prova encontrada => argumento válido; T1 == T2 == força bruta
# ----------------------------------------------------------------------
random.seed(7)
ATOMOS = ["P", "Q", "R"]


def aleatoria(prof):
    if prof == 0 or random.random() < 0.25:
        return Var(random.choice(ATOMOS))
    if random.random() < 0.25:
        return Not(aleatoria(prof - 1))
    return random.choice([And, Or, Imp, Iff])(aleatoria(prof - 1), aleatoria(prof - 1))


provas = 0
N = 600
for _ in range(N):
    prem = [aleatoria(2) for _ in range(random.randint(1, 3))]
    concl = aleatoria(2)
    valido, _ = argumento_valido(prem, concl)
    provado, _, _ = demonstrar(prem, concl)
    provas += provado
    assert not provado or valido, f"PROVA INCORRETA: {[para_str(p) for p in prem]} |- {para_str(concl)}"
    _, ok1, ok2 = relatorio_consequencia(prem, concl)
    assert ok1 == ok2 == valido, f"teoremas discordam: {[para_str(p) for p in prem]} |- {para_str(concl)}"

print(f"OK: {len(casos_traducao)} traduções, {len(classicos)} argumentos clássicos e {N} aleatórios "
      f"({provas} provados; nenhuma prova incorreta; Teoremas 1 e 2 sempre concordam com a força bruta).")
