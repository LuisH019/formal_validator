class MaquinaTuring:
    def __init__(self, estados, transicoes, estado_inicial, estados_finais, branco='_'):
        """
        Inicializa o simulador da Máquina de Turing.
        A função de transição mapeia: (estado_atual, simbolo_lido) -> (proximo_estado, simbolo_escrito, direcao)
        """
        self.estados = estados
        self.transicoes = transicoes
        self.estado_inicial = estado_inicial
        self.estados_finais = estados_finais
        self.branco = branco

    def processar_cadeia(self, cadeia):
        """
        Motor de execução da MT. Utiliza um dicionário numérico para emular uma fita
        infinita bidirecional em O(1) de acesso.
        Retorna a tupla (booleano_aceitacao, total_de_passos).
        """
        fita = {i: char for i, char in enumerate(cadeia)} if cadeia else {0: self.branco}
        cabeca = 0
        estado_atual = self.estado_inicial
        passos = 0

        while estado_atual not in self.estados_finais:
            # Caso a cabeça atinja um espaço não inicializado da fita, retorna o símbolo branco
            simbolo_lido = fita.get(cabeca, self.branco)
            
            transicao = self.transicoes.get((estado_atual, simbolo_lido))
            if transicao is None:
                # MT "trava" (halt condition) se não houver mapeamento e rejeita
                return False, passos
            
            proximo_estado, simbolo_escrito, direcao = transicao
            
            fita[cabeca] = simbolo_escrito
            estado_atual = proximo_estado
            
            if direcao == 'R':
                cabeca += 1
            elif direcao == 'L':
                cabeca -= 1
                
            passos += 1

        return True, passos

def criar_mt_ww():
    """
    Instancia a máquina de Turing para reconhecer a linguagem w#w.
    """
    transicoes = {
        ('q0', '0'): ('q_find_#_0', 'X', 'R'),
        ('q0', '1'): ('q_find_#_1', 'Y', 'R'),
        ('q0', '#'): ('q_check', '#', 'R'),
        
        ('q_find_#_0', '0'): ('q_find_#_0', '0', 'R'),
        ('q_find_#_0', '1'): ('q_find_#_0', '1', 'R'),
        ('q_find_#_0', '#'): ('q_match_0', '#', 'R'),
        
        ('q_find_#_1', '0'): ('q_find_#_1', '0', 'R'),
        ('q_find_#_1', '1'): ('q_find_#_1', '1', 'R'),
        ('q_find_#_1', '#'): ('q_match_1', '#', 'R'),
        
        ('q_match_0', 'A'): ('q_match_0', 'A', 'R'),
        ('q_match_0', 'B'): ('q_match_0', 'B', 'R'),
        ('q_match_0', '0'): ('q_return', 'A', 'L'),
        
        ('q_match_1', 'A'): ('q_match_1', 'A', 'R'),
        ('q_match_1', 'B'): ('q_match_1', 'B', 'R'),
        ('q_match_1', '1'): ('q_return', 'B', 'L'),
        
        ('q_return', 'A'): ('q_return', 'A', 'L'),
        ('q_return', 'B'): ('q_return', 'B', 'L'),
        ('q_return', '#'): ('q_return_left', '#', 'L'),
        
        ('q_return_left', '0'): ('q_return_left', '0', 'L'),
        ('q_return_left', '1'): ('q_return_left', '1', 'L'),
        ('q_return_left', 'X'): ('q0', 'X', 'R'),
        ('q_return_left', 'Y'): ('q0', 'Y', 'R'),
        
        ('q_check', 'A'): ('q_check', 'A', 'R'),
        ('q_check', 'B'): ('q_check', 'B', 'R'),
        ('q_check', '_'): ('q_accept', '_', 'R')
    }
    
    return MaquinaTuring(
        estados=set(s for (s, _) in transicoes.keys()).union({'q_accept'}),
        transicoes=transicoes,
        estado_inicial='q0',
        estados_finais={'q_accept'}
    )

def criar_mt_anbncn():
    """
    Instancia a máquina de Turing secundária para a linguagem (a^n b^n c^n).
    """
    transicoes = {
        ('q0', 'a'): ('q_find_b', 'X', 'R'),
        ('q0', 'Y'): ('q_check_end', 'Y', 'R'),
        ('q0', '_'): ('q_accept', '_', 'R'),
        
        ('q_find_b', 'a'): ('q_find_b', 'a', 'R'),
        ('q_find_b', 'Y'): ('q_find_b', 'Y', 'R'),
        ('q_find_b', 'b'): ('q_find_c', 'Y', 'R'),
        
        ('q_find_c', 'b'): ('q_find_c', 'b', 'R'),
        ('q_find_c', 'Z'): ('q_find_c', 'Z', 'R'),
        ('q_find_c', 'c'): ('q_return', 'Z', 'L'),
        
        ('q_return', 'b'): ('q_return', 'b', 'L'),
        ('q_return', 'Y'): ('q_return', 'Y', 'L'),
        ('q_return', 'a'): ('q_return', 'a', 'L'),
        ('q_return', 'Z'): ('q_return', 'Z', 'L'),
        ('q_return', 'X'): ('q0', 'X', 'R'),
        
        ('q_check_end', 'Y'): ('q_check_end', 'Y', 'R'),
        ('q_check_end', 'Z'): ('q_check_end', 'Z', 'R'),
        ('q_check_end', '_'): ('q_accept', '_', 'R')
    }

    return MaquinaTuring(
        estados=set(s for (s, _) in transicoes.keys()).union({'q_accept'}),
        transicoes=transicoes,
        estado_inicial='q0',
        estados_finais={'q_accept'}
    )

if __name__ == "__main__":
    mt_ww = criar_mt_ww()
    mt_abc = criar_mt_anbncn()

    testes_ww = ["01#01", "#", "000#000", "01#10", "01#010", "0#0#"]
    testes_abc = ["", "abc", "aabbcc", "abbc", "aabbc", "a"]

    print("--- Validação MT (Cópia de Cadeia w#w) ---")
    print(f"{'Cadeia':<15} | {'Esperado':<10} | {'Obtido':<10} | {'Passos da Fita'}")
    print("-" * 55)
    for c in testes_ww:
        aceito, passos = mt_ww.processar_cadeia(c)
        esperado = True if c in testes_ww[:3] else False
        print(f"{c:<15} | {str(esperado):<10} | {str(aceito):<10} | {passos}")

    print("\n--- Validação MT Secundária (a^n b^n c^n) ---")
    print(f"{'Cadeia':<15} | {'Esperado':<10} | {'Obtido':<10} | {'Passos da Fita'}")
    print("-" * 55)
    for c in testes_abc:
        aceito, passos = mt_abc.processar_cadeia(c)
        esperado = True if c in testes_abc[:3] else False
        print(f"{c if c else '(vazia)':<15} | {str(esperado):<10} | {str(aceito):<10} | {passos}")