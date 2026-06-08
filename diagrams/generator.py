import os
import sys
import graphviz

# Garante que o script encontre a pasta src
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.regular import AutomatoIPv4
from src.context_free import AutomatoPilhaLLC
from src.recursive import criar_mt_ww

def gerar_diagrama_dfa():
    dfa = AutomatoIPv4()
    dot = graphviz.Digraph(comment='DFA IPv4', format='svg', engine='dot')
    dot.attr(rankdir='LR', size='10,5')

    dot.node('start', shape='point')
    dot.edge('start', dfa.estado_inicial)

    for estado in dfa.estados:
        shape = 'doublecircle' if estado in dfa.estados_finais else 'circle'
        dot.node(estado, estado, shape=shape)

    for (origem, simbolo), destino in dfa.transicoes.items():
        if origem != 'q_err' and destino != 'q_err':
            dot.edge(origem, destino, label=simbolo)

    # Agrupa transições para q_err para manter o grafo limpo
    dot.node('q_err', 'q_err', shape='circle', style='filled', fillcolor='lightgrey')
    dot.edge('Qualquer outro', 'q_err', label='Símbolos\nInválidos')

    caminho_saida = os.path.join(os.path.dirname(__file__), 'dfa_regular')
    dot.render(caminho_saida, cleanup=True)
    print(f"Diagrama DFA salvo em {caminho_saida}.svg")

def gerar_diagrama_pda():
    pda = AutomatoPilhaLLC()
    dot = graphviz.Digraph(comment='PDA Balanceamento', format='svg')
    dot.attr(rankdir='LR')

    dot.node('start', shape='point')
    dot.edge('start', pda.estado_inicial)

    for estado in pda.estados:
        shape = 'doublecircle' if estado in pda.estados_finais else 'circle'
        dot.node(estado, estado, shape=shape)

    # Agrupa transições entre mesmos estados
    arestas = {}
    for (origem, simbolo, topo), (destino, nova_pilha) in pda.transicoes.items():
        if origem != 'q_err':
            pilha_str = "".join(nova_pilha) if nova_pilha else "ε"
            simb_str = simbolo if simbolo else "ε"
            label = f"{simb_str}, {topo} → {pilha_str}"
            
            chave = (origem, destino)
            if chave not in arestas:
                arestas[chave] = []
            arestas[chave].append(label)

    for (orig, dest), labels in arestas.items():
        dot.edge(orig, dest, label="\n".join(labels))

    caminho_saida = os.path.join(os.path.dirname(__file__), 'pda_livre_contexto')
    dot.render(caminho_saida, cleanup=True)
    print(f"Diagrama PDA salvo em {caminho_saida}.svg")

def gerar_diagrama_mt():
    mt = criar_mt_ww()
    dot = graphviz.Digraph(comment='Máquina de Turing w#w', format='svg')
    dot.attr(rankdir='LR')

    dot.node('start', shape='point')
    dot.edge('start', mt.estado_inicial)

    for estado in mt.estados:
        shape = 'doublecircle' if estado in mt.estados_finais else 'circle'
        dot.node(estado, estado, shape=shape)

    arestas = {}
    for (origem, simb_lido), (destino, simb_escrito, direcao) in mt.transicoes.items():
        label = f"{simb_lido} → {simb_escrito}, {direcao}"
        chave = (origem, destino)
        if chave not in arestas:
            arestas[chave] = []
        arestas[chave].append(label)

    for (orig, dest), labels in arestas.items():
        dot.edge(orig, dest, label="\n".join(labels))

    caminho_saida = os.path.join(os.path.dirname(__file__), 'mt_recursiva')
    dot.render(caminho_saida, cleanup=True)
    print(f"Diagrama MT salvo em {caminho_saida}.svg")

if __name__ == '__main__':
    gerar_diagrama_dfa()
    gerar_diagrama_pda()
    gerar_diagrama_mt()