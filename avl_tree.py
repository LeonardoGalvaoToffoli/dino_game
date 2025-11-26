import json

class NoAVL:
    """Representa um nó na Árvore AVL, armazenando pontuação e altura."""
    def __init__(self, pontuacao, nome_jogador):
        self.pontuacao = pontuacao
        self.nome_jogador = nome_jogador
        self.esquerda = None
        self.direita = None
        self.altura = 1 

class ArvoreAVL:
    """Implementa a lógica da Árvore AVL com balanceamento automático."""
    def __init__(self):
        self.raiz = None

    def _get_altura(self, no):
        return no.altura if no else 0

    def _get_fator_balanceamento(self, no):
        """Calcula o Fator de Balanceamento (Esquerda - Direita)."""
        return self._get_altura(no.esquerda) - self._get_altura(no.direita) if no else 0

    def _atualizar_altura(self, no):
        no.altura = 1 + max(self._get_altura(no.esquerda), self._get_altura(no.direita))

    # --- Rotações (Permanece padrão) ---
    def _rotacao_direita(self, z):
        y = z.esquerda
        T3 = y.direita
        y.direita = z
        z.esquerda = T3
        self._atualizar_altura(z)
        self._atualizar_altura(y)
        return y

    def _rotacao_esquerda(self, z):
        y = z.direita
        T2 = y.esquerda
        y.esquerda = z
        z.direita = T2
        self._atualizar_altura(z)
        self._atualizar_altura(y)
        return y

    # --- Inserção e Balanceamento (CORREÇÃO CRÍTICA AQUI) ---
    
    def inserir(self, pontuacao, nome_jogador):
        self.raiz = self._inserir_recursivo(self.raiz, pontuacao, nome_jogador)

    def _inserir_recursivo(self, raiz, pontuacao, nome_jogador):
        """Função recursiva para Inserção PADRÃO (Menor -> Esquerda) e balanceamento."""
        if not raiz:
            return NoAVL(pontuacao, nome_jogador)

        # 1. Inserção PADRÃO: Menor vai para a ESQUERDA, Maior vai para a DIREITA
        if pontuacao < raiz.pontuacao:
            raiz.esquerda = self._inserir_recursivo(raiz.esquerda, pontuacao, nome_jogador)
        elif pontuacao > raiz.pontuacao:
            raiz.direita = self._inserir_recursivo(raiz.direita, pontuacao, nome_jogador)
        else:
            # Não permite pontuações iguais
            return raiz

        # 2. Atualizar altura
        self._atualizar_altura(raiz)

        # 3. Obter o Fator de Balanceamento
        balance = self._get_fator_balanceamento(raiz)

        # 4. Rotações adaptadas à ordem crescente (Menor na Esquerda)
        
        # Caso Esquerda-Esquerda (Left-Left)
        if balance > 1 and pontuacao < raiz.esquerda.pontuacao:
            return self._rotacao_direita(raiz)

        # Caso Direita-Direita (Right-Right)
        if balance < -1 and pontuacao > raiz.direita.pontuacao:
            return self._rotacao_esquerda(raiz)

        # Caso Esquerda-Direita (Left-Right)
        if balance > 1 and pontuacao > raiz.esquerda.pontuacao:
            raiz.esquerda = self._rotacao_esquerda(raiz.esquerda)
            return self._rotacao_direita(raiz)

        # Caso Direita-Esquerda (Right-Left)
        if balance < -1 and pontuacao < raiz.direita.pontuacao:
            raiz.direita = self._rotacao_direita(raiz.direita)
            return self._rotacao_esquerda(raiz)

        return raiz
    
    # --- Percurso e Listagem (Percurso In-Order PADRÃO) ---
    
    def _percurso_in_order(self, no, lista):
        """Faz um percurso In-Order PADRÃO (Esquerda, Raiz, Direita) para obter ordem CRESCENTE."""
        if no:
            # Visita Esquerda (Menores scores)
            self._percurso_in_order(no.esquerda, lista)
            
            # Visita Raiz
            lista.append({
                'pontuacao': no.pontuacao,
                'nome_jogador': no.nome_jogador
            })
            
            # Visita Direita (Maiores scores)
            self._percurso_in_order(no.direita, lista)

    def obter_top_scores(self, limite=5):
        """
        Retorna uma lista com o placar ordenado do MAIOR para o MENOR.
        Usa o percurso CRESCENTE e depois inverte a lista.
        """
        lista_ordenada_crescente = []
        self._percurso_in_order(self.raiz, lista_ordenada_crescente)
        
        # O PONTO CRÍTICO: INVERTER a lista para ter o maior score no início
        lista_ordenada_crescente.reverse()
        
        return lista_ordenada_crescente[:limite]