import pygame
import sys
import math
import random

from config import *

pygame.init()

tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("Mini Slither.io")
game_over = False
tamanho_final = 0

clock = pygame.time.Clock()

# comidas
comidas = []
for i in range(800):
    comidas.append((random.randint(0, MAPA_LARGURA), random.randint(0, MAPA_ALTURA)))






class Cobra:
    def __init__(self):
        # posição inicial da cobra
        self.x = LARGURA // 2
        self.y = ALTURA // 2

        # velocidade da cobra
        self.velocidade = 5
        self.tamanho = 10

        # guarda todos os segmentos do corpo
        self.segmentos = []
        tamanho_cobra = 20

        # cor
        self.cor = VERDE

        #massa
        self.massa = 10


    def raio_corpo(self):
        return int(3 + self.massa * 0.5)

    def raio_cabeca(self):
        return int(5 + self.massa * 0.2)

    def atualizar(self, camera_x, camera_y):
        # posição do mouse
        mouse_tela_x, mouse_tela_y = pygame.mouse.get_pos()
        mouse_x = mouse_tela_x + camera_x
        mouse_y = mouse_tela_y + camera_y

        # direção até o mouse
        dx = mouse_x - self.x
        dy = mouse_y - self.y

        distancia = math.hypot(dx, dy)

        # evita divisão por zero
        if distancia > 0:
            dx /= distancia
            dy /= distancia
            self.x += dx * self.velocidade
            self.y += dy * self.velocidade

        # adiciona a posição atual da cabeça
        self.segmentos.append((self.x, self.y))

        # limite horizontal
        if self.x < 0:
            self.x = 0
        if self.x > MAPA_LARGURA:
            self.x = MAPA_LARGURA

        # limite vertical
        if self.y < 0:
            self.y = 0
        if self.y > MAPA_ALTURA:
            self.y = MAPA_ALTURA

        # limita quantidade de segmentos
        while len(self.segmentos) > self.tamanho:
            self.segmentos.pop(0)

    def desenhar(self, tela, camera_x, camera_y):

        #Requisitos pra massa

        raio_corpo = self.raio_corpo()
        raio_cabeça = self.raio_cabeca()

        # corpo
        for segmento in self.segmentos:
            pygame.draw.circle(
                tela,
                self.cor,
                (int(segmento[0] - camera_x), int(segmento[1] - camera_y)),
                raio_corpo
            )
            

jogador = Cobra()







class CobraIA(Cobra):
    def __init__(self, cor, personalidade):
        super().__init__()

        self.cor = cor
        self.personalidade = personalidade

        self.x = random.randint(200, MAPA_LARGURA - 200)
        self.y = random.randint(200, MAPA_ALTURA - 200)

        self.velocidade = random.uniform(2.5, 4)

        self.alvo_comida = None

        # alvo de movimentação aleatoria
        self.andar_x = self.x
        self.andar_y = self.y

    def atualizar(self):
        if len(comidas) == 0:
            return

        ameaca = None
        todas = [jogador] + cobras_ia

        for cobra in todas:
            if cobra == self:
                continue

            if cobra.tamanho <= self.tamanho:
                continue

            distancia = math.hypot(
                cobra.x - self.x,
                cobra.y - self.y
            )

            if distancia < 150:
                ameaca = cobra
                break

        # Se houver ameaça, fugir
        if ameaca:
            dx = self.x - ameaca.x
            dy = self.y - ameaca.y

            distancia = math.hypot(dx, dy)
            if distancia > 0:
                dx /= distancia
                dy /= distancia
                self.x += dx * self.velocidade * self.velocidade
                self.y += dy * self.velocidade * self.velocidade

            self.segmentos.append((self.x, self.y))
            while len(self.segmentos) > self.tamanho:
                self.segmentos.pop(0)
            return

        # Definir alvo de comida por personalidade
        if self.personalidade == "cacadora":
            self.alvo_comida = min(
                comidas,
                key=lambda c: math.hypot(
                    c[0] - self.x,
                    c[1] - self.y
                )
            )

        elif self.personalidade == "exploradora":
            if random.randint(1, 30) == 1:
                self.alvo_comida = random.choice(comidas)

        elif self.personalidade == "nervosa":
            if random.randint(1, 20) == 1:
                comidas_ordenadas = sorted(
                    comidas,
                    key=lambda c: math.hypot(
                        c[0] - self.x,
                        c[1] - self.y
                    )
                )
                limite = min(10, len(comidas_ordenadas))
                self.alvo_comida = random.choice(comidas_ordenadas[:limite])

        elif self.personalidade == "oportunista":
            if random.randint(1, 25) == 1:
                comidas_proximas = [
                    comida for comida in comidas
                    if math.hypot(comida[0] - self.x, comida[1] - self.y) < 400
                ]
                self.alvo_comida = random.choice(comidas_proximas) if comidas_proximas else random.choice(comidas)

        # Movimentação em direção ao alvo de comida
        if self.alvo_comida:
            dx = self.alvo_comida[0] - self.x
            dy = self.alvo_comida[1] - self.y
            distancia = math.hypot(dx, dy)
            if distancia > 0:
                dx /= distancia
                dy /= distancia
                self.x += dx * self.velocidade
                self.y += dy * self.velocidade

        self.x = max(0, min(self.x, MAPA_LARGURA))
        self.y = max(0, min(self.y, MAPA_ALTURA))

        self.segmentos.append((self.x, self.y))
        while len(self.segmentos) > self.tamanho:
            self.segmentos.pop(0)


camera_x = 0
camera_y = 0





# setters das cobras
ia_vermelha = CobraIA((255, 0, 0), "cacadora")
ia_azul = CobraIA((0, 0, 255), "exploradora")
ia_amarela = CobraIA((255, 255, 0), "nervosa")
ia_roxa = CobraIA((255, 0, 255), "oportunista")



ia_vermelha.velocidade = 3.5
ia_azul.velocidade = 3
ia_amarela.velocidade = 4
ia_roxa.velocidade = 3.2

# Pontuação
cobras_ia = [ia_vermelha, ia_azul, ia_amarela, ia_roxa]
fonte = pygame.font.SysFont(None, 30)

#Colisão entre cobras
def colidiu(cobra1, cobra2):
    cabeca = cobra1.raio_cabeca()
    corpo = cobra2.raio_corpo()

    for segmento in cobra2.segmentos[:-5]:
        distancia = math.hypot(
            cobra1.x - segmento[0],
            cobra1.y - segmento[1]
        )

        if distancia < cabeca + corpo:
            return True

    return False

#Dropar comida quando morre
def matar_cobra(cobra):

    quantidade = cobra.tamanho // 2

    #Dropar comida
    for segmento in cobra.segmentos:
        if quantidade <= 0:
            break
        comidas.append((segmento[0] - random.randint(-5, 5),
                         segmento[1] - random.randint(-5, 5))
                         )
        quantidade -= 1

    if cobra == jogador:
        global game_over, tamanho_final
        tamanho_final = cobra.tamanho
        game_over = True
        return

    cobra.tamanho = 10
    cobra.massa = 10
    cobra.segmentos.clear()

    cobra.x = random.randint(
        100,
        MAPA_LARGURA - 100
    )

    cobra.y = random.randint(
        100,
        MAPA_ALTURA - 100
    )

