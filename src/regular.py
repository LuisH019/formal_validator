import re

class AutomatoIPv4:
    def __init__(self):
        """
        Inicializa formalmente a quíntupla do DFA: (Q, Σ, δ, q0, F).
        Os estados refletem a contagem de blocos e dígitos lidos.
        """
        self.estados = {
            'q0', 'q1_1', 'q1_2', 'q1_3', 'qd1',
            'q2_1', 'q2_2', 'q2_3', 'qd2',
            'q3_1', 'q3_2', 'q3_3', 'qd3',
            'q4_1', 'q4_2', 'q4_3', 'q_err'
        }
        
        self.alfabeto = set("0123456789.")
        self.estado_inicial = 'q0'
        self.estados_finais = {'q4_1', 'q4_2', 'q4_3'}
        
        # O dicionário 'transicoes' representa a função de transição δ: Q x Σ -> Q
        self.transicoes = {}
        self._construir_tabela_transicao()

    def _construir_tabela_transicao(self):
        """
        Popula o dicionário de transições criando o mapeamento exato
        entre (estado_atual, simbolo) e proximo_estado.
        """
        digitos = "0123456789"
        
        # Transições de dígitos para os blocos
        padroes_blocos = [
            ('q0', 'q1_1', 'q1_2', 'q1_3'),
            ('qd1', 'q2_1', 'q2_2', 'q2_3'),
            ('qd2', 'q3_1', 'q3_2', 'q3_3'),
            ('qd3', 'q4_1', 'q4_2', 'q4_3')
        ]
        
        for q_inicio, q_d1, q_d2, q_d3 in padroes_blocos:
            for d in digitos:
                self.transicoes[(q_inicio, d)] = q_d1
                self.transicoes[(q_d1, d)] = q_d2
                self.transicoes[(q_d2, d)] = q_d3

        # Transições de ponto (.) entre os blocos
        transicoes_ponto = [
            (['q1_1', 'q1_2', 'q1_3'], 'qd1'),
            (['q2_1', 'q2_2', 'q2_3'], 'qd2'),
            (['q3_1', 'q3_2', 'q3_3'], 'qd3')
        ]
        
        for estados_origem, estado_destino in transicoes_ponto:
            for estado in estados_origem:
                self.transicoes[(estado, '.')] = estado_destino

        # Qualquer símbolo lido no estado de erro mantém a máquina no estado de erro
        for s in self.alfabeto:
            self.transicoes[('q_err', s)] = 'q_err'

    def processar_cadeia(self, cadeia):
        """
        Simula a execução do DFA sobre a cadeia de entrada.
        Retorna uma tupla (booleano_aceitacao, numero_de_passos).
        """
        estado_atual = self.estado_inicial
        passos = 0

        for simbolo in cadeia:
            # Se o símbolo não pertence ao alfabeto ou não há transição mapeada, vai para q_err
            if simbolo not in self.alfabeto:
                estado_atual = 'q_err'
            else:
                estado_atual = self.transicoes.get((estado_atual, simbolo), 'q_err')
            
            # A definição operacional de 'passo' no DFA: leitura de um símbolo com mudança de estado
            passos += 1
            
        aceito = estado_atual in self.estados_finais
        return aceito, passos

    def validar_regex(self, cadeia):
        """
        Utiliza o motor de Expressões Regulares do Python para comparação de resultados.
        Padrão: 4 blocos de 1 a 3 dígitos separados por ponto.
        """
        padrao = re.compile(r"^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$")
        return bool(padrao.match(cadeia))

    def verificar_minimizacao(self):
        """
        Implementa uma versão adaptada do algoritmo de Hopcroft para refinamento de partições,
        comprovando matematicamente o tamanho mínimo do DFA.
        """
        # Partição inicial: Finais (F) e Não-Finais (Q - F)
        nao_finais = self.estados - self.estados_finais
        particoes = [self.estados_finais.copy(), nao_finais.copy()]
        fila_trabalho = [self.estados_finais.copy()]

        # Prepara um dicionário reverso para buscar rapidamente quais estados chegam em um alvo
        # reverso[simbolo][estado_destino] = {estados_origem}
        reverso = {s: {q: set() for q in self.estados} for s in self.alfabeto}
        for (q_orig, s), q_dest in self.transicoes.items():
            reverso[s][q_dest].add(q_orig)
        
        # Para os casos que caem em q_err via '.get' implícito
        for q in self.estados:
            for s in self.alfabeto:
                if (q, s) not in self.transicoes:
                    reverso[s]['q_err'].add(q)

        while fila_trabalho:
            a = fila_trabalho.pop(0)
            for c in self.alfabeto:
                # X = conjunto de estados que transicionam para A lendo C
                x = set()
                for q_alvo in a:
                    x.update(reverso[c][q_alvo])
                
                novas_particoes = []
                for y in particoes:
                    intersecao = y.intersection(x)
                    diferenca = y.difference(x)
                    
                    if intersecao and diferenca:
                        novas_particoes.extend([intersecao, diferenca])
                        if y in fila_trabalho:
                            fila_trabalho.remove(y)
                            fila_trabalho.extend([intersecao, diferenca])
                        else:
                            fila_trabalho.append(intersecao if len(intersecao) <= len(diferenca) else diferenca)
                    else:
                        novas_particoes.append(y)
                particoes = novas_particoes

        return len(particoes), particoes

if __name__ == "__main__":
    dfa = AutomatoIPv4()

    cadeias_teste = [
        # Aceitas
        "192.168.0.1",
        "10.0.0.255",
        "1.1.1.1",
        # Rejeitadas
        "192.168.0",
        "10.0.0.1234",
        "192..1.1"
    ]

    print("--- Validação DFA vs REGEX ---")
    print(f"{'Cadeia':<15} | {'DFA (Esperado / Obtido)':<25} | {'Regex':<8} | {'Passos DFA'}")
    print("-" * 70)

    for c in cadeias_teste:
        aceito_dfa, passos = dfa.processar_cadeia(c)
        aceito_regex = dfa.validar_regex(c)
        
        # Lógica simples para determinar o "esperado" com base na própria bateria de testes definida
        esperado = True if c in cadeias_teste[:3] else False
        status_dfa = f"{esperado} / {aceito_dfa}"
        
        print(f"{c:<15} | {status_dfa:<25} | {str(aceito_regex):<8} | {passos}")

    print("\n--- Relatório de Minimização ---")
    qtd_estados_min, conj_particoes = dfa.verificar_minimizacao()
    print(f"Total de estados originais: {len(dfa.estados)}")
    print(f"Total de estados após minimização (Algoritmo Hopcroft): {qtd_estados_min}")
    if len(dfa.estados) == qtd_estados_min:
        print("Conclusão: O DFA projetado já se encontra na sua forma mínima.")