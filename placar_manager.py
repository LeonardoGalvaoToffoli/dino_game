import json
from avl_tree import ArvoreAVL

class PlacarManager:
    """Gerencia a persistência do placar usando a Árvore AVL e um arquivo JSON."""
    
    NOME_ARQUIVO = "highscores.json"
    
    def __init__(self):
        self.avl_placar = ArvoreAVL()
        self._carregar_placar()

    def _carregar_placar(self):
        try:
            with open(self.NOME_ARQUIVO, 'r') as f:
                dados_carregados = json.load(f)
                
                # Reconstrói a AVL inserindo os dados um por um (mantém o balanceamento)
                # Como os dados no JSON JÁ ESTÃO ORDENADOS (graças ao salvar_placar), 
                # a reinserção deve ser feita na ordem em que foram salvos.
                for item in dados_carregados:
                    self.avl_placar.inserir(item['pontuacao'], item['nome_jogador'])
        except (FileNotFoundError, json.JSONDecodeError):
            self._salvar_placar([]) # Garante que um arquivo vazio seja criado se houver erro

    def _salvar_placar(self, dados):
        """Salva a lista de placares (que já deve estar ordenada) no arquivo JSON."""
        with open(self.NOME_ARQUIVO, 'w') as f:
            json.dump(dados, f, indent=4)

    def adicionar_pontuacao(self, pontuacao, nome_jogador="Player"):
        """Adiciona uma nova pontuação à AVL e salva o placar atualizado."""
        if pontuacao <= 0:
            return

        # 1. Insere na AVL 
        self.avl_placar.inserir(pontuacao, nome_jogador)
        
        # 2. Obtém a lista ATUALIZADA e INVERTIDA (MAIOR para o MENOR)
        # Note que passamos limite=None para obter a lista completa para o salvamento
        lista_completa_e_invertida = self.avl_placar.obter_top_scores(limite=None) 
        
        # 3. Salva a lista completa no JSON (já em ordem decrescente)
        self._salvar_placar(lista_completa_e_invertida)
        
    def obter_top_5(self):
        """Retorna as 5 melhores pontuações."""
        return self.avl_placar.obter_top_scores(limite=5)