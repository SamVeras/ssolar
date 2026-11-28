import math

# import numpy as np
import OpenGL.GL as gl
import OpenGL.GLU as glu
import OpenGL.GLUT as glut

# import OpenGL.GLU as glu
from classes import Color, NameMode, Point2D, Point3D, PointInt, ProjectionMode, ViewMode
from nbody import TRAJETORIA_ALPHA, Orbital, SistemaOrbital

# TODO importante: consertar questão de escala para poder representar corpos com massas, densidades e distâncias realistas
# TODO adicionar algum tipo de painel de interface? para mudar as opções todas
# TODO adicionar um display de comandos (F1) para mostrar os comandos e atalhos do programa
# ====================== CONSTANTES ====================== #

ESPESSURA_LINHAS: float = 1.5  # Espessura das linhas desenhadas na tela
DISTANCIA_MOUSE_NOMES: int = 20  # Distância do mouse para mostrar o nome do corpo (em pixels)

# Janela
WIN_TITLE: bytes = b"Interpolacao de Polinomios"
WIN_WIDTH: int = 800
WIN_HEIGHT: int = 600

# Cores
WIN_BG_COLOR: Color = Color(0.05, 0.05, 0.03)
WIN_FG_COLOR: Color = Color(1 - 0.05, 1 - 0.05, 1 - 0.03)
EIXO_X_COR: Color = Color(1.0, 0.0, 0.0)
EIXO_Y_COR: Color = Color(0.0, 1.0, 0.0)
EIXO_Z_COR: Color = Color(0.0, 0.0, 1.0)

VEL_COR: Color = Color(0.0, 1.0, 1.0)  # Cor do vetor de velocidade
ATRACAO_COR: Color = Color(1.0, 1.0, 0.0)  # Cor do vetor de atração

# Simulação
UPDATE_RATE: float = 60.0  # Taxa de atualização do sistema por segundo
DT: float = 1.0 / UPDATE_RATE  # Passo de integração do sistema (em segundos)
TIMER: int = int(DT * 1000)  # Intervalo de tempo para o timer (em milissegundos)

# Camera
MOUSE_SENSIBILIDADE: float = 0.3
DISTANCIA_CLIP: float = 10000.0
AZIMUTE_PADRAO: float = 45.0
ELEVACAO_PADRAO: float = 35.264
ZOOM_PADRAO: float = 650.0
ZOOM_PASSO: float = 50.0
ZOOM_MAX: float = 5000.0
ZOOM_MIN: float = 50.0
FOV_PADRAO: float = 60.0
FOV_PASSO: float = 1.0
FOV_MAX: float = 120.0
FOV_MIN: float = 1.0
VETORES_ESCALA: float = 0.5  # Escala para visualização dos vetores dos corpos

# Demonstração

MASSA_TERRA: float = 5.9722e24
DENSIDADE_TERRA: float = 5514.0
MASSA_LUA: float = 7.342e22
DENSIDADE_LUA: float = 3344.0
MASSA_SOL: float = 1.98847e30
DENSIDADE_SOL: float = 1408.0
DISTANCIA_SOL_TERRA: float = 149_597_870_700.0
DISTANCIA_TERRA_LUA: float = 384_400_000.0

# =================== VARIÁVEIS GLOBAIS ================== #

sistema = SistemaOrbital()  # Instância do sistema n-body

pausado: bool = False
escala_tempo: float = 1.0
tempo_acumulado: float = 0.0
ultimo_tempo: float = -1.0

projecao_atual = ProjectionMode.PERSPECTIVE
viewmode_atual = ViewMode.SOLID
namemode_atual = NameMode.NEAR

camera_azimute: float = AZIMUTE_PADRAO
camera_elevacao: float = ELEVACAO_PADRAO
camera_distancia: float = ZOOM_PADRAO
camera_fov: float = FOV_PADRAO

mouse_pressionado: bool = False
mouse_anterior: PointInt = PointInt(0, 0)

mostrar_grade: bool = True
mostrar_eixos: bool = False
# mostrar_guia: bool = True
mostrar_trajetoria: bool = True
mostrar_velocidade: bool = True
mostrar_atracao: bool = True
mostrar_vetores: bool = True

# dark_mode: bool = True
cor_fg: Color = WIN_FG_COLOR
cor_bg: Color = WIN_BG_COLOR

# ================== FUNÇÕES AUXILIARES ================== #


