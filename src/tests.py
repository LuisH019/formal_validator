import os
from pathlib import Path
from src.regular import AutomatoIPv4
from src.context_free import AutomatoPilhaLLC
from src.recursive import criar_mt_ww

def ler_casos_teste(caminho_arquivo):
    """
    Lê o arquivo de testes .txt associado e converte para uma lista de tuplas (cadeia, bool_esperado).
    A lógica lida com a remoção de espaços e ignora possíveis linhas em branco.
    """
    casos = []
    with open(caminho_arquivo, 'r', encoding='utf-8') as f:
        for linha in f:
            linha = linha.strip()
            if linha and not linha.startswith('#'):
                partes = linha.split(',')
                cadeia = partes[0]
                esperado = partes[1].strip().upper() == 'TRUE'
                casos.append((cadeia, esperado))
    return casos

def executar_bateria(nome_nivel, funcao_processamento, casos):
    """
    Motor de execução genérico. Aplica a função de transição principal de qualquer
    reconhecedor sobre a bateria de testes e tabula os resultados esperados x obtidos.
    """
    print(f"\n{'='*65}")
    print(f"BATERIA DE TESTES: {nome_nivel}")
    print(f"{'='*65}")
    print(f"{'Cadeia':<15} | {'Esperado':<10} | {'Obtido':<10} | {'Passos':<8} | {'Status'}")
    print("-" * 65)
    
    for cadeia, esperado in casos:
        aceito, passos = funcao_processamento(cadeia)
        status = "PASS" if aceito == esperado else "FAIL"
        print(f"{cadeia if cadeia else '(vazia)':<15} | {str(esperado):<10} | {str(aceito):<10} | {passos:<8} | {status}")

def log_passo_a_passo_dfa(dfa, cadeia):
    """
    Reconstrói e exibe a evolução exata dos estados do DFA símbolo a símbolo.
    """
    print("\n--- Execução Passo a Passo: DFA ---")
    print(f"Cadeia de Entrada: '{cadeia}'")
    estado_atual = dfa.estado_inicial
    
    passo = 1
    for simbolo in cadeia:
        if simbolo not in dfa.alfabeto:
            prox_estado = 'q_err'
        else:
            prox_estado = dfa.transicoes.get((estado_atual, simbolo), 'q_err')
            
        print(f"Passo {passo}: [Estado {estado_atual}] --(Lê '{simbolo}')--> [Estado {prox_estado}]")
        estado_atual = prox_estado
        passo += 1
        
    print(f"-> Resultado Final: {'Aceito (Estado Final Alcançado)' if estado_atual in dfa.estados_finais else 'Rejeitado'}")

def log_passo_a_passo_pda(pda, cadeia):
    """
    Renderiza o comportamento de empilhamento e desempilhamento do PDA a cada transição.
    """
    print("\n--- Execução Passo a Passo: PDA ---")
    print(f"Cadeia de Entrada: '{cadeia}'")
    estado_atual = pda.estado_inicial
    pilha = [pda.simbolo_base_pilha]
    
    fita = list(cadeia) + ['']
    passo = 1
    
    for simbolo in fita:
        simbolo_str = simbolo if simbolo != '' else 'ε (fim da cadeia)'
        
        if not pilha:
            print(f"Passo {passo}: Fita lendo '{simbolo_str}' | Pilha vazia! Transição forçada para q_err.")
            estado_atual = 'q_err'
            break
            
        topo = pilha.pop()
        transicao = pda.transicoes.get((estado_atual, simbolo, topo))
        
        if transicao is None:
            print(f"Passo {passo}: [Estado {estado_atual}] --(Lê '{simbolo_str}', Pop '{topo}')--> Transição Inexistente (q_err)")
            estado_atual = 'q_err'
            break
            
        prox_estado, novos_simbolos = transicao
        print(f"Passo {passo}: [Estado {estado_atual}] --(Lê '{simbolo_str}', Pop '{topo}', Push {novos_simbolos})--> [Estado {prox_estado}]")
        estado_atual = prox_estado
        pilha.extend(novos_simbolos)
        passo += 1
        
    print(f"-> Resultado Final: {'Aceito (Estado Final Alcançado)' if estado_atual in pda.estados_finais else 'Rejeitado'}")

