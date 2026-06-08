import streamlit as st
import time
from src.regular import AutomatoIPv4
from src.context_free import AutomatoPilhaLLC
from src.recursive import criar_mt_ww

st.set_page_config(page_title="Simulador de Autômatos", layout="centered")

st.title("Simulador Visual da Hierarquia de Chomsky")
st.markdown("Validação formal utilizando Autômatos Finitos, de Pilha e Máquinas de Turing.")

nivel = st.sidebar.selectbox(
    "Escolha o Reconhecedor Formal:",
    [
        "1. Linguagem Regular (IPv4 - DFA)",
        "2. Linguagem Livre de Contexto (Expressões - PDA)",
        "3. Linguagem Recursiva (Cópia - MT)"
    ]
)

entrada = st.text_input("Digite a cadeia a ser processada:")
animar = st.sidebar.checkbox("Ativar Animação Passo a Passo", value=True)
velocidade = st.sidebar.slider("Velocidade da animação (segundos)", 0.1, 2.0, 0.5)

if st.button("Processar Cadeia"):
    if not entrada and "MT" not in nivel:
        st.warning("Insira uma cadeia válida.")
    else:
        container_visual = st.empty()
        
        if "DFA" in nivel:
            dfa = AutomatoIPv4()
            estado_atual = dfa.estado_inicial
            
            for i, simbolo in enumerate(entrada):
                if simbolo not in dfa.alfabeto:
                    estado_atual = 'q_err'
                else:
                    estado_atual = dfa.transicoes.get((estado_atual, simbolo), 'q_err')
                
                if animar:
                    fita_formatada = entrada[:i] + f"**[{simbolo}]**" + entrada[i+1:]
                    with container_visual.container():
                        st.markdown(f"### Lendo: `{simbolo}`")
                        st.markdown(f"**Fita:** {fita_formatada}")
                        st.info(f"**Estado Atual:** {estado_atual}")
                    time.sleep(velocidade)
            
            aceito = estado_atual in dfa.estados_finais
            if aceito:
                st.success("Cadeia Aceita! O DFA parou em um estado final.")
            else:
                st.error("Cadeia Rejeitada! O DFA não parou em um estado de aceitação ou caiu no sumidouro.")

        elif "PDA" in nivel:
            pda = AutomatoPilhaLLC()
            estado_atual = pda.estado_inicial
            pilha = [pda.simbolo_base_pilha]
            fita = list(entrada) + ['']
            
            for i, simbolo in enumerate(fita):
                simb_str = simbolo if simbolo != '' else 'ε (Fim)'
                if not pilha:
                    estado_atual = 'q_err'
                    break
                    
                topo = pilha.pop()
                transicao = pda.transicoes.get((estado_atual, simbolo, topo))
                
                if animar:
                    with container_visual.container():
                        fita_exibida = "".join(fita[:-1])
                        cursor = entrada[:i] + f"**[{simb_str}]**" + entrada[i+1:] if simbolo != '' else fita_exibida + "**[ε]**"
                        st.markdown(f"### Fita: {cursor}")
                        st.info(f"**Estado:** {estado_atual} | **Leu:** `{simb_str}` | **Pop:** `{topo}`")
                        st.code(f"Pilha: {pilha + [topo]} (Anterior) \nPilha: {pilha if not transicao else pilha + transicao[1]} (Nova)", language="text")
                    time.sleep(velocidade)

                if transicao is None:
                    estado_atual = 'q_err'
                    break
                    
                proximo_estado, novos_simbolos = transicao
                estado_atual = proximo_estado
                pilha.extend(novos_simbolos)
                
            aceito = estado_atual in pda.estados_finais
            if aceito:
                st.success("Cadeia Aceita! Expressão matematicamente balanceada.")
            else:
                st.error("Cadeia Rejeitada! Aninhamento incorreto ou incompleto detectado.")

        elif "MT" in nivel:
            mt = criar_mt_ww()
            fita_dict = {i: char for i, char in enumerate(entrada)} if entrada else {0: mt.branco}
            cabeca = 0
            estado_atual = mt.estado_inicial
            passo = 0
            
            while estado_atual not in mt.estados_finais and passo < 200:
                simbolo_lido = fita_dict.get(cabeca, mt.branco)
                transicao = mt.transicoes.get((estado_atual, simbolo_lido))
                
                if animar:
                    min_idx = min(fita_dict.keys())
                    max_idx = max(fita_dict.keys())
                    
                    fita_visivel = ""
                    cursor_linha = ""
                    for i in range(min_idx, max_idx + 1):
                        char = fita_dict.get(i, mt.branco)
                        fita_visivel += char
                        if i == cabeca:
                            cursor_linha += "^"
                        else:
                            cursor_linha += " "
                            
                    with container_visual.container():
                        st.markdown(f"### Passo: {passo}")
                        st.code(f"{fita_visivel}\n{cursor_linha}", language="text")
                        st.info(f"**Estado:** {estado_atual}")
                    time.sleep(velocidade)

                if transicao is None:
                    break
                    
                prox_estado, sim_escrito, direcao = transicao
                fita_dict[cabeca] = sim_escrito
                estado_atual = prox_estado
                
                if direcao == 'R':
                    cabeca += 1
                elif direcao == 'L':
                    cabeca -= 1
                    
                passo += 1
                
            aceito = estado_atual in mt.estados_finais
            if aceito:
                st.success(f"Cadeia Aceita! Operação concluída em {passo} movimentos na fita.")
            else:
                st.error(f"Cadeia Rejeitada! Máquina travou no estado {estado_atual}.")