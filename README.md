# Lógica Proposicional — Lista AB2 (2026.2)

**Disciplina:** Lógica · **Professor:** Evandro Costa
**Aluno(a):** Ethan Victor Bezerra de Melo · **Matrícula:** 2026022893
Sistemas desenvolvidos em **Python 3.10+** em estilo *pair programming* com uma LLM (Claude, da Anthropic).
Todas as interações com a LLM e a contribuição de cada parte estão documentadas em [`LOG_INTERACOES.md`](LOG_INTERACOES.md).

## Como executar

```bash
python main.py      # menu interativo (Questão 1)
python testes.py    # testes automáticos (comparam tudo com a tabela-verdade)
```

Não há dependências externas, só o Python 3.10 ou mais novo.

## Notação

| Conectivo | Símbolo | Alternativa |
|---|---|---|
| Negação | `~` | `¬` |
| Conjunção | `&` | `∧` |
| Disjunção | `v` | `∨` |
| Condicional | `->` | `→` |
| Bicondicional | `<->` | `↔` |

Átomos são letras **maiúsculas** (`P`, `Q`, `R`...). Precedência: `~` > `&` > `v` > `->` > `<->`.

## Questão 1 — Equivalência, FNC, FND e SAT

| Item | O que faz | Onde está |
|---|---|---|
| (i) | Equivalência de duas sentenças por **tabela-verdade** e por **álgebra** (leva as duas à FNC completa, que é única, e compara) | `equivalencias.py` |
| (ii) | Converte para **FNC**, mostrando a lei aplicada em cada passo | `normal_forms.py` |
| (iii) | Converte para **FND**, mostrando a lei aplicada em cada passo | `normal_forms.py` |
| (iv) | **Satisfatibilidade** sobre a FNC com o algoritmo **DPLL** (propagação unitária, literal puro, decisão com retrocesso) | `sat.py` |

Leis usadas: Bicondicional, Condicional, Dupla negação, De Morgan, Distributividade, Idempotência, Complemento, Identidade, Absorção, Comutatividade e Associatividade.

## Estrutura

```
.
├── main.py             # menu
├── parser.py           # tokenizer, parser, AST, avaliador, tabela-verdade
├── normal_forms.py     # reescrita algébrica: FNC e FND
├── equivalencias.py    # Q1(i)
├── sat.py              # Q1(iv) - DPLL
├── testes.py           # testes automáticos
├── LOG_INTERACOES.md   # documentação das interações com a LLM (Obs1)
└── README.md
```

## Questão 2

_Em desenvolvimento._
