class AutomatoPilhaLLC:
    def __init__(self):
        """
        Inicializa o Autômato com Pilha (PDA) determinístico.
        A lógica principal reside inteiramente no dicionário de transições, mapeando:
        (estado_atual, simbolo_fita, topo_pilha) -> (novo_estado, [elementos_para_empilhar])
        """
        self.estados = {'q0', 'q_final', 'q_err'}
        self.alfabeto_fita = set("()[]{}x")
        self.alfabeto_pilha = {'Z0', '(', '[', '{'}
        self.estado_inicial = 'q0'
        self.simbolo_base_pilha = 'Z0'
        self.estados_finais = {'q_final'}
        
        self.transicoes = {}
        self._construir_tabela_transicao()

    def _construir_tabela_transicao(self):
        """
        Gera as transições estáticas sem uso de if/else dinâmico no processamento.
        A ordem da lista de empilhamento é [elemento_abaixo, novo_topo].
        """
        aberturas = {'(': '(', '[': '[', '{': '{'}
        fechamentos = {')': '(', ']': '[', '}': '{'}
        
        # Transições para leitura
        for topo in self.alfabeto_pilha:
            # Símbolo genérico "x" é consumido sem alterar o estado da pilha
            self.transicoes[('q0', 'x', topo)] = ('q0', [topo])
            
            # Símbolos de abertura: empilha o novo delimitador
            for char_abertura in aberturas:
                self.transicoes[('q0', char_abertura, topo)] = ('q0', [topo, char_abertura])

        # Símbolos de fechamento: consomem o topo da pilha correspondente (lista vazia significa pop)
        for char_fechamento, topo_esperado in fechamentos.items():
            self.transicoes[('q0', char_fechamento, topo_esperado)] = ('q0', [])

        # Transição ε (epsilon) representada por string vazia para aceitação no fim da fita
        self.transicoes[('q0', '', 'Z0')] = ('q_final', ['Z0'])
        
        # Estado de erro consome fita iterativamente sem alterar a pilha para evitar quebra no laço
        for char in self.alfabeto_fita:
            for topo in self.alfabeto_pilha:
                self.transicoes[('q_err', char, topo)] = ('q_err', [topo])
        self.transicoes[('q_err', '', 'Z0')] = ('q_err', ['Z0'])

    def processar_cadeia(self, cadeia):
        """
        Motor de aceitação do PDA. A cada leitura (incluindo a verificação epsilon no final),
        aplica uma transição exata do dicionário. 
        Retorna (booleano_aceitacao, total_de_passos).
        """
        estado_atual = self.estado_inicial
        pilha = [self.simbolo_base_pilha]
        passos = 0
        
        # O elemento '' ao final simula o momento em que a fita acaba e o autômato 
        # tenta transicionar para o estado final via epsilon-transição
        fita = list(cadeia) + ['']

        for simbolo in fita:
            if not pilha:
                estado_atual = 'q_err'
                break
                
            topo_atual = pilha.pop()
            
            # Busca a transição baseada estritamente nas regras. O fallback vai para erro.
            transicao = self.transicoes.get((estado_atual, simbolo, topo_atual))
            
            if transicao is None:
                estado_atual = 'q_err'
                break
                
            proximo_estado, novos_simbolos = transicao
            estado_atual = proximo_estado
            pilha.extend(novos_simbolos)
            passos += 1

        aceito = estado_atual in self.estados_finais
        return aceito, passos


if __name__ == "__main__":
    pda = AutomatoPilhaLLC()

    cadeias_teste = [
        "x",
        "({x}[x])",
        "()",
        "([)]",
        "((x)",
        "x)"
    ]

    print("--- Validação PDA (Linguagem Livre de Contexto) ---")
    print(f"{'Cadeia':<15} | {'Esperado':<10} | {'Obtido':<10} | {'Passos PDA'}")
    print("-" * 55)

    for c in cadeias_teste:
        aceito, passos = pda.processar_cadeia(c)
        esperado = True if c in cadeias_teste[:3] else False
        
        print(f"{c:<15} | {str(esperado):<10} | {str(aceito):<10} | {passos}")