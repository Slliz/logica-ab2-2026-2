"""
traducao.py - Questão 2 (i): argumento em português -> lógica proposicional.

Abordagem: regras/padrões (sem internet, sem API). O texto é dividido em
sentenças; cada sentença é decomposta recursivamente, do conectivo que
"amarra menos" para o que "amarra mais":

    "se e somente se"  >  "se ... então" / "se ..., ..."  >  "a menos que"
    >  "somente se"  >  "..., se ..."  >  "nem ... nem"  >  "ou"  >  "e / mas"
    >  negação  >  átomo

O que sobra (sem conectivo) vira um ÁTOMO (P, Q, R...). Frases iguais viram o
mesmo átomo. Como português é ambíguo, o sistema mostra o dicionário de átomos
e permite corrigir:   unir X Y   (X e Y são a mesma proposição)
                      neg X Y    (Y é a negação de X)

Limitações (honestas): não trata quantificadores (todo, algum, nenhum),
sujeito composto ("João e Maria vão") e "ou...ou" exclusivo.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from parser import And, ErroSintaxe, Formula, Iff, Imp, Not, Or, Var, para_str, parse


class ErroTraducao(Exception):
    pass


_LETRAS = "PQRSTUWXYZABCDEFGHIJKLMNO"  # sem 'V' (para não confundir com o "ou")
_F = re.IGNORECASE

_MARC_INI = r"(?:logo|portanto|por conseguinte|consequentemente|donde|por isso|assim sendo|ergo|conclui-se que|concluímos que|concluimos que)"
_MARC_MEIO = r"(?:logo|portanto|por conseguinte|consequentemente|donde|por isso)"
_QUANT = re.compile(r"\b(todo|toda|todos|todas|algum|alguma|alguns|algumas|nenhum|nenhuma|ningu[eé]m|qualquer|existe|existem)\b", _F)


# ----------------------------------------------------------------------
# Contexto: dicionário de átomos
# ----------------------------------------------------------------------
class _Ctx:
    def __init__(self):
        self.atomos: dict[str, str] = {}  # letra -> texto
        self.avisos: list[str] = []

    def atomo(self, chave: str) -> Var:
        for letra, txt in self.atomos.items():
            if txt == chave:
                return Var(letra)
        if len(self.atomos) >= len(_LETRAS):
            raise ErroTraducao("Átomos demais (máximo 25).")
        letra = _LETRAS[len(self.atomos)]
        self.atomos[letra] = chave
        return Var(letra)

    def avisa(self, msg: str):
        if msg not in self.avisos:
            self.avisos.append(msg)


def _limpa(s: str) -> str:
    s = s.strip().strip(".,;:!?").strip()
    return re.sub(r"\s+", " ", s)


def _norm(s: str) -> str:
    s = _limpa(s).lower()
    return re.sub(r"^(que|ent[aã]o)\s+", "", s)


def _folha(s: str, ctx: _Ctx) -> Formula:
    """Átomo, com negação por 'não' (dentro da frase) tratada aqui."""
    t = _norm(s)
    if not t:
        raise ErroTraducao("Encontrei uma parte vazia na frase (verifique vírgulas e conectivos).")
    if _QUANT.search(t):
        ctx.avisa("Há quantificadores (todo/algum/nenhum...): isso é lógica de predicados; "
                  "tratei a frase como um átomo único.")
    neg = False
    m = re.match(r"^n[aã]o\s+(.*)$", t)
    if m:
        t, neg = m.group(1), True
    else:
        m = re.search(r"\bn[aã]o\b", t)
        if m:
            t = re.sub(r"\s+", " ", (t[: m.start()] + t[m.end():]).strip())
            neg = True
    a = ctx.atomo(t)
    return Not(a) if neg else a


# ----------------------------------------------------------------------
# Decomposição de uma sentença
# ----------------------------------------------------------------------
_SE = r"(?:se|caso|quando|sempre que|toda vez que)"


def _frase(s: str, ctx: _Ctx) -> Formula:
    s = _limpa(s)

    # negação de uma sentença inteira
    m = re.match(r"^(?:n[aã]o [eé] verdade que|[eé] falso que|n[aã]o [eé] o caso que|n[aã]o [eé] fato que)\s+(.*)$", s, _F)
    if m:
        return Not(_frase(m.group(1), ctx))

    # bicondicional
    m = re.match(r"^(.*?)\s*,?\s+(?:se e somente se|se e s[oó] se|se, e somente se,|sse)\s*,?\s+(.*)$", s, _F)
    if m:
        return Iff(_frase(m.group(1), ctx), _frase(m.group(2), ctx))

    # Se A, então B
    m = re.match(rf"^{_SE}\s+(.*?)\s*,?\s+ent[aã]o\s+(.*)$", s, _F)
    if m:
        return Imp(_frase(m.group(1), ctx), _frase(m.group(2), ctx))

    # Se A, B
    m = re.match(rf"^{_SE}\s+([^,]+?)\s*,\s*(.*)$", s, _F)
    if m:
        return Imp(_frase(m.group(1), ctx), _frase(m.group(2), ctx))

    # A, a menos que B   =>   ~B -> A
    m = re.match(r"^(.*?)\s*,?\s+(?:a menos que|a n[aã]o ser que|exceto se|salvo se)\s+(.*)$", s, _F)
    if m:
        a = _frase(m.group(1), ctx)  # ordem do texto: define as letras
        b = _frase(m.group(2), ctx)
        return Imp(Not(b), a)

    # A somente se B   =>   A -> B
    m = re.match(r"^(.*?)\s*,?\s+(?:somente se|apenas se|s[oó] se)\s+(.*)$", s, _F)
    if m:
        return Imp(_frase(m.group(1), ctx), _frase(m.group(2), ctx))

    # A, se B   =>   B -> A      (com vírgula, ou com caso/quando/sempre que)
    m = re.match(rf"^(.*?)\s*,\s+{_SE}\s+(.*)$", s, _F) or \
        re.match(r"^(.*?)\s+(?:caso|quando|sempre que|desde que|contanto que)\s+(.*)$", s, _F)
    if m:
        a = _frase(m.group(1), ctx)  # ordem do texto: define as letras
        b = _frase(m.group(2), ctx)
        return Imp(b, a)
    m = re.match(r"^(.*?)\s+se\s+(.*)$", s, _F)  # "Passo se estudo"
    if m:
        ctx.avisa(f"Interpretei '{_limpa(s)}' como condicional (... se ... = B -> A). "
                  "Se esse 'se' for pronome reflexivo (ex.: 'a luz se apaga'), corrija.")
        a = _frase(m.group(1), ctx)
        b = _frase(m.group(2), ctx)
        return Imp(b, a)

    # Nem A nem B   =>   ~A & ~B
    m = re.match(r"^nem\s+(.*?)\s*,?\s+nem\s+(.*)$", s, _F)
    if m:
        return And(Not(_frase(m.group(1), ctx)), Not(_frase(m.group(2), ctx)))

    # Ou A ou B / A ou B
    m = re.match(r"^ou\s+(.*?)\s*,?\s+ou\s+(.*)$", s, _F)
    if m:
        ctx.avisa("Tratei 'ou ... ou ...' como disjunção INCLUSIVA (v). "
                  "Para o 'ou' exclusivo use (A v B) & ~(A & B).")
        return Or(_frase(m.group(1), ctx), _frase(m.group(2), ctx))
    m = re.match(r"^(.*?)\s*,?\s+ou\s+(.*)$", s, _F)
    if m:
        return Or(_frase(m.group(1), ctx), _frase(m.group(2), ctx))

    # A e B / A, mas B
    m = re.match(r"^(.*?)\s*,?\s+(?:e|mas|por[eé]m|contudo|todavia|entretanto)\s+(.*)$", s, _F)
    if m:
        return And(_frase(m.group(1), ctx), _frase(m.group(2), ctx))

    return _folha(s, ctx)


# ----------------------------------------------------------------------
# Texto -> sentenças -> (premissas, conclusão)
# ----------------------------------------------------------------------
@dataclass
class Traducao:
    sentencas: list = field(default_factory=list)  # (texto, formula, papel)
    premissas: list = field(default_factory=list)
    conclusao: Formula | None = None
    atomos: dict = field(default_factory=dict)
    avisos: list = field(default_factory=list)


def _sentencas(texto: str) -> list[str]:
    partes = re.split(r"(?<=[.!?;])\s+|\n+", texto.strip())
    return [p.strip() for p in partes if p.strip(" .!?;")]


def traduzir(texto: str) -> Traducao:
    sents = _sentencas(texto)
    if len(sents) < 2:
        raise ErroTraducao("Preciso de pelo menos 2 sentenças (premissa(s) e conclusão).")

    ctx = _Ctx()
    itens = []  # (texto, papel) em ordem
    for s in sents:
        m = re.match(rf"^{_MARC_INI}\s*,?\s+(.*)$", s, _F)
        if m:
            itens.append((_limpa(m.group(1)), "conclusão"))
            continue
        m = re.match(rf"^(.*?)\s*[,;]?\s+{_MARC_MEIO}\s*,?\s+(.*)$", s, _F)
        if m and _limpa(m.group(1)):
            itens.append((_limpa(m.group(1)), "premissa"))
            itens.append((_limpa(m.group(2)), "conclusão"))
            continue
        itens.append((_limpa(s), "premissa"))

    idx = [i for i, (_, p) in enumerate(itens) if p == "conclusão"]
    if idx:
        ultimo = idx[-1]
        itens = [(t, "premissa" if (p == "conclusão" and i != ultimo) else p) for i, (t, p) in enumerate(itens)]
    else:
        itens[-1] = (itens[-1][0], "conclusão")
        ctx.avisa("Não achei marcador de conclusão (logo, portanto...). Considerei a ÚLTIMA sentença como conclusão.")

    tr = Traducao()
    for texto_s, papel in itens:
        f = _frase(texto_s, ctx)
        tr.sentencas.append((texto_s, f, papel))
        if papel == "conclusão":
            tr.conclusao = f
        else:
            tr.premissas.append(f)
    if not tr.premissas:
        raise ErroTraducao("Não encontrei premissas (só a conclusão).")
    tr.atomos, tr.avisos = ctx.atomos, ctx.avisos
    return tr


# ----------------------------------------------------------------------
# Correções do usuário
# ----------------------------------------------------------------------
def substituir(f: Formula, mapa: dict) -> Formula:
    match f:
        case Var(n):
            return mapa.get(n, f)
        case Not(x):
            return Not(substituir(x, mapa))
        case And(a, b) | Or(a, b) | Imp(a, b) | Iff(a, b):
            return type(f)(substituir(a, mapa), substituir(b, mapa))
    return f


def _aplicar_mapa(tr: Traducao, mapa: dict):
    tr.sentencas = [(t, substituir(f, mapa), p) for t, f, p in tr.sentencas]
    tr.premissas = [substituir(f, mapa) for f in tr.premissas]
    tr.conclusao = substituir(tr.conclusao, mapa)
    for k in mapa:
        tr.atomos.pop(k, None)


def unir(tr: Traducao, a: str, b: str):
    """Trata b como o mesmo átomo que a."""
    _checa(tr, a, b)
    _aplicar_mapa(tr, {b: Var(a)})


def negar(tr: Traducao, a: str, b: str):
    """Trata b como a negação de a  (b := ~a)."""
    _checa(tr, a, b)
    _aplicar_mapa(tr, {b: Not(Var(a))})


def _checa(tr, a, b):
    for x in (a, b):
        if x not in tr.atomos:
            raise ErroTraducao(f"'{x}' não é um átomo atual ({', '.join(tr.atomos)}).")
    if a == b:
        raise ErroTraducao("Informe dois átomos diferentes.")


# ----------------------------------------------------------------------
# Argumento em notação lógica (sem tradução):  P -> Q ; P |- Q
# ----------------------------------------------------------------------
def parse_argumento_logico(texto: str):
    partes = re.split(r"\|-|⊢|∴", texto)
    if len(partes) != 2:
        raise ErroTraducao("Use exatamente um separador de conclusão:  premissa1 ; premissa2 |- conclusão")
    prems = [p for p in re.split(r"[;,\n]", partes[0]) if p.strip()]
    if not prems or not partes[1].strip():
        raise ErroTraducao("Faltam premissas ou conclusão.")
    try:
        return [parse(p) for p in prems], parse(partes[1])
    except ErroSintaxe as e:
        raise ErroTraducao(f"Fórmula inválida: {e}")


def eh_notacao_logica(texto: str) -> bool:
    return bool(re.search(r"\|-|⊢|∴", texto))


# ----------------------------------------------------------------------
# Apresentação
# ----------------------------------------------------------------------
def argumento_str(premissas, conclusao) -> str:
    return ",  ".join(para_str(p) for p in premissas) + "  ⊢  " + para_str(conclusao)


def formatar(tr: Traducao) -> str:
    out = ["Dicionário de átomos:"]
    for letra, txt in tr.atomos.items():
        out.append(f"   {letra} = \"{txt}\"")
    out.append("")
    out.append("Tradução sentença a sentença:")
    for texto, f, papel in tr.sentencas:
        rot = "∴" if papel == "conclusão" else " "
        out.append(f"  {rot} {texto}\n        =>  {para_str(f)}")
    out.append("")
    out.append("Argumento:  " + argumento_str(tr.premissas, tr.conclusao))
    for a in tr.avisos:
        out.append(f"\n⚠ {a}")
    return "\n".join(out)