def log_passo_a_passo_mt(mt, cadeia):
    """
    Simula a MT renderizando visualmente o trecho visitado da fita em cada momento,
    acompanhado da direção do movimento da cabeça mecânica.
    """
    print("\n--- Execução Passo a Passo: Máquina de Turing ---")
    print(f"Cadeia Inicial: '{cadeia}'")
    fita = {i: char for i, char in enumerate(cadeia)} if cadeia else {0: mt.branco}
    cabeca = 0
    estado_atual = mt.estado_inicial
    
    passo = 1
    limite_passos = 100 
    
    while estado_atual not in mt.estados_finais and passo <= limite_passos:
        simbolo_lido = fita.get(cabeca, mt.branco)
        transicao = mt.transicoes.get((estado_atual, simbolo_lido))
        
        min_idx = min(fita.keys())
        max_idx = max(fita.keys())
        fita_visivel = "".join([fita.get(i, mt.branco) for i in range(min_idx, max_idx + 1)])
        idx_relativo = cabeca - min_idx
        
        # Marcador visual simulando o cursor físico da cabeça de leitura
        cursor = " " * idx_relativo + "^"
        
        if transicao is None:
            print(f"\nPasso {passo}: {estado_atual}")
            print(f"Fita: {fita_visivel}\n      {cursor} (Lê '{simbolo_lido}') -> PARADA DE REJEIÇÃO")
            break
        
        prox_estado, simbolo_escrito, direcao = transicao
        print(f"\nPasso {passo}: {estado_atual}")
        print(f"Fita: {fita_visivel}\n      {cursor} (Lê '{simbolo_lido}') -> Escreve '{simbolo_escrito}', Move {direcao}, Vai para {prox_estado}")
        
        fita[cabeca] = simbolo_escrito
        estado_atual = prox_estado
        
        if direcao == 'R':
            cabeca += 1
        elif direcao == 'L':
            cabeca -= 1
            
        passo += 1
        
    if passo > limite_passos:
        print("-> Interrompido: Limite de passos de log (100) atingido para evitar overflow visual no terminal.")
    print(f"\n-> Resultado Final: {'Aceito (Estado de Aceitação Alcançado)' if estado_atual in mt.estados_finais else 'Rejeitado'}")

def main():
    # Caminho seguro e relativo para a pasta testes superior
    pasta_testes = Path(__file__).resolve().parent.parent / 'tests'
    
    dfa = AutomatoIPv4()
    pda = AutomatoPilhaLLC()
    mt_ww = criar_mt_ww()
    
    # Extração dos dados do sistema de arquivos
    testes_lr = ler_casos_teste(pasta_testes / 'tests_regular.txt')
    testes_llc = ler_casos_teste(pasta_testes / 'tests_context_free.txt')
    testes_r = ler_casos_teste(pasta_testes / 'tests_recursive.txt')
    
    executar_bateria("Nível 1 - LR (DFA - Validador de IPv4)", dfa.processar_cadeia, testes_lr)
    executar_bateria("Nível 2 - LLC (PDA - Expressões Balanceadas)", pda.processar_cadeia, testes_llc)
    executar_bateria("Nível 3 - R (MT - Cópia w#w)", mt_ww.processar_cadeia, testes_r)
    
    print("\n\n" + "="*65)
    print("LOGS VISUAIS DE EXECUÇÃO PASSO A PASSO")
    print("="*65)
    
    log_passo_a_passo_dfa(dfa, "10.0.0.1") 
    log_passo_a_passo_dfa(dfa, "192..1.1") 
    
    log_passo_a_passo_pda(pda, "({x})") 
    log_passo_a_passo_pda(pda, "([)]") 
    
    log_passo_a_passo_mt(mt_ww, "01#01") 
    log_passo_a_passo_mt(mt_ww, "01#10") 

if __name__ == '__main__':
    main()