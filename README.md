# Validador de Cadastro, Fórmulas e Integridade (Hierarquia de Chomsky)

Este projeto implementa um sistema de validação formal em três níveis da Hierarquia de Chomsky:
1. Linguagem Regular (DFA): Validação de endereços IPv4.
2. Linguagem Livre de Contexto (PDA): Balanceamento de delimitadores (), [], {}.
3. Linguagem Recursiva (MT): Cópia exata de cadeias binárias (w#w).

O núcleo dos reconhecedores opera exclusivamente via tabelas de transição computacionais (dicionários estáticos), sem uso de desvios lógicos (if/else) para o motor de aceitação principal.

## Estrutura do Projeto
- /src: Contém os simuladores puros (DFA, PDA, MT) e o motor de execução de testes no terminal (testes.py).
- /tests: Matrizes de casos de teste em formato CSV.
- /diagrams: Script automatizado para geração dos grafos direcionados em PDF/PNG a partir dos códigos-fonte.
- app.py: Interface web interativa com animação passo a passo da fita e da pilha.

## Instruções de Execução

1. Instalação de Dependências:
Certifique-se de ter o Python 3.9+ instalado.
pip install -r requirements.txt

*Nota para os diagramas:* A biblioteca Python `graphviz` exige que o binário do Graphviz esteja instalado no sistema operacional (via apt, choco ou brew) e adicionado ao PATH.

2. Testes Automatizados via CLI:
Para rodar a bateria rigorosa de 18 cadeias com tabela esperado vs obtido:
python src/tests.py

3. Gerar Diagramas Formalizados:
Para ler os dicionários do código e exportar as imagens SVG/PDF na pasta diagramas:
python diagrams/generator.py

4. Interface Gráfica Interativa (Streamlit):
Para iniciar o simulador visual no navegador:
streamlit run app.py