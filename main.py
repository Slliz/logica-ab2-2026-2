"""
main.py - Menu das Questões 1 e 2.   Rode:  python main.py

Notação:  ~  &  v  ->  <->     (átomos = letras MAIÚSCULAS: P, Q, R...)
Também vale:  ¬ ∧ ∨ → ↔
"""
import sys

from equivalencias import verificar_equivalencia
from normal_forms import forma_normal, formatar_passos
from parser import ErroSintaxe, classificar, para_str, parse, tabela_verdade
from sat import verificar_satisfatibilidade
from consequencia import relatorio_consequencia
from deducao import relatorio_deducao
from traducao import (ErroTraducao, argumento_str, eh_notacao_logica, formatar, negar,
                      parse_argumento_logico, traduzir, unir)

# Evita erro de acentuação/símbolos (≡, ⊤, └─) no terminal do Windows
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

MENU = """
╔══════════════════════════════════════════════════════════╗
║              LÓGICA PROPOSICIONAL  -  AB2                ║
╠══════════════════════════════════════════════════════════╣
║  QUESTÃO 1                                               ║
║   1) Equivalência de duas sentenças (álgebra + tabela)   ║
║   2) Forma Normal Conjuntiva (FNC)                       ║
║   3) Forma Normal Disjuntiva (FND)                       ║
║   4) Satisfatibilidade (FNC + DPLL)                      ║
║   5) Tabela-verdade de uma sentença                      ║
║  QUESTÃO 2                                               ║
║   6) Traduzir argumento (português -> lógica)            ║
║   7) Validade por dedução natural                        ║
║   8) Validade por consequência lógica (2 teoremas)       ║
║   9) Tudo: traduzir + dedução + consequência             ║
║  0) Sair                                                 ║
╚══════════════════════════════════════════════════════════╝
Notação:  ~  &  v  ->  <->    (átomos: P, Q, R... maiúsculos)"""

AJUDA_ARG = """
Digite o argumento e termine com uma LINHA VAZIA. Duas formas:
  a) Em português:   Se chove, então a rua molha. Chove. Logo, a rua molha.
  b) Em lógica:      P -> Q ; P |- Q        (separador da conclusão: |-  ou  ⊢  ou  ∴)
"""


def ler_formula(msg):
    while True:
        try:
            texto = input(msg).strip()
        except EOFError:
            sys.exit(0)
        if texto.lower() in ("voltar", "sair"):
            return None
        try:
            return parse(texto)
        except ErroSintaxe as e:
            print(f"  ✗ Fórmula inválida: {e}  (digite 'voltar' para cancelar)")


def ler_argumento():
    """Lê um argumento (português ou lógica). Retorna (premissas, conclusao) ou None."""
    print(AJUDA_ARG)
    linhas = []
    while True:
        try:
            l = input("> ")
        except EOFError:
            break
        if not l.strip():
            if linhas:
                break
            continue
        if l.strip().lower() in ("voltar", "sair"):
            return None
        linhas.append(l)
    texto = "\n".join(linhas)
    if not texto.strip():
        return None
    try:
        if eh_notacao_logica(texto):
            prem, concl = parse_argumento_logico(texto)
            print("\nArgumento:  " + argumento_str(prem, concl))
            return prem, concl
        tr = traduzir(texto)
    except ErroTraducao as e:
        print(f"  ✗ {e}")
        return None
    while True:
        print()
        print(formatar(tr))
        print("\nCorrigir? 'unir X Y' (X e Y são a mesma proposição) | 'neg X Y' (Y é a negação de X)")
        try:
            cmd = input("Comando (ENTER para continuar): ").split()
        except EOFError:
            cmd = []
        if not cmd:
            return tr.premissas, tr.conclusao
        try:
            if len(cmd) == 3 and cmd[0].lower() == "unir":
                unir(tr, cmd[1].upper(), cmd[2].upper())
            elif len(cmd) == 3 and cmd[0].lower() in ("neg", "negar"):
                negar(tr, cmd[1].upper(), cmd[2].upper())
            else:
                print("  ✗ Comando não reconhecido.")
        except ErroTraducao as e:
            print(f"  ✗ {e}")


def mostrar_normal(modo):
    f = ler_formula("Sentença: ")
    if f is None:
        return
    r, passos, _ = forma_normal(f, modo)
    print(f"\nDerivação da {modo}:\n")
    print(formatar_passos(f, passos))
    print(f"\n{modo}:  {para_str(r)}")


def main():
    while True:
        print(MENU)
        try:
            op = input("Opção: ").strip()
        except EOFError:
            break
        print()
        if op == "0":
            print("Até mais!")
            break
        elif op == "1":
            f = ler_formula("Sentença 1: ")
            g = ler_formula("Sentença 2: ") if f is not None else None
            if f is not None and g is not None:
                print()
                print(verificar_equivalencia(f, g)[0])
        elif op == "2":
            mostrar_normal("FNC")
        elif op == "3":
            mostrar_normal("FND")
        elif op == "4":
            f = ler_formula("Sentença: ")
            if f is not None:
                print()
                print(verificar_satisfatibilidade(f)[0])
        elif op == "5":
            f = ler_formula("Sentença: ")
            if f is not None:
                print()
                print(tabela_verdade(f, passo_a_passo=True))
                print(f"\nClassificação: {classificar(f)}")
        elif op in ("6", "7", "8", "9"):
            arg = ler_argumento()
            if arg is None:
                continue
            prem, concl = arg
            if op in ("7", "9"):
                print("\n" + "=" * 64 + "\n  DEDUÇÃO NATURAL\n" + "=" * 64)
                print(relatorio_deducao(prem, concl)[0])
            if op in ("8", "9"):
                print("\n" + "=" * 64 + "\n  CONSEQUÊNCIA LÓGICA\n" + "=" * 64)
                print(relatorio_consequencia(prem, concl)[0])
        else:
            print("Opção inválida.")


if __name__ == "__main__":
    main()
