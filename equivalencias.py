"""
equivalencias.py - Questão 1 (i): verifica se duas fórmulas são equivalentes,
(a) por tabela-verdade e (b) algebricamente.

Método algébrico:
  Leva as DUAS fórmulas à FNC *completa* (toda cláusula contém todos os átomos),
  usando só equivalências da tabela. Essa forma é única para cada função
  booleana; logo, se as formas são iguais, as fórmulas são equivalentes, e
  se diferem, não são.
"""
from __future__ import annotations

from normal_forms import forma_normal, formatar_passos
from parser import Formula, equivalentes_por_tabela, para_str, tabela_verdade, variaveis


def verificar_equivalencia(f: Formula, g: Formula):
    """Retorna (texto_do_relatorio, equivalentes_por_tabela, equivalentes_por_algebra)."""
    atomos = sorted(set(variaveis(f)) | set(variaveis(g)))
    out = []

    # --- (a) tabela-verdade -------------------------------------------
    out.append("=" * 60)
    out.append("  (a) TABELA-VERDADE")
    out.append("=" * 60)
    out.append(tabela_verdade(f, g))
    eq_t, ce = equivalentes_por_tabela(f, g)
    if eq_t:
        out.append("\nAs duas colunas finais são IDÊNTICAS  =>  as fórmulas são EQUIVALENTES.")
    else:
        vf = {True: "V", False: "F"}
        val = ", ".join(f"{k}={vf[v]}" for k, v in ce.items())
        out.append(f"\nAs colunas DIFEREM (ex.: com {val})  =>  NÃO são equivalentes.")

    # --- (b) álgebra ----------------------------------------------------
    out.append("")
    out.append("=" * 60)
    out.append("  (b) ÁLGEBRA (tabela de equivalências)")
    out.append("=" * 60)
    out.append("Estratégia: levar as duas à FNC completa (todos os átomos em")
    out.append("toda cláusula) e comparar; essa forma é única.\n")

    rf, pf, cf = forma_normal(f, "FNC", atomos)
    rg, pg, cg = forma_normal(g, "FNC", atomos)

    out.append(f"--- Fórmula 1:  {para_str(f)}")
    out.append(formatar_passos(f, pf))
    out.append(f"\n--- Fórmula 2:  {para_str(g)}")
    out.append(formatar_passos(g, pg))

    eq_a = set(cf) == set(cg)
    out.append("")
    out.append(f"Forma canônica da fórmula 1:  {para_str(rf)}")
    out.append(f"Forma canônica da fórmula 2:  {para_str(rg)}")
    if eq_a:
        out.append("\nAs formas canônicas são IGUAIS (a menos de comutatividade/associatividade)")
        out.append("=>  as fórmulas são EQUIVALENTES.")
    else:
        out.append("\nAs formas canônicas são DIFERENTES  =>  as fórmulas NÃO são equivalentes.")

    out.append("")
    out.append("Conclusão: " + ("EQUIVALENTES" if eq_a else "NÃO EQUIVALENTES")
               + "  (tabela-verdade e álgebra "
               + ("concordam)." if eq_a == eq_t else "DISCORDAM: há um bug, avise o professor/LLM!)"))
    return "\n".join(out), eq_t, eq_a
