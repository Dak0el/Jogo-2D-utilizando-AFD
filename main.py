import pygame
from automato import AutomatoPersonagem

#INICIALIZAÇÃO
pygame.init()

pygame.font.init()
fonte_debug = pygame.font.SysFont('Arial', 15)


LARGURA, ALTURA = 800, 600
tela = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("Homem Aranha")
clock = pygame.time.Clock()

animacoes = {
    'parado': [pygame.image.load(f'assets/idle/{i}-i.png').convert_alpha() for i in range(2, 11)],
    'andando': [pygame.image.load(f'assets/moving/{i}-m.png').convert_alpha() for i in range(1, 13)],
    'ataque1': [pygame.image.load(f'assets/attack/{i}-a.png').convert_alpha() for i in range(1, 6)],
    'ataque2': [pygame.image.load(f'assets/attack/{i}-a.png').convert_alpha() for i in range(6, 14)],
    'chute': [pygame.image.load(f'assets/kick/{i}-k.png').convert_alpha() for i in range(1, 6)],
    'teia': [pygame.image.load(f'assets/web/{i}-w.png').convert_alpha() for i in range(8, 13)],
    'vaiTeia': [pygame.image.load(f'assets/web/{i}-w.png').convert_alpha() for i in range(1, 6)],
    'pulando': [pygame.image.load(f'assets/jump/{i}-j.png').convert_alpha() for i in range(1, 14)],
    'combo': [pygame.image.load(f'assets/combo/{i}-c.png').convert_alpha() for i in range(1, 9)],
    'dodge': [pygame.image.load(f'assets/dodge/d-{i}.png').convert_alpha() for i in range(1, 11)],
    'chao' : [pygame.image.load(f'assets/grounded/{i}-g.png').convert_alpha() for i in range(1, 10)]
}

# ALFABETO
fsm = AutomatoPersonagem(Alfabeto="WASDJK-COMBO-FIM")

for nome, imagens in animacoes.items():#criação dos estados
    fsm.criaEstado(nome,imagens, inicial=(nome == 'parado'))

#DEFINIÇÃO DAS TRANSIÇÕES
# --- ORIGEM: PARADO ---
fsm.criaTransicao('parado', 'andando', 'D')
fsm.criaTransicao('parado', 'andando', 'A')
fsm.criaTransicao('parado', 'ataque1', 'J')
fsm.criaTransicao('parado', 'chao', 'S')
fsm.criaTransicao('parado', 'chute', 'K')
fsm.criaTransicao('parado', 'dodge', 'desvio')
fsm.criaTransicao('parado', 'pulando', 'W')
fsm.criaTransicao('parado', 'vaiTeia', 'VAI_TEIA')

# --- ORIGEM: ANDANDO ---
fsm.criaTransicao('andando', 'ataque1', 'J')
fsm.criaTransicao('andando', 'chao', 'S')
fsm.criaTransicao('andando', 'dodge', 'desvio')
fsm.criaTransicao('andando', 'parado', 'PARAR')
fsm.criaTransicao('andando', 'pulando', 'W')
fsm.criaTransicao('andando', 'vaiTeia', 'VAI_TEIA')

# --- ORIGEM: CHAO ---
fsm.criaTransicao('chao', 'chao', 'S')
fsm.criaTransicao('chao', 'parado', 'PARAR')
fsm.criaTransicao('chao', 'vaiTeia', 'VAI_TEIA')
fsm.criaTransicao('chao', 'andando', 'D')
fsm.criaTransicao('chao', 'andando', 'A')
fsm.criaTransicao('chao', 'pulando', 'W')

# --- ORIGEM: ATAQUE / COMBO ---
fsm.criaTransicao('ataque1', 'ataque2', 'J')  # Combo de soco
fsm.criaTransicao('ataque2', 'combo', 'combo')

# --- ORIGEM: VAITEIA ---
fsm.criaTransicao('vaiTeia', 'parado', 'FIM')

# --- ORIGEM: COMBO ---
fsm.criaTransicao('combo', 'vaiTeia', 'VAI_TEIA')


# Transições de retorno
for estado_atq in ['ataque1', 'ataque2', 'chute', 'pulando', 'combo', 'vaiTeia','dodge']:
    fsm.criaTransicao(estado_atq, 'parado', 'FIM')
# fundo
imagem_fundo = pygame.image.load('assets/fundo.png').convert()
imagem_fundo = pygame.transform.scale(imagem_fundo, (LARGURA, ALTURA))

fsm.inicializa()#inicializa o automato
# Variáveis de controle
frame_idx = 0.0
pos_x, pos_y = 100, 400
vel_y = 0
gravidade = 0.4
forca_pulo = -10
no_chao = True
chao_y = 400
velocidade = 3
olhando_direita = True
historico_teclas = []
projeteis = []
executando = True

