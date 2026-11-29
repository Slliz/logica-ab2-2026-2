"""
deducao.py - Questão 2 (ii): validade de argumentos por DEDUÇÃO NATURAL.

Regras (exatamente as da lista):
    MP   Modus Ponens:           P -> Q , P        produz  Q
    MT   Modus Tollens:          P -> Q , ~Q       produz  ~P
    SH   Silogismo Hipotético:   P -> Q , Q -> R   produz  P -> R
    SD   Silogismo Disjuntivo:   P v Q , ~P        produz  Q
    I&   Introdução do &:        P , Q             produz  P & Q
    E&   Eliminação do &:        P & Q             produz  P   (ou Q)

Método:
  1. Saturação ("forward chaining"): aplica MP, MT, SH, SD e E& até nada novo surgir.
     Esse conjunto é finito, então o algoritmo sempre termina.
  2. I& é usada "sob demanda" (senão geraria conjunções infinitas): só para montar a
     conclusão (se for conjunção) ou o antecedente de uma implicação.
  3. Se a conclusão apareceu, reconstrói a prova mínima (só as linhas necessárias).

Se NÃO provou, o sistema decide pela tabela-verdade se o argumento é inválido ou se
é válido mas as 6 regras não bastam (elas não têm dupla negação, prova condicional,
regras para <->, etc.).
"""
from __future__ import annotations

from consequencia import argumento_valido
from parser import And, Formula, Iff, Imp, Not, Or, para_str

# O texto da lista define o SD como  "P v Q, ~P produz Q".  Se quiser aceitar também
# "P v Q, ~Q produz P" (usa a comutatividade do v), troque para True.
SD_SIMETRICO = False


class _Estado:
    def __init__(self, premissas):
        self.base: dict = {}   # formula -> (regra, [formulas usadas])
        self.ordem: list = []  # ordem de derivação
        for p in premissas:
            self.add(p, "Premissa", [])

    def add(self, f, regra, refs) -> bool:
        if f in self.base:
            return False
        self.base[f] = (regra, refs)
        self.ordem.append(f)
        return True


def _saturar(st: _Estado):
    mudou = True
    while mudou:
        mudou = False
        atuais = list(st.ordem)
        for f in atuais:
            if isinstance(f, And):
                for parte in (f.a, f.b):
                    mudou |= st.add(parte, "E&", [f])
            elif isinstance(f, Imp):
                if f.a in st.base:
                    mudou |= st.add(f.b, "MP", [f, f.a])
                if Not(f.b) in st.base:
                    mudou |= st.add(Not(f.a), "MT", [f, Not(f.b)])
                for g in atuais:
                    if isinstance(g, Imp) and g.a == f.b:
                        mudou |= st.add(Imp(f.a, g.b), "SH", [f, g])
            elif isinstance(f, Or):
                if Not(f.a) in st.base:
                    mudou |= st.add(f.b, "SD", [f, Not(f.a)])
                if SD_SIMETRICO and Not(f.b) in st.base:
                    mudou |= st.add(f.a, "SD", [f, Not(f.b)])


def _construir(alvo, st: _Estado) -> bool:
    """Tenta obter 'alvo' (conjunção) por I& a partir do que já foi derivado."""
    if alvo in st.base:
        return True
    if isinstance(alvo, And) and _construir(alvo.a, st) and _construir(alvo.b, st):
        st.add(alvo, "I&", [alvo.a, alvo.b])
        return True
    return False


def demonstrar(premissas: list[Formula], conclusao: Formula):
    """Retorna (provado, linhas, usadas_nao). linhas = [(n, formula, justificativa)]."""
    st = _Estado(premissas)
    while True:
        _saturar(st)
        novo = False
        alvos = [conclusao] + [f.a for f in list(st.ordem) if isinstance(f, Imp) and isinstance(f.a, And)]
        for a in alvos:
            if a not in st.base and isinstance(a, And):
                antes = len(st.ordem)
                _construir(a, st)
                novo |= len(st.ordem) > antes
        if not novo:
            break

    if conclusao not in st.base:
        return False, [], []

    # prova mínima: só o que a conclusão realmente usa
    precisa, pilha = set(), [conclusao]
    while pilha:
        x = pilha.pop()
        if x in precisa:
            continue
        precisa.add(x)
        pilha.extend(st.base[x][1])

    prem_unicas = []
    for p in premissas:
        if p not in prem_unicas:
            prem_unicas.append(p)
    linhas_f = prem_unicas + [f for f in st.ordem if f in precisa and f not in prem_unicas]
    num = {f: i for i, f in enumerate(linhas_f, 1)}
    linhas = []
    for f in linhas_f:
        regra, refs = st.base[f]
        just = "Premissa" if regra == "Premissa" else f"{regra} {','.join(str(num[r]) for r in refs)}"
        linhas.append((num[f], f, just))
    nao_usadas = [p for p in prem_unicas if p not in precisa]
    return True, linhas, nao_usadas


def relatorio_deducao(premissas: list[Formula], conclusao: Formula):
    """Retorna (texto, provado?)."""
    out = ["Regras permitidas: MP, MT, SH, SD, I&, E&", ""]
    if any(isinstance(sub, Iff) for f in premissas + [conclusao] for sub in _subs(f)):
        out.append("⚠ Há '<->' no argumento, e as 6 regras não manipulam '<->'.\n")

    provado, linhas, nao_usadas = demonstrar(premissas, conclusao)
    if provado:
        larg = max(len(para_str(f)) for _, f, _ in linhas)
        for n, f, just in linhas:
            out.append(f"{n:>3}. {para_str(f):<{larg}}   {just}")
        out.append("")
        out.append(f"∴ {para_str(conclusao)}   (linha {linhas[-1][0]})   ✓ ARGUMENTO VÁLIDO (provado por dedução natural)")
        if nao_usadas:
            out.append("   (premissas não usadas na prova: " + ", ".join(para_str(p) for p in nao_usadas) + ")")
        return "\n".join(out), True

    valido, contra = argumento_valido(premissas, conclusao)
    out.append("Não consegui derivar a conclusão com essas 6 regras.")
    if valido:
        out.append("")
        out.append("Pela tabela-verdade o argumento é VÁLIDO, mas as 6 regras não bastam para prová-lo")
        out.append("(faltam, por exemplo, dupla negação, prova condicional/por absurdo, regras do v e do <->).")
        out.append("Use a verificação por CONSEQUÊNCIA LÓGICA (opção 8), que decide qualquer caso.")
        if not SD_SIMETRICO and any(isinstance(sub, Or) for f in premissas for sub in _subs(f)):
            out.append("Dica: o SD aqui segue a lista (P v Q, ~P => Q). Se sua turma também aceita")
            out.append("(P v Q, ~Q => P), coloque SD_SIMETRICO = True no início de deducao.py.")
    else:
        vf = {True: "V", False: "F"}
        out.append("")
        out.append("O argumento é INVÁLIDO: existe valoração com todas as premissas V e a conclusão F:")
        out.append("   " + ", ".join(f"{k}={vf[v]}" for k, v in contra.items()))
        out.append("Logo, nenhuma prova existe (as regras são corretas).")
    return "\n".join(out), False


def _subs(f):
    yield f
    match f:
        case Not(x):
            yield from _subs(x)
        case And(a, b) | Or(a, b) | Imp(a, b) | Iff(a, b):
            yield from _subs(a)
            yield from _subs(b)
