"""
main.py - Menu da Questão 1.   Rode:  python main.py

Notação:  ~  &  v  ->  <->     (átomos = letras MAIÚSCULAS: P, Q, R...)
Também vale:  ¬ ∧ ∨ → ↔
"""
import sys

from equivalencias import verificar_equivalencia
from normal_forms import forma_normal, formatar_passos
from parser import ErroSintaxe, classificar, para_str, parse, tabela_verdade
from sat import verificar_satisfatibilidade

# Evita erro de acentuação/símbolos (≡, ⊤, └─) no terminal do Windows
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

MENU = """
╔══════════════════════════════════════════════════════════╗
║          LÓGICA PROPOSICIONAL  -  Questão 1              ║
╠══════════════════════════════════════════════════════════╣
║  1) Equivalência de duas sentenças (álgebra + tabela)    ║
║  2) Forma Normal Conjuntiva (FNC)                        ║
║  3) Forma Normal Disjuntiva (FND)                        ║
║  4) Satisfatibilidade (FNC + DPLL)                       ║
║  5) Tabela-verdade de uma sentença                       ║
║  0) Sair                                                 ║
╚══════════════════════════════════════════════════════════╝
Notação:  ~  &  v  ->  <->    (átomos: P, Q, R... maiúsculos)"""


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
        else:
            print("Opção inválida.")


if __name__ == "__main__":
    main()