while executando:

    tela.blit(imagem_fundo, (0, 0))
    estado_anterior = fsm.obter_estado_atual()

    #PROCESSAMENTO DE ENTRADA
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            executando = False

        if evento.type == pygame.KEYDOWN:
            historico_teclas.append(evento.key)#empilha té 3 entradas(buffer)
            if len(historico_teclas) > 3:
                historico_teclas.pop(0)
            if historico_teclas == [pygame.K_j,pygame.K_j,pygame.K_k]:#combo de perna
                fsm.processar_tecla('combo')
                historico_teclas.clear()
            elif historico_teclas == [pygame.K_s,pygame.K_d,pygame.K_j]:#teia direita
                fsm.processar_tecla('VAI_TEIA')
                historico_teclas.clear()
            elif historico_teclas == [pygame.K_s,pygame.K_a,pygame.K_j]:#teia esquerda
                fsm.processar_tecla('VAI_TEIA')
                historico_teclas.clear()
            elif historico_teclas == [pygame.K_a,pygame.K_a,pygame.K_a]:
                pos_x -= 50
                olhando_direita = True
                fsm.processar_tecla('desvio')
                historico_teclas.clear()
            elif historico_teclas == [pygame.K_d,pygame.K_d,pygame.K_d]:
                olhando_direita = False
                pos_x += 50
                fsm.processar_tecla('desvio')
                historico_teclas.clear()
            elif evento.key == pygame.K_j:#soco
                fsm.processar_tecla('J')
            elif evento.key == pygame.K_k:#chute
                fsm.processar_tecla('K')
            elif evento.key == pygame.K_w:#pulo
                if estado_atual in ('parado','andando') and no_chao:
                    vel_y = forca_pulo
                    no_chao = False
                    fsm.processar_tecla('W')
            elif evento.key == pygame.K_s:
                fsm.processar_tecla('S')
            elif evento.key == pygame.K_ESCAPE:
                    executando = False

    #MOVIMENTAÇÃO
    teclas = pygame.key.get_pressed()
    estado_atual = fsm.obter_estado_atual()

    if estado_atual in ('parado','andando','pulando','chao'):
        if teclas[pygame.K_d]:
            fsm.processar_tecla('D')
            pos_x += velocidade
            olhando_direita = True
        elif teclas[pygame.K_a]:
            fsm.processar_tecla('A')
            pos_x -= velocidade
            olhando_direita = False
        elif teclas[pygame.K_s]:
            fsm.processar_tecla('S')
        else:
            fsm.processar_tecla('PARAR')
    if not no_chao:
        vel_y += gravidade
        pos_y += vel_y

        if pos_y >= chao_y:
            pos_y = chao_y
            vel_y = 0
            no_chao = True

    #LÓGICA DE ANIMAÇÃO

    if estado_atual != estado_anterior:
        frame_idx = 0.0

    lista_frames = animacoes[estado_atual]
    frame_idx += 0.2

    # Verificação de fim de animação
    if frame_idx >= len(lista_frames):
        # Lógica especial para disparar a teia no exato fim da animação 'vaiTeia'
        if estado_atual == 'vaiTeia':
            projeteis.append(
                {'x': pos_x + (5 if olhando_direita else -50),
                 'y': pos_y + 25,
                 'dir': olhando_direita,
                 'frame': 0.0})
        fsm.processar_tecla('FIM')#volta para o estado padrão
        frame_idx = 0.0

    #RENDERIZAÇÃO
    img_final = animacoes[estado_atual][int(frame_idx)]
    if not olhando_direita:
        img_final = pygame.transform.flip(img_final, True, False)

    rect = img_final.get_rect(midbottom=(pos_x, 550 - (chao_y - pos_y)))
    tela.blit(img_final, rect)

    #Renderização de Projéteis
    for p in projeteis[:]:
        p['x'] += 10 if p['dir'] else -10

        # Avança o frame da teia em movimento
        p['frame'] += 0.3
        if p['frame'] >= len(animacoes['teia']):
            p['frame'] = 0

        img_projetil = animacoes['teia'][int(p['frame'])]
        if not p['dir']:
            img_projetil = pygame.transform.flip(img_projetil, True, False)

        tela.blit(img_projetil, (p['x'], p['y']))

        # Remove se sair da tela
        if p['x'] > LARGURA or p['x'] < -50:
            projeteis.remove(p)

    #Debug

    texto_estado = fonte_debug.render(f"Estado Atual: {estado_atual}", True, (255, 255, 255))
    nomes_teclas = [pygame.key.name(k).upper() for k in historico_teclas]
    texto_buffer = fonte_debug.render(f"Buffer (Combo): {nomes_teclas}", True, (255, 255, 0))
    texto_posicao = fonte_debug.render(f"Posição: X={pos_x} | Y={pos_y:.1f} | Vel Y={vel_y:.1f}", True,(0, 255, 255))  # Ciano
    texto_frame = fonte_debug.render(f"Frame de Animação: {frame_idx:.2f}", True, (200, 200, 200))
    painel = pygame.Surface((400, 140))
    painel.set_alpha(150)
    painel.fill((0, 0, 0))
    tela.blit(painel, (10, 10))
    tela.blit(texto_estado, (20, 15))
    tela.blit(texto_buffer, (20, 45))
    tela.blit(texto_posicao, (20, 75))
    tela.blit(texto_frame, (20, 105))

    pygame.display.flip()
    clock.tick(60)



pygame.quit()