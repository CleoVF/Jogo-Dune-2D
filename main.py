import pygame
import sys
import math
import random

pygame.init()

# -----------------------------
# CONFIGURAÇÕES GERAIS
# -----------------------------
LARGURA = 900
ALTURA = 500
FPS = 60

# Cores
AZUL_CEU = (135, 206, 235)
AMARELO_SOL = (255, 223, 0)
BRANCO = (255, 255, 255)
AREIA = (237, 201, 175)
BOLINHA_COR = (200, 50, 50)
PRETO = (0, 0, 0)
VERDE_CACTO = (34, 139, 34)
CINZENTO_PEDRA = (130, 130, 130)

# Janela
ecra = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("Dune 2D")

clock = pygame.time.Clock()

# -----------------------------
# SOLO (DUNAS)
# -----------------------------
AMPLITUDE = 20
FREQUENCIA = 0.02
BASE_SOLO = ALTURA - 100

def altura_do_solo(x):
    return BASE_SOLO + AMPLITUDE * math.sin(FREQUENCIA * x)

# -----------------------------
# DESENHO DE OBSTÁCULOS
# -----------------------------
def desenhar_cacto(surface, x, y):
    tronco_largura = 10
    tronco_altura = 50
    pygame.draw.rect(surface, VERDE_CACTO, (x, y - tronco_altura, tronco_largura, tronco_altura))
    pygame.draw.rect(surface, VERDE_CACTO, (x - 8, y - tronco_altura + 20, 8, 15))
    pygame.draw.rect(surface, VERDE_CACTO, (x + tronco_largura, y - tronco_altura + 10, 8, 20))
    pygame.draw.circle(surface, VERDE_CACTO, (x + tronco_largura // 2, y - tronco_altura), 8)

def desenhar_pedra(surface, x, y):
    pontos = [
        (x, y),
        (x + 20, y - 10),
        (x + 30, y + 5),
        (x + 15, y + 20),
        (x - 10, y + 15)
    ]
    pygame.draw.polygon(surface, CINZENTO_PEDRA, pontos)

# -----------------------------
# CLASSES DO JOGO
# -----------------------------
class Bola:
    def __init__(self, velocidade=3):
        self.raio = 12
        self.x = 100
        self.y = altura_do_solo(self.x) - self.raio
        self.vel_x = velocidade
        self.vel_y = 0
        self.gravidade = 0.6
        self.forca_salto = -16
        self.no_chao = True
        self.feliz = False
        self.animacao_contador = 0
        self.pos_passo_feliz = None  # para guardar a posição de início da animação feliz

    def atualizar(self):
        if not self.feliz:
            self.x += self.vel_x
            self.vel_y += self.gravidade
            self.y += self.vel_y
            altura_solo = altura_do_solo(self.x) - self.raio
            if self.y >= altura_solo:
                self.y = altura_solo
                self.vel_y = 0
                self.no_chao = True
            else:
                self.no_chao = False
        else:
            self.animacao_contador += 1
            # A bola se afasta da meta com uma velocidade reduzida e pula mais alto
            if self.pos_passo_feliz is None:
                self.pos_passo_feliz = self.x
            self.x = self.pos_passo_feliz + self.animacao_contador * 1.5  # desloca para a frente devagar
            salto = 10 * math.sin(self.animacao_contador * 0.3)  # salto mais alto
            self.y = altura_do_solo(self.x) - self.raio - salto

    def saltar(self):
        if (self.no_chao or abs(self.y - (altura_do_solo(self.x) - self.raio)) < 5) and not self.feliz:
            self.vel_y = self.forca_salto
            self.no_chao = False

    def desenhar(self, surface, offset_x):
        pygame.draw.circle(surface, BOLINHA_COR, (int(self.x - offset_x), int(self.y)), self.raio)

    def get_rect(self, offset_x):
        return pygame.Rect(int(self.x - self.raio - offset_x + 4), int(self.y - self.raio + 4), self.raio*2 - 8, self.raio*2 - 8)

class Obstaculo:
    def __init__(self, x, tipo):
        self.x = x
        self.tipo = tipo
        self.y = altura_do_solo(self.x)
        self.largura = 30
        self.altura = 60 if tipo == 'cacto' else 30
        self.rect = pygame.Rect(self.x, self.y - self.altura, self.largura, self.altura)

    def atualizar(self):
        self.y = altura_do_solo(self.x)
        self.rect.topleft = (self.x, self.y - self.altura)

    def desenhar(self, surface, offset_x):
        pos_x = self.x - offset_x
        if self.tipo == 'cacto':
            desenhar_cacto(surface, int(pos_x), int(self.y))
        else:
            desenhar_pedra(surface, int(pos_x), int(self.y))
        self.rect.topleft = (self.x - offset_x, self.y - self.altura)

    def get_rect(self, offset_x):
        return pygame.Rect(self.x - offset_x, self.y - self.altura, self.largura, self.altura)

class Meta:
    def __init__(self, x):
        self.x = x
        self.y = altura_do_solo(self.x)
        self.largura = 40
        self.altura = 80
        self.rect = pygame.Rect(self.x, self.y - self.altura, self.largura, self.altura)

    def desenhar(self, surface, offset_x):
        x_on_screen = int(self.x - offset_x)
        y = int(self.y)
        poste_x = x_on_screen + 10
        poste_y_top = y - self.altura
        poste_y_bottom = y
        pygame.draw.rect(surface, PRETO, (poste_x, poste_y_top, 5, self.altura))
        pygame.draw.polygon(surface, (255, 0, 0), [
            (poste_x + 5, poste_y_top),
            (poste_x + 35, poste_y_top + 20),
            (poste_x + 5, poste_y_top + 40)
        ])
        pygame.draw.rect(surface, PRETO, (poste_x, poste_y_bottom, 10, 10))
        self.rect.topleft = (self.x - offset_x, self.y - self.altura)

# -----------------------------
# FUNÇÕES DE DESENHO
# -----------------------------
def desenhar_fundo():
    ecra.fill(AZUL_CEU)
    pygame.draw.circle(ecra, AMARELO_SOL, (750, 80), 40)
    pygame.draw.circle(ecra, BRANCO, (200, 100), 25)
    pygame.draw.circle(ecra, BRANCO, (230, 100), 30)
    pygame.draw.circle(ecra, BRANCO, (260, 100), 25)
    pygame.draw.circle(ecra, BRANCO, (450, 70), 20)
    pygame.draw.circle(ecra, BRANCO, (480, 70), 25)
    pygame.draw.circle(ecra, BRANCO, (510, 70), 20)

def desenhar_solo(offset_x):
    pontos = []
    for x in range(0, LARGURA + 1, 5):
        y = altura_do_solo(x + offset_x)
        pontos.append((x, y))
    pontos.append((LARGURA, ALTURA))
    pontos.append((0, ALTURA))
    pygame.draw.polygon(ecra, AREIA, pontos)

def mostrar_texto(texto, tamanho, cor, x, y):
    fonte = pygame.font.SysFont(None, tamanho)
    superficie = fonte.render(texto, True, cor)
    rect = superficie.get_rect(topleft=(x, y))
    ecra.blit(superficie, rect)

# -----------------------------
# ESTADOS DO JOGO
# -----------------------------
STATE_PLAYING = 0
STATE_GAME_OVER = 1
STATE_LEVEL_COMPLETE = 2
STATE_WAITING_NEXT = 3

# -----------------------------
# INICIALIZAÇÕES
# -----------------------------
nivel = 1
nivel_max_alcancado = 1

velocidade_inicial = 4.5  # ligeira velocidade maior
incremento_velocidade = 0.5

def iniciar_jogo(nivel_atual):
    velocidade = velocidade_inicial + (nivel_atual - 1) * incremento_velocidade
    qtd_obstaculos = 4 + (nivel_atual - 1)
    bola = Bola(velocidade=velocidade)
    meta_x = LARGURA + 1400 + (qtd_obstaculos * 250)
    obstaculos = []
    base_x = LARGURA + 200
    espacamento_min = 400
    espacamento_max = 600
    current_x = base_x
    while len(obstaculos) < qtd_obstaculos:
        tipo = random.choice(['cacto', 'pedra'])
        obstaculos.append(Obstaculo(current_x, tipo))
        current_x += random.randint(espacamento_min, espacamento_max)
        if current_x > meta_x - 150:
            break
    print(f"Nível {nivel_atual} iniciado: velocidade={velocidade:.2f}, obstáculos={len(obstaculos)}")
    estado_jogo = STATE_PLAYING
    return bola, Meta(meta_x), obstaculos, meta_x, estado_jogo

bola, meta, obstaculos, meta_x, estado_jogo = iniciar_jogo(nivel)

tempo_animacao = 0

# -----------------------------
# LOOP PRINCIPAL
# -----------------------------
a_correr = True
while a_correr:
    clock.tick(FPS)

    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            a_correr = False
        if evento.type == pygame.KEYDOWN:
            if estado_jogo == STATE_PLAYING:
                if evento.key == pygame.K_SPACE or evento.key == pygame.K_UP:
                    bola.saltar()
            elif estado_jogo == STATE_GAME_OVER:
                if evento.key == pygame.K_r:
                    bola, meta, obstaculos, meta_x, estado_jogo = iniciar_jogo(nivel)
            elif estado_jogo == STATE_WAITING_NEXT:
                if evento.key == pygame.K_n:
                    nivel += 1
                    if nivel > nivel_max_alcancado:
                        nivel_max_alcancado = nivel
                    bola, meta, obstaculos, meta_x, estado_jogo = iniciar_jogo(nivel)

    if estado_jogo == STATE_PLAYING:
        bola.atualizar()

        for obs in obstaculos:
            obs.atualizar()

        bola_rect = bola.get_rect(offset_x=int(bola.x) - 150)
        for obs in obstaculos:
            obs_rect = obs.get_rect(offset_x=int(bola.x) - 150)
            if bola_rect.colliderect(obs_rect):
                estado_jogo = STATE_GAME_OVER
                break

        if bola.x > meta.x + meta.largura:
            if not bola.feliz:
                bola.feliz = True
                bola.pos_passo_feliz = bola.x  # define a posição inicial do salto feliz
                estado_jogo = STATE_LEVEL_COMPLETE
                tempo_animacao = 0

    elif estado_jogo == STATE_LEVEL_COMPLETE:
        bola.atualizar()
        tempo_animacao += 1
        if tempo_animacao > FPS * 2:
            estado_jogo = STATE_WAITING_NEXT

    camera_x_offset = int(bola.x) - 150

    desenhar_fundo()
    desenhar_solo(camera_x_offset)

    if estado_jogo in [STATE_PLAYING, STATE_LEVEL_COMPLETE, STATE_WAITING_NEXT]:
        meta.desenhar(ecra, camera_x_offset)
        for obs in obstaculos:
            if obs.x < meta.x:
                obs.desenhar(ecra, camera_x_offset)

    bola.desenhar(ecra, camera_x_offset)

    mostrar_texto(f"Nível: {nivel}", 30, PRETO, 10, 10)
    mostrar_texto(f"Máx Nível Alcançado: {nivel_max_alcancado}", 25, PRETO, LARGURA - 280, 10)

    if estado_jogo == STATE_GAME_OVER:
        mostrar_texto("GAME OVER! Pressione 'R' para tentar novamente", 36, PRETO, LARGURA // 2 - 250, ALTURA // 2)
    elif estado_jogo == STATE_WAITING_NEXT:
        mostrar_texto("NÍVEL COMPLETO! Pressione 'N' para continuar", 36, PRETO, LARGURA // 2 - 230, ALTURA // 2)

    pygame.display.flip()

pygame.quit()
sys.exit()
