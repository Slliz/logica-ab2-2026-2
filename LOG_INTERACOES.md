# Log de Interações com LLM — Lista de Lógica AB2 (2026.2)

**LLM utilizada:** Claude (Anthropic)
**Linguagem escolhida:** Python 3.10+
**Estilo:** pair programming (LLM propõe/escreve, aluno revisa, testa, corrige e decide)

---

## Interação 1 — Planejamento
- **Pedido do aluno:** Ajuda para implementar as Questões 1 e 2 da lista.
- **Contribuição da LLM:** Propôs a arquitetura (núcleo comum + módulos por questão), lembrou do log (Obs1) e alertou que a dedução com só 6 regras pode não provar todos os argumentos válidos.
- **Contribuição do aluno:** Aprovou o plano.

## Interação 2 — Escolha da linguagem e notação
- **Pedido do aluno:** Qual a melhor linguagem?
- **Contribuição da LLM:** Recomendou Python (justificou) e perguntou a notação do professor.
- **Contribuição do aluno:** Decidiu usar Python; informou a notação: `~ & v -> <->`.

## Interação 3 — Núcleo (`parser.py`)
- **Pedido do aluno:** Seguir com a implementação.
- **Contribuição da LLM:** Escreveu tokenizer, parser (descida recursiva), AST, impressão, avaliador e tabela-verdade; testou com round-trip e casos de erro.
- **Contribuição do aluno:** _(preencher: o que você revisou, testou, alterou)_

## Interação 4 — Instalação e primeiro teste
- **Pedido do aluno:** Como testar? Python não foi encontrado.
- **Contribuição da LLM:** Explicou como rodar e como instalar o Python (PATH).
- **Contribuição do aluno:** Instalou o Python e executou `python parser.py` com sucesso.

## Interação 5 — Questão 1 completa (`normal_forms.py`, `equivalencias.py`, `sat.py`, `main.py`, `testes.py`)
- **Pedido do aluno:** Continuar com a equivalência, FNC, FND e SAT.
- **Contribuição da LLM:**
  - Escreveu o motor de reescrita (Bicondicional, Condicional, Dupla negação, De Morgan, Distributividade, Idempotência, Complemento, Identidade, Absorção) registrando a lei aplicada em cada passo.
  - Escolheu o método algébrico de equivalência: levar as duas fórmulas à FNC completa e comparar.
  - Implementou o DPLL (propagação unitária, literal puro, decisão com retrocesso) e o menu.
  - Escreveu `testes.py`, que compara tudo com força bruta em 400 fórmulas aleatórias.
  - Corrigiu a impressão (mais parênteses) e uma mensagem de erro do parser após revisar a saída.
- **Contribuição do aluno:** _(preencher: rodou o menu, testou suas próprias fórmulas, comparou as leis com a tabela da sala, ajustes feitos...)_

<!-- Copie o bloco acima para cada nova interação. Seja específico sobre quem fez o quê. -->