def inicializar_janela() -> int:
    """Inicializa o OpenGL e a janela. Retorna o ID da janela criada."""
    glut.glutInit()
    glut.glutInitDisplayMode(glut.GLUT_DOUBLE | glut.GLUT_RGB | glut.GLUT_DEPTH | glut.GLUT_MULTISAMPLE)  # pyright: ignore
    glut.glutInitWindowSize(WIN_WIDTH, WIN_HEIGHT)
    id: int = glut.glutCreateWindow(WIN_TITLE)
    gl.glClearColor(*WIN_BG_COLOR, 1.0)  # Define a cor de fundo da janela
    gl.glEnable(gl.GL_DEPTH_TEST)
    gl.glEnable(gl.GL_BLEND)
    gl.glLineWidth(ESPESSURA_LINHAS)
    gl.glBlendFunc(gl.GL_SRC_ALPHA, gl.GL_ONE_MINUS_SRC_ALPHA)
    return id


def registrar_callbacks() -> None:
    """Registra as funções de callback do OpenGL."""
    glut.glutTimerFunc(TIMER, timer, 0)
    glut.glutDisplayFunc(display)
    glut.glutReshapeFunc(reshape)
    glut.glutKeyboardFunc(keyboard)
    glut.glutMouseFunc(mouse)
    glut.glutMotionFunc(mouse_move)
    glut.glutPassiveMotionFunc(mouse_passive)
    glut.glutMouseWheelFunc(mouse_wheel)


def desenhar_eixos(comprimento: float = 1000.0) -> None:
    """Desenha os eixos X, Y e Z na tela."""
    if not mostrar_eixos:
        return

    ### Parte positiva dos eixos
    gl.glBegin(gl.GL_LINES)
    # Eixo X (vermelho)
    gl.glColor4f(*EIXO_X_COR, 1.0)
    gl.glVertex3f(comprimento, 0, 0)
    gl.glVertex3f(0, 0, 0)

    # Eixos Y (verde)
    gl.glColor4f(*EIXO_Y_COR, 1.0)
    gl.glVertex3f(0, comprimento, 0)
    gl.glVertex3f(0, 0, 0)

    # Eixo Z (azul)
    gl.glColor4f(*EIXO_Z_COR, 1.0)
    gl.glVertex3f(0, 0, comprimento)
    gl.glVertex3f(0, 0, 0)

    gl.glEnd()

    gl.glEnable(gl.GL_LINE_STIPPLE)
    gl.glLineStipple(1, 0x0101)
    ### Parte negativa dos eixos
    gl.glBegin(gl.GL_LINES)
    # Eixo X (vermelho)
    gl.glColor4f(*EIXO_X_COR, 1.0)
    gl.glVertex3f(0, 0, 0)
    gl.glVertex3f(-comprimento, 0, 0)

    # Eixos Y (verde)
    gl.glColor4f(*EIXO_Y_COR, 1.0)
    gl.glVertex3f(0, 0, 0)
    gl.glVertex3f(0, -comprimento, 0)

    # Eixo Z (azul)
    gl.glColor4f(*EIXO_Z_COR, 1.0)
    gl.glVertex3f(0, 0, 0)
    gl.glVertex3f(0, 0, -comprimento)

    gl.glEnd()
    gl.glDisable(gl.GL_LINE_STIPPLE)


def desenhar_grade(tamanho: float = 1000.0, passo: float = 50.0, cor: Color | None = None) -> None:
    """Desenha uma grade no plano XY."""
    if not mostrar_grade:
        return

    if cor is None:
        cor = Color(1.0, 1.0, 1.0)

    gl.glColor4f(*cor, 0.1)

    gl.glBegin(gl.GL_LINES)

    x = -tamanho
    while x <= tamanho:
        if x == 0 and mostrar_eixos:
            x += passo
            continue

        gl.glVertex3f(x, -tamanho, 0.0)
        gl.glVertex3f(x, tamanho, 0.0)
        x += passo

    y = -tamanho
    while y <= tamanho:
        if y == 0 and mostrar_eixos:
            y += passo
            continue

        gl.glVertex3f(-tamanho, y, 0.0)
        gl.glVertex3f(tamanho, y, 0.0)
        y += passo
    gl.glEnd()


def desenhar_guia(orbital: Orbital) -> None:
    """Desenha a projeção do corpo no plano XY e suas guias até os eixos."""
    # if not mostrar_guia:
    if not mostrar_eixos:
        return

    x, y, z = orbital.pos

    gl.glEnable(gl.GL_LINE_STIPPLE)

    # Linha vertical do corpo até o plano XY
    gl.glLineStipple(1, 0x3333)
    gl.glColor4f(*EIXO_Z_COR, 0.7)
    gl.glBegin(gl.GL_LINES)
    gl.glVertex3f(x, y, z)
    gl.glVertex3f(x, y, 0.0)
    gl.glEnd()

    # Linhas no plano XY até os eixos X e Y
    gl.glLineStipple(1, 0x0F0F)
    gl.glBegin(gl.GL_LINES)

    # até o eixo X (ou seja, y = 0)
    gl.glColor4f(*EIXO_Y_COR, 0.5)
    gl.glVertex3f(x, y, 0.0)
    gl.glVertex3f(x, 0.0, 0.0)

    # até o eixo Y (ou seja, x = 0)
    gl.glColor4f(*EIXO_X_COR, 0.5)
    gl.glVertex3f(x, y, 0.0)
    gl.glVertex3f(0.0, y, 0.0)

    gl.glEnd()
    gl.glDisable(gl.GL_LINE_STIPPLE)


def desenhar_trajetoria(orbital: Orbital) -> None:
    """Desenha a trajetória do corpo orbital."""
    if not mostrar_trajetoria:
        return

    if len(orbital.trajetoria) < 2:
        return

    # gl.glEnable(gl.GL_LINE_STIPPLE)
    # gl.glLineStipple(2, 0xAAAA)
    # gl.glColor4f(*orbital.cor, 1.0)
    gl.glBegin(gl.GL_LINE_STRIP)

    for i, ponto in enumerate(orbital.trajetoria):
        alpha = min(TRAJETORIA_ALPHA, i / len(orbital.trajetoria))  # 0.1 = 10% do comprimento da trajetória é gradiente
        gl.glColor4f(*orbital.cor, alpha)  # Gradiente
        gl.glVertex3f(*ponto)

    gl.glEnd()
    # gl.glDisable(gl.GL_LINE_STIPPLE)


def desenhar_vetor(pos: Point3D, vetor: Point3D, cor: Color | None = None, comprimento: float = 0.0) -> None:
    """Desenha um vetor a partir de uma posição inicial."""
    if cor is None:
        cor = Color.rand()

    # Se o comprimento for zero ou menor, nós mostramos o vetor com seu comprimento original.
    if comprimento > 0.0:
        vetor = normalizar(vetor) * comprimento

    gl.glColor4f(*cor, 1.0)
    gl.glBegin(gl.GL_LINES)
    gl.glVertex3f(*pos)
    gl.glVertex3f(*(pos + vetor))
    gl.glEnd()


def desenhar_nome(orbital: Orbital) -> None:
    """Desenha o nome do corpo orbital na tela."""
    if namemode_atual == NameMode.NONE:
        return

    dist = distancia_mouse_ponto3d(orbital.pos, mouse_anterior.x, mouse_anterior.y)
    if namemode_atual == NameMode.NEAR and dist > DISTANCIA_MOUSE_NOMES:
        return

    fonte = glut.GLUT_BITMAP_HELVETICA_12  # pyright: ignore
    texto = orbital.nome.encode("utf-8")
    largura = sum(glut.glutBitmapWidth(fonte, c) for c in texto)
    offset = orbital.raio * 2.0  # Ajuste para posicionar o texto acima

    gl.glColor3f(*cor_fg)
    gl.glRasterPos3f(orbital.pos.x, orbital.pos.y, orbital.pos.z + offset)
    gl.glBitmap(0, 0, 0, 0, -largura / 2, 0, None)  # centralizar
    glut.glutBitmapString(glut.GLUT_BITMAP_HELVETICA_12, orbital.nome.encode("utf-8"))  # pyright: ignore


def desenhar_velocidade(orbital: Orbital) -> None:
    """Desenha o vetor de velocidade do corpo orbital."""
    if not mostrar_velocidade:
        return
    desenhar_vetor(orbital.pos, orbital.vel * VETORES_ESCALA, cor=VEL_COR)


def desenhar_atracao(orbital: Orbital) -> None:
    """Desenha o vetor de atração do corpo orbital."""
    if not mostrar_atracao:
        return
    desenhar_vetor(orbital.pos, orbital.ultima_forca * VETORES_ESCALA, cor=ATRACAO_COR)


def desenhar_vetores(orbital: Orbital) -> None:
    """Desenha os vetores de velocidade, aceleração e atração do corpo orbital."""
    if not mostrar_vetores:
        return

    desenhar_velocidade(orbital)
    desenhar_atracao(orbital)


def desenhar_orbital(orbital: Orbital) -> None:
    """Desenha um corpo orbital na tela."""
    gl.glPushMatrix()

    gl.glTranslatef(*orbital.pos)
    gl.glColor3f(*orbital.cor)

    match viewmode_atual:
        case ViewMode.WIRE:
            glut.glutWireSphere(orbital.raio, 16, 8)
        case ViewMode.SOLID:
            glut.glutSolidSphere(orbital.raio, 16, 8)
        case ViewMode.SOLID_WIRE:
            # gl.glColor3f(*cor_fg)
            gl.glColor3f(*WIN_BG_COLOR)  # preto fica melhor em light e dark
            glut.glutWireSphere(orbital.raio, 16, 8)
            gl.glColor3f(*orbital.cor)
            glut.glutSolidSphere(orbital.raio * 0.95, 16, 8)

    gl.glPopMatrix()


def posicionar_camera() -> None:
    """Posiciona a câmera na cena com base nos ângulos de azimute e elevação."""
    az = math.radians(camera_azimute)
    el = math.radians(camera_elevacao)

    x = camera_distancia * math.cos(el) * math.cos(az)  # x = distancia * cos(elevacao) * cos(azimute)
    y = camera_distancia * math.cos(el) * math.sin(az)  # y = distancia * cos(elevacao) * sin(azimute)
    z = camera_distancia * math.sin(el)  # z = distancia * sin(elevacao)

    glu.gluLookAt(x, y, z, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0)


def atualizar_tela() -> None:
    """Atualiza a tela chamando a função de display."""
    glut.glutPostRedisplay()
    reshape(glut.glutGet(glut.GLUT_WINDOW_WIDTH), glut.glutGet(glut.GLUT_WINDOW_HEIGHT))


def mundo_para_tela(pos: Point3D) -> Point2D | None:
    """Converte coordenadas do mundo 3D para coordenadas da tela 2D."""
    mm = gl.glGetDoublev(gl.GL_MODELVIEW_MATRIX)
    pm = gl.glGetDoublev(gl.GL_PROJECTION_MATRIX)
    vp = gl.glGetIntegerv(gl.GL_VIEWPORT)

    x, y, z = glu.gluProject(*pos, mm, pm, vp)

    if z < 0 or z > 1:
        return None  # fora do plano de visão

    return Point2D(x, vp[3] - y)  # inverte o eixo Y para coordenadas de tela


def distancia_mouse_ponto3d(ponto: Point3D, mouse_x: int, mouse_y: int) -> float:
    """Calcula a distância entre um ponto 3D e a posição do mouse na tela."""
    ponto_tela = mundo_para_tela(ponto)
    if ponto_tela is None:
        return float("inf")  # ponto fora da tela

    dx = ponto_tela.x - mouse_x
    dy = ponto_tela.y - mouse_y
    return math.sqrt(dx * dx + dy * dy)


def clamp(n: float, smallest: float, largest: float) -> float:
    """Limita um valor entre um mínimo e um máximo."""
    return max(smallest, min(n, largest))


def magnitude(v: Point3D) -> float:
    """Calcula a magnitude (norma) de um vetor 3D."""
    return math.sqrt(v.x**2 + v.y**2 + v.z**2)


def normalizar(v: Point3D) -> Point3D:
    """Normaliza um vetor 3D, retornando um vetor unitário na mesma direção."""
    mag = magnitude(v)
    if mag == 0:
        return Point3D(0.0, 0.0, 0.0)
    return Point3D(v.x / mag, v.y / mag, v.z / mag)


def distancia_2d(p1: Point2D, p2: Point2D) -> float:
    """Calcula a distância entre dois pontos 2D."""
    return math.sqrt((p1.x - p2.x) ** 2 + (p1.y - p2.y) ** 2)


# def distancia_3d(p1: Point3D, p2: Point3D) -> float:
#     """Calcula a distância entre dois pontos 3D."""
#     return math.sqrt((p1.x - p2.x) ** 2 + (p1.y - p2.y) ** 2 + (p1.z - p2.z) ** 2)

# ======================= CALLBACKS ====================== #


def timer(value: int) -> None:
    global tempo_acumulado, ultimo_tempo

    agora = glut.glutGet(glut.GLUT_ELAPSED_TIME)

    if ultimo_tempo < 0:
        ultimo_tempo = agora

    delta_tempo = (agora - ultimo_tempo) / 1000.0  # ms -> s
    ultimo_tempo = agora

    if not pausado:
        tempo_acumulado += delta_tempo * escala_tempo
        while tempo_acumulado >= DT:
            sistema.atualizar(DT)
            tempo_acumulado -= DT

    glut.glutPostRedisplay()
    glut.glutTimerFunc(TIMER, timer, 0)


def display() -> None:
    gl.glClear(gl.GL_COLOR_BUFFER_BIT | gl.GL_DEPTH_BUFFER_BIT)  # pyright: ignore
    gl.glMatrixMode(gl.GL_MODELVIEW)
    gl.glLoadIdentity()

    posicionar_camera()

    desenhar_grade(cor=cor_fg, tamanho=DISTANCIA_CLIP, passo=100)
    desenhar_eixos(DISTANCIA_CLIP)

    for corpo in sistema.corpos:
        desenhar_trajetoria(corpo)
        desenhar_orbital(corpo)
        desenhar_nome(corpo)
        desenhar_guia(corpo)
        desenhar_vetores(corpo)

    glut.glutSwapBuffers()


def reshape(width: int, height: int) -> None:
    height = max(1, height)
    width = max(1, width)

    gl.glViewport(0, 0, width, height)

    gl.glMatrixMode(gl.GL_PROJECTION)
    gl.glLoadIdentity()

    match projecao_atual:
        case ProjectionMode.ORTHOGRAPHIC:
            escala = camera_distancia / ZOOM_PADRAO
            gl.glOrtho(
                -width / 2 * escala,
                width / 2 * escala,
                -height / 2 * escala,
                height / 2 * escala,
                -DISTANCIA_CLIP,
                DISTANCIA_CLIP,
            )

        case ProjectionMode.PERSPECTIVE:
            glu.gluPerspective(camera_fov, width / height, 1.0, DISTANCIA_CLIP)

        case _:
            raise ValueError(f"Projeção desconhecida.: {projecao_atual}")

    gl.glMatrixMode(gl.GL_MODELVIEW)
    gl.glLoadIdentity()


def keyboard(key: bytes, x: int, y: int) -> None:
    if key == b"\x1b" or key == b"q":
        glut.glutLeaveMainLoop()

    if key == b"p":
        # Muda entre projeçç~ao ortográfica e perspectiva
        global projecao_atual
        if projecao_atual == ProjectionMode.ORTHOGRAPHIC:
            projecao_atual = ProjectionMode.PERSPECTIVE
        else:
            projecao_atual = ProjectionMode.ORTHOGRAPHIC

        atualizar_tela()

    if key == b"v":
        # Muda modo de visualização de sólidos
        global viewmode_atual
        if viewmode_atual == ViewMode.WIRE:
            viewmode_atual = ViewMode.SOLID
        elif viewmode_atual == ViewMode.SOLID:
            viewmode_atual = ViewMode.SOLID_WIRE
        else:
            viewmode_atual = ViewMode.WIRE

        atualizar_tela()

    if key == b" ":
        # Pausa ou retoma a simulação
        global pausado
        pausado = not pausado
        atualizar_tela()

    global escala_tempo
    if key == b"1":
        escala_tempo = 0.5
        atualizar_tela()
    if key == b"2":
        escala_tempo = 1.0
        atualizar_tela()
    if key == b"3":
        escala_tempo = 2.0
        atualizar_tela()
    if key == b"4":
        escala_tempo = 4.0
        atualizar_tela()
    if key == b"5":
        escala_tempo = 8.0
        atualizar_tela()

    if key == b"r":
        # Reseta posição e zoom da camera
        global camera_azimute, camera_elevacao, camera_distancia
        camera_azimute = AZIMUTE_PADRAO
        camera_elevacao = ELEVACAO_PADRAO
        camera_distancia = ZOOM_PADRAO
        atualizar_tela()

    if key == b"f":
        # Reseta FOV para o valor padrão
        global camera_fov
        camera_fov = FOV_PADRAO
        atualizar_tela()

    if key == b"g":
        global mostrar_grade
        mostrar_grade = not mostrar_grade
        atualizar_tela()

    if key == b"e":
        global mostrar_eixos
        mostrar_eixos = not mostrar_eixos
        atualizar_tela()

    # if key == b"h":
    #     global mostrar_guia
    #     mostrar_guia = not mostrar_guia
    #     atualizar_tela()

    if key == b"t":
        global mostrar_trajetoria
        mostrar_trajetoria = not mostrar_trajetoria
        atualizar_tela()

    if key == b"h":
        global namemode_atual
        if namemode_atual == NameMode.ALL:
            namemode_atual = NameMode.NEAR
        elif namemode_atual == NameMode.NEAR:
            namemode_atual = NameMode.NONE
        else:
            namemode_atual = NameMode.ALL

        atualizar_tela()

    if key == b"z":
        global mostrar_atracao
        mostrar_atracao = not mostrar_atracao
        atualizar_tela()

    if key == b"x":
        global mostrar_velocidade
        mostrar_velocidade = not mostrar_velocidade
        atualizar_tela()

    if key == b"c":
        global mostrar_vetores
        mostrar_vetores = not mostrar_vetores
        atualizar_tela()

    if key == b"d":
        global cor_bg, cor_fg
        cor_bg, cor_fg = cor_fg, cor_bg
        gl.glClearColor(*cor_bg, 1.0)
        atualizar_tela()


def mouse(button: int, state: int, x: int, y: int) -> None:
    global mouse_pressionado, mouse_anterior

    if button == glut.GLUT_LEFT_BUTTON:
        mouse_pressionado = state == glut.GLUT_DOWN
        mouse_anterior = PointInt(x, y)


def mouse_move(x: int, y: int) -> None:
    global camera_azimute, camera_elevacao, mouse_anterior

    if not mouse_pressionado:
        return

    dx = x - mouse_anterior.x
    dy = y - mouse_anterior.y

    camera_azimute -= dx * MOUSE_SENSIBILIDADE
    camera_elevacao += dy * MOUSE_SENSIBILIDADE

    # Evita que a câmera ultrapasse os polos
    camera_elevacao = max(-89.0, min(89.0, camera_elevacao))

    glut.glutPostRedisplay()
    mouse_anterior = PointInt(x, y)


def mouse_passive(x: int, y: int) -> None:
    global mouse_anterior
    mouse_anterior = PointInt(x, y)


def mouse_wheel(button: int, dir: int, x: int, y: int) -> None:

    mod = glut.glutGetModifiers()

    # Scroll Padrão: Zoom

    if mod & glut.GLUT_ACTIVE_SHIFT:
        global camera_fov
        if dir > 0:
            camera_fov -= FOV_PASSO
        else:
            camera_fov += FOV_PASSO
        camera_fov = clamp(camera_fov, FOV_MIN, FOV_MAX)

    else:
        global camera_distancia
        if dir > 0:
            camera_distancia -= ZOOM_PASSO
        else:
            camera_distancia += ZOOM_PASSO
        camera_distancia = clamp(camera_distancia, ZOOM_MIN, ZOOM_MAX)

    atualizar_tela()


# ========================= MAIN ========================= #


def main() -> None:
    """Função principal do programa."""
    if inicializar_janela() < 1:
        raise RuntimeError("Erro ao criar a janela do OpenGL.")

    registrar_callbacks()

    # Adicionar Terra, Sol e Lua ao sistema

    # terra = Orbital(
    #     pos=Point3D(400.0, 300.0, 0.0),
    #     vel=Point3D(0.0, 0.0, 0.0),
    #     acc=Point3D(0.0, 0.0, 0.0),
    #     massa=MASSA_TERRA,
    #     densidade=DENSIDADE_TERRA,
    # )

    corpo_central = Orbital(
        pos=Point3D(0.0, 0.0, 100.0),
        vel=Point3D(0.0, 0.0, 0.0),
        acc=Point3D(0.0, 0.0, 0.0),
        massa=5.514e16,
        densidade=5.9722e12,
        nome="C1",
    )
    corpo_orbita1 = Orbital(
        pos=Point3D(-150.0, 0, -10.0),
        vel=Point3D(0.0, -150.0, 0.0),
        acc=Point3D(0.0, 0.0, 0.0),
        massa=5.514e16,
        densidade=5.9722e12,
        nome="B1",
    )
    corpo_orbita2 = Orbital(
        pos=Point3D(150.0, 0.0, -50.0),
        vel=Point3D(0.0, 150.0, 0.0),
        acc=Point3D(0.0, 0.0, 0.0),
        massa=5.514e16,
        densidade=5.9722e12,
        nome="B2",
    )

    sistema.adicionar_corpo(corpo_central)
    sistema.adicionar_corpo(corpo_orbita1)
    sistema.adicionar_corpo(corpo_orbita2)
    glut.glutMainLoop()


if __name__ == "__main__":
    main()
