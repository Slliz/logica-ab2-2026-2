# Lógica Proposicional — Lista AB2 (2026.2)

**Disciplina:** Lógica · **Professor:** Evandro Costa
**Aluno(a):** Ethan Victor Bezerra de Melo · **Matrícula:** 2026022893

Sistemas desenvolvidos em **Python 3.10+** em estilo *pair programming* com uma LLM (Claude, da Anthropic).
Todas as interações com a LLM e a contribuição de cada parte estão documentadas em [`LOG_INTERACOES.md`](LOG_INTERACOES.md).

## Como executar

```bash
python main.py      # menu interativo (Questões 1 e 2)
python testes.py    # testes automáticos da Questão 1
python testes_q2.py # testes automáticos da Questão 2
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

## Questão 2 — Argumentos

| Item | O que faz | Onde está |
|---|---|---|
| (i) | **Tradução** de português para lógica proposicional, por regras (se...então, somente se, a menos que, nem...nem, ou, e, não...). Mostra o dicionário de átomos e permite corrigir com `unir X Y` e `neg X Y` | `traducao.py` |
| (ii) | **Dedução natural** com MP, MT, SH, SD, I& e E&: saturação + prova mínima numerada com justificativas. Se não prova, diz se o argumento é inválido ou válido-mas-não-provável com essas 6 regras | `deducao.py` |
| (iii) | **Consequência lógica** pelos dois teoremas: (1) (P1&...&Pn) -> Q é tautologia; (2) P1&...&Pn&~Q é contradição (conferido também com o DPLL) | `consequencia.py` |

No menu: opções 6 a 9. O argumento pode ser digitado em português ou já em lógica (`P -> Q ; P |- Q`).

Limitações da tradução: não trata quantificadores (todo/algum/nenhum), sujeito composto ("João e Maria vão") nem "ou...ou" exclusivo; formas verbais diferentes ("chove"/"chova") viram átomos distintos e devem ser unidas com `unir`.

## Estrutura

```
.
├── main.py             # menu
├── parser.py           # tokenizer, parser, AST, avaliador, tabela-verdade
├── normal_forms.py     # reescrita algébrica: FNC e FND
├── equivalencias.py    # Q1(i)
├── sat.py              # Q1(iv) - DPLL
├── traducao.py         # Q2(i)
├── deducao.py          # Q2(ii)
├── consequencia.py     # Q2(iii)
├── testes.py           # testes automáticos (Q1)
├── testes_q2.py        # testes automáticos (Q2)
├── LOG_INTERACOES.md   # documentação das interações com a LLM (Obs1)
└── README.md
```