# Loop principal
while True:
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
     
    #Game over
    if game_over:

     tela.fill((20, 20, 20))

     titulo = fonte.render(
        "GAME OVER",
        True,
        (255, 0, 0)
        )

     texto = fonte.render(
        "Pressione R para reiniciar",
        True,
        BRANCO
        )

     pontuacao = fonte.render(
        f"Tamanho final: {tamanho_final}",
        True,
        BRANCO
      )

     tela.blit(
        titulo,
        (
            LARGURA // 2 - titulo.get_width() // 2,
            ALTURA // 2 - 60
        )
      )

     tela.blit(
        pontuacao,
        (
            LARGURA // 2 - pontuacao.get_width() // 2,
            ALTURA // 2
        )
      )

     tela.blit(
        texto,
        (
            LARGURA // 2 - texto.get_width() // 2,
            ALTURA // 2 + 50
        )
      )

     pygame.display.flip()

     teclas = pygame.key.get_pressed()

     if teclas[pygame.K_r]:

        jogador.x = MAPA_LARGURA // 2
        jogador.y = MAPA_ALTURA // 2

        jogador.tamanho = 10
        jogador.massa = 10
        jogador.segmentos.clear()
        tamanho_final = 0

        camera_x = jogador.x - LARGURA // 2
        camera_y = jogador.y - ALTURA // 2

        game_over = False

     clock.tick(FPS)
     continue 

    tela.fill(AZUL)

    # Borda do mapa
    pygame.draw.rect(
        tela,
        BRANCO,
        (
            -camera_x,
            -camera_y,
            MAPA_LARGURA,
            MAPA_ALTURA
        ),
        5
    )

    # Geração de comida
    for comida in comidas:
        pygame.draw.circle(
            tela,
            VERMELHO,
            (int(comida[0] - camera_x), int(comida[1] - camera_y)),
            5
        )

    # Atualizar
    jogador.atualizar(camera_x, camera_y)
    ia_vermelha.atualizar()
    ia_azul.atualizar()
    ia_amarela.atualizar()
    ia_roxa.atualizar()

    #Verificar colisões entre cobras
    todas = [jogador] + cobras_ia

    for i in range(len(todas)):
        cobra = todas[i]
        for outra in todas[i + 1:]:
            if colidiu(cobra, outra):
                if cobra == jogador:
                    game_over = True
                    matar_cobra(jogador)
                else:
                    matar_cobra(cobra)
                continue

            if colidiu(outra, cobra):
                if outra == jogador:
                    game_over = True
                    matar_cobra(jogador)
                else:
                    matar_cobra(outra)
                continue

    camera_x = jogador.x - LARGURA // 2
    camera_y = jogador.y - ALTURA // 2

    # Ativar o efeito de comer a comida
    for comida in comidas[:]:
        distancia = math.hypot(comida[0] - jogador.x, comida[1] - jogador.y)
        if distancia < 20:
            comidas.remove(comida)
            jogador.tamanho += 2
            jogador.massa += 0.25


    # Ativar o efeito de comer a comida para a IA
    for cobra in cobras_ia:
        for comida in comidas[:]:
            distancia = math.hypot(comida[0] - cobra.x, comida[1] - cobra.y)
            if distancia < 20:
                comidas.remove(comida)
                cobra.tamanho += 3
                cobra.massa += 0.15

    # Criar mais comidas
    if len(comidas) < 200:
        comidas.append(
            (
                random.randint(0, MAPA_LARGURA),
                random.randint(0, MAPA_ALTURA)
            )
        )

    # Desenhar
    jogador.desenhar(tela, camera_x, camera_y)
    ia_vermelha.desenhar(tela, camera_x, camera_y)
    ia_azul.desenhar(tela, camera_x, camera_y)
    ia_amarela.desenhar(tela, camera_x, camera_y)
    ia_roxa.desenhar(tela, camera_x, camera_y)

    # Desenhar minimapa
    pygame.draw.rect(
    tela,
    PRETO,
    (
        MINIMAPA_X,
        MINIMAPA_Y,
        MINIMAPA_LARGURA,
        MINIMAPA_ALTURA
    )
)

    pygame.draw.rect(
    tela,
    BRANCO,
    (
        MINIMAPA_X,
        MINIMAPA_Y,
        MINIMAPA_LARGURA,
        MINIMAPA_ALTURA
    ),
    2
)
    
    for comida in comidas:

     mini_x = MINIMAPA_X + (
        comida[0] / MAPA_LARGURA
     ) * MINIMAPA_LARGURA

     mini_y = MINIMAPA_Y + (
        comida[1] / MAPA_ALTURA
     ) * MINIMAPA_ALTURA

     pygame.draw.circle(
        tela,
        VERMELHO,
        (int(mini_x), int(mini_y)),
        1
     )

#Mostrar a cobra no mapa
     mini_x = MINIMAPA_X + (
    jogador.x / MAPA_LARGURA
) * MINIMAPA_LARGURA

    mini_y = MINIMAPA_Y + (
    jogador.y / MAPA_ALTURA
) * MINIMAPA_ALTURA

    pygame.draw.circle(
    tela,
    VERDE,
    (int(mini_x), int(mini_y)),
    4
)

    # Ranking
    ranking = [
        ("Você", jogador.tamanho),
        ("Vermelha", ia_vermelha.tamanho),
        ("Azul", ia_azul.tamanho),
        ("Amarela", ia_amarela.tamanho),
        ("Roxa", ia_roxa.tamanho)
    ]

    ranking.sort(
        key=lambda item: item[1],
        reverse=True
    )

    y = 20
    for posicao, item in enumerate(ranking):
        texto = fonte.render(
            f"{posicao+1}. {item[0]} - {item[1]}",
            True,
            BRANCO
        )
        tela.blit(texto, (20, y))
        y += 25

    pygame.display.flip()
    clock.tick(FPS)

