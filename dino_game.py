import pygame
import random
import sys
# Importa o gerenciador de placares que usa a AVL
from placar_manager import PlacarManager

# --- Inicialização ---
pygame.init()

# Configurações da Tela
LARGURA = 800
ALTURA = 400
TELA = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("Dino AVL Game")

# Cores e Fontes
BRANCO = (255, 255, 255)
PRETO = (0, 0, 0)
VERMELHO = (255, 0, 0)
FONTE = pygame.font.Font(None, 30)

# Variáveis do Jogo
VELOCIDADE_JOGO = 5
PONTUACAO_ATUAL = 0
RELOGIO = pygame.time.Clock()
JOGANDO = True
GERENCIADOR_PLACAR = PlacarManager()

# --- Classes de Jogo ---

class Dinossauro(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        # Simples retângulo para o dino
        self.image = pygame.Surface([20, 40])
        self.image.fill(PRETO)
        self.rect = self.image.get_rect()
        self.rect.x = 50
        self.rect.y = ALTURA - 50 - 40 # No chão (ALTURA - 50 da linha - ALTURA do dino)
        
        self.velocidade_y = 0
        self.gravidade = 1
        self.esta_no_chao = True

    def pular(self):
        if self.esta_no_chao:
            self.velocidade_y = -18 # Força do pulo
            self.esta_no_chao = False

    def update(self):
        # Aplica Gravidade
        self.velocidade_y += self.gravidade
        self.rect.y += self.velocidade_y
        
        # Checa Chão
        if self.rect.bottom >= ALTURA - 50:
            self.rect.bottom = ALTURA - 50
            self.esta_no_chao = True
            self.velocidade_y = 0

class Obstaculo(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        
        # Tamanhos e posições aleatórias para simular cactos
        largura = random.randint(20, 30)
        altura = random.randint(40, 60)
        
        self.image = pygame.Surface([largura, altura])
        self.image.fill(PRETO)
        self.rect = self.image.get_rect()
        self.rect.x = LARGURA
        self.rect.y = ALTURA - 50 - altura

    def update(self):
        self.rect.x -= VELOCIDADE_JOGO
        # Remove o obstáculo se sair da tela
        if self.rect.right < 0:
            self.kill() # Remove do grupo de sprites

# --- Funções de UI ---

def desenhar_texto(texto, tamanho, cor, x, y):
    fonte = pygame.font.Font(None, tamanho)
    superficie_texto = fonte.render(texto, True, cor)
    retangulo_texto = superficie_texto.get_rect(center=(x, y))
    TELA.blit(superficie_texto, retangulo_texto)

def desenhar_placar(x, y_start):
    """Desenha a lista de Top 5 da AVL de forma organizada."""
    # Obter os scores diretamente da AVL (agora garantidamente em ordem decrescente)
    top_scores = GERENCIADOR_PLACAR.obter_top_5()
    
    # Título do Placar
    desenhar_texto("TOP 5 PLACAR", 35, PRETO, x, y_start)
    
    y_offset = y_start + 35 
    
    # Cabeçalho da Tabela
    desenhar_texto("Pos.", 25, PRETO, x - 150, y_offset)
    desenhar_texto("Nome", 25, PRETO, x, y_offset)
    desenhar_texto("Pontuação", 25, PRETO, x + 150, y_offset)
    
    y_offset += 25
    pygame.draw.line(TELA, PRETO, (x - 200, y_offset), (x + 200, y_offset), 1)
    y_offset += 10 # Mais espaço entre a linha e o primeiro score
    
    # Linhas de Pontuação: i=0 será o 1º lugar (o maior score)
    for i, score in enumerate(top_scores):
        pos_texto = f"{i+1}."
        nome_texto = score['nome_jogador']
        pontos_texto = str(score['pontuacao'])
        
        # Desenha os dados em colunas
        desenhar_texto(pos_texto, 30, PRETO, x - 150, y_offset + i * 30)
        desenhar_texto(nome_texto, 30, PRETO, x, y_offset + i * 30)
        desenhar_texto(pontos_texto, 30, PRETO, x + 150, y_offset + i * 30)
        
    return y_offset + len(top_scores) * 30 + 10 # Retorna a próxima posição Y livre
    

# --- Loop Principal e Telas ---

def loop_jogo():
    global JOGANDO, PONTUACAO_ATUAL, VELOCIDADE_JOGO
    
    # Grupos de Sprites
    todos_sprites = pygame.sprite.Group()
    grupo_obstaculos = pygame.sprite.Group()
    
    # Inicializa Jogador
    dino = Dinossauro()
    todos_sprites.add(dino)
    
    # Evento customizado para gerar obstáculos periodicamente
    ADICIONAR_OBSTACULO = pygame.USEREVENT + 1
    # Gera um novo obstáculo a cada 1.5 a 2.5 segundos
    pygame.time.set_timer(ADICIONAR_OBSTACULO, random.randint(1500, 2500)) 
    
    PONTUACAO_ATUAL = 0
    VELOCIDADE_JOGO = 5
    JOGANDO = True
    
    while JOGANDO:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_SPACE:
                    dino.pular()
            
            if evento.type == ADICIONAR_OBSTACULO:
                novo_obstaculo = Obstaculo()
                grupo_obstaculos.add(novo_obstaculo)
                todos_sprites.add(novo_obstaculo)

        # 1. Atualizar
        todos_sprites.update()
        
        # 2. Pontuação e Velocidade
        PONTUACAO_ATUAL += 1
        if PONTUACAO_ATUAL % 500 == 0:
             # Aumenta a velocidade do jogo a cada 500 pontos
            VELOCIDADE_JOGO += 1 
            
        # 3. Checar Colisão
        if pygame.sprite.spritecollide(dino, grupo_obstaculos, False):
            JOGANDO = False

        # 4. Desenhar
        TELA.fill(BRANCO)
        
        # Desenha o chão
        pygame.draw.line(TELA, PRETO, (0, ALTURA - 50), (LARGURA, ALTURA - 50), 2)
        
        todos_sprites.draw(TELA)
        
        # Desenha a pontuação
        desenhar_texto(f"Pontos: {PONTUACAO_ATUAL // 10}", 36, PRETO, LARGURA - 100, 20)
        
        pygame.display.flip()
        RELOGIO.tick(60) # 60 FPS
    
    # Se JOGANDO for False, chama a tela de Game Over
    tela_game_over(PONTUACAO_ATUAL // 10) # Usa a pontuação real

def tela_game_over(pontuacao_final):
    """Tela que aparece após o fim do jogo e gerencia a inserção no placar."""
    TELA.fill(BRANCO)
    
    # Simula a captura do nome do jogador
    nome = "DinoPlayer" 
    
    # Adiciona a pontuação ao placar (AVL) e salva no JSON
    GERENCIADOR_PLACAR.adicionar_pontuacao(pontuacao_final, nome)

    # 1. Título e Pontuação Final (Mais alto para dar espaço ao placar)
    desenhar_texto("FIM DE JOGO!", 60, VERMELHO, LARGURA // 2, 30)
    
    # Informação da Pontuação
    y_pontuacao = 85
    desenhar_texto("PONTUAÇÃO OBTIDA", 35, PRETO, LARGURA // 2, y_pontuacao)
    desenhar_texto(f"{pontuacao_final}", 50, VERMELHO, LARGURA // 2, y_pontuacao + 35)
    
    # 2. Desenhar Placar (Centralizado e abaixo da pontuação, com mais espaço)
    y_placar_start = y_pontuacao + 80 
    ultima_pos_y_placar = desenhar_placar(LARGURA // 2, y_placar_start)
    
    # 3. Mensagem de Reinício (Sempre no rodapé, garantindo que não colida)
    # Colocamos a mensagem em 90% da altura total da tela
    y_reiniciar = ALTURA * 0.9 
        
    # Se o placar ocupar muito espaço, movemos a mensagem logo abaixo do placar com margem
    if ultima_pos_y_placar > (ALTURA * 0.8):
        y_reiniciar = ultima_pos_y_placar + 30 
        
    desenhar_texto("Pressione ESPAÇO para jogar novamente", 30, PRETO, LARGURA // 2, y_reiniciar)
    
    pygame.display.flip()
    
    # ... (Loop de espera por input) ...
    esperando_input = True
    while esperando_input:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_SPACE:
                    esperando_input = False
                    loop_jogo()

# --- Início do Jogo ---
if __name__ == "__main__":
    tela_game_over(0) # Inicia exibindo o placar (pontuação inicial 0)