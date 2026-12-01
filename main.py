import math
import time

import OpenGL.GL as gl
import OpenGL.GLU as glu
import OpenGL.GLUT as glut

import auxiliares as a
import constantes as c
import desenhar as d
import estado as e
import fisica
from classes import GridMode, NameMode, Point2D, Point3D, PointInt, ProjectionMode, Regua, SizeMode, ViewMode
from nbody import Orbital
from sistema_solar_jpl import criar_corpos

# TODO importante: consertar questão de escala para poder representar corpos com massas, densidades e distâncias realistas
# TODO adicionar algum tipo de painel de interface? para mudar as opções todas
# TODO adicionar um display de comandos (F1) para mostrar os comandos e atalhos do programa
# TODO adicionar logging?

# ======================================================== #
#                          FUNÇÕES                         #
# ======================================================== #


def inicializar_janela() -> int:
    """Inicializa o OpenGL e a janela. Retorna o ID da janela criada."""
    glut.glutInit()
    glut.glutInitDisplayMode(glut.GLUT_DOUBLE | glut.GLUT_RGB | glut.GLUT_DEPTH | glut.GLUT_MULTISAMPLE)  # pyright: ignore
    glut.glutInitWindowSize(c.WIN_WIDTH, c.WIN_HEIGHT)
    id: int = glut.glutCreateWindow(c.WIN_TITLE)
    gl.glClearColor(*c.WIN_BG_COLOR, 1.0)  # Define a cor de fundo da janela
    gl.glEnable(gl.GL_DEPTH_TEST)
    gl.glEnable(gl.GL_BLEND)
    gl.glLineWidth(c.ESPESSURA_LINHAS)
    gl.glBlendFunc(gl.GL_SRC_ALPHA, gl.GL_ONE_MINUS_SRC_ALPHA)
    return id


def registrar_callbacks() -> None:
    """Registra as funções de callback do OpenGL."""
    glut.glutTimerFunc(c.TIMER, timer, 0)
    glut.glutDisplayFunc(display)
    glut.glutReshapeFunc(reshape)
    glut.glutKeyboardFunc(keyboard)
    glut.glutMouseFunc(mouse)
    glut.glutMotionFunc(mouse_move)
    glut.glutPassiveMotionFunc(mouse_passive)
    glut.glutMouseWheelFunc(mouse_wheel)


def posicionar_camera() -> None:
    """Posiciona a câmera na cena com base nos ângulos de azimute e elevação."""
    az = math.radians(e.camera_azimute)
    el = math.radians(e.camera_elevacao)

    x = e.camera_distancia * math.cos(el) * math.cos(az)  # x = distancia * cos(elevacao) * cos(azimute)
    y = e.camera_distancia * math.cos(el) * math.sin(az)  # y = distancia * cos(elevacao) * sin(azimute)
    z = e.camera_distancia * math.sin(el)  # z = distancia * sin(elevacao)

    alvo = Point3D() if e.corpo_foco is None else e.corpo_foco.pos * c.ESCALA_ESPACIAL
    glu.gluLookAt(alvo.x + x, alvo.y + y, alvo.z + z, alvo.x, alvo.y, alvo.z, 0.0, 0.0, 1.0)


def atualizar_tela() -> None:
    """Atualiza a tela chamando a função de display."""
    # glut.glutPostRedisplay()
    reshape(glut.glutGet(glut.GLUT_WINDOW_WIDTH), glut.glutGet(glut.GLUT_WINDOW_HEIGHT))


def calcular_fps() -> None:
    """Calcula o FPS (frames por segundo) da simulação."""
    e.frame_count += 1
    tempo_atual = time.perf_counter()
    delta_tempo = tempo_atual - e.ultimo_fps

    if delta_tempo >= 1.0 / c.FPS_UPDATE_RATE:
        e.fps = e.frame_count / delta_tempo
        e.frame_count = 0
        e.ultimo_fps = tempo_atual


def selecionar_orbital(mouse_x: int, mouse_y: int) -> None:
    """Seleciona o corpo orbital mais próximo do mouse."""
    selecionado: Orbital | None = None
    menor_distancia: float = float("inf")

    for corpo in e.sistema.corpos:
        pos_tela = a.mundo_para_tela(corpo.pos)
        if pos_tela is None:
            continue

        distancia = a.distancia_2d(Point2D(mouse_x, mouse_y), pos_tela)

        borda = a.mundo_para_tela(corpo.pos + Point3D(z=corpo.raio))
        if not borda:
            continue
        raio_2d = a.distancia_2d(pos_tela, borda)

        if distancia <= raio_2d + c.DISTANCIA_CLICK and distancia < menor_distancia:
            selecionado = corpo
            menor_distancia = distancia

    e.corpo_selecionado = selecionado


# ======================================================== #
#                     CALLBACKS OPENGL                     #
# ======================================================== #


def timer(value: int) -> None:
    agora = glut.glutGet(glut.GLUT_ELAPSED_TIME)

    if e.ultimo_tempo < 0:
        e.ultimo_tempo = agora

    delta_tempo = (agora - e.ultimo_tempo) / 1000.0  # ms -> s
    e.ultimo_tempo = agora

    if not e.pausado:
        velocidade = c.VELOCIDADES[e.velocidade_tecla][1]  # anos simulados por segundo

        dt = min(fisica.DT, velocidade * c.TIMER / 1000 / c.PASSOS_POR_TICK)
        e.tempo_acumulado += delta_tempo * velocidade

        e.limitado_cpu = False
        limite = time.perf_counter() + c.ORCAMENTO_SIMULACAO  # até quando podemos gastar em simular nessa chamada
        while e.tempo_acumulado >= dt:
            if time.perf_counter() >= limite:
                e.tempo_acumulado = 0.0  # descarta o tempo restante
                e.limitado_cpu = True
                break
            e.sistema.atualizar(dt)
            e.tempo_acumulado -= dt

    glut.glutPostRedisplay()
    glut.glutTimerFunc(c.TIMER, timer, 0)


def display() -> None:
    gl.glClear(gl.GL_COLOR_BUFFER_BIT | gl.GL_DEPTH_BUFFER_BIT)  # pyright: ignore
    gl.glMatrixMode(gl.GL_MODELVIEW)
    gl.glLoadIdentity()

    posicionar_camera()
    gl.glScalef(c.ESCALA_ESPACIAL, c.ESCALA_ESPACIAL, c.ESCALA_ESPACIAL)

    d.desenhar_grade(cor=e.cor_fg, tamanho=c.TAMANHO_GRADE_EIXOS, passo=1)
    d.desenhar_eixos(c.TAMANHO_GRADE_EIXOS)

    for corpo in e.sistema.corpos:
        d.desenhar_trajetoria(corpo)
        d.desenhar_orbital(corpo)
        d.desenhar_guia(corpo)
        d.desenhar_vetores(corpo)

    calcular_fps()

    for regua in e.reguas:
        d.desenhar_regua(regua)

    d.desenhar_interface()

    glut.glutSwapBuffers()


def reshape(width: int, height: int) -> None:
    height = max(1, height)
    width = max(1, width)

    gl.glViewport(0, 0, width, height)

    gl.glMatrixMode(gl.GL_PROJECTION)
    gl.glLoadIdentity()

    match e.projecao_atual:
        case ProjectionMode.ORTHOGRAPHIC:
            escala = a.unidades_por_pixel(height, e.camera_distancia, e.camera_fov)
            gl.glOrtho(
                -width / 2 * escala,
                width / 2 * escala,
                -height / 2 * escala,
                height / 2 * escala,
                -c.DISTANCIA_CLIP,
                c.DISTANCIA_CLIP,
            )

        case ProjectionMode.PERSPECTIVE:
            glu.gluPerspective(e.camera_fov, width / height, e.camera_distancia * c.CLIP_PERTO_FRACAO, c.DISTANCIA_CLIP)

        case _:
            raise ValueError(f"Projeção desconhecida.: {e.projecao_atual}")

    gl.glMatrixMode(gl.GL_MODELVIEW)
    gl.glLoadIdentity()


def keyboard(key: bytes, x: int, y: int) -> None:
    match key:
        case b"\x1b" | b"q":  # esc
            glut.glutLeaveMainLoop()

        case b"p":
            # Muda entre projeçç~ao ortográfica e perspectiva
            if e.projecao_atual == ProjectionMode.ORTHOGRAPHIC:
                e.projecao_atual = ProjectionMode.PERSPECTIVE
            else:
                e.projecao_atual = ProjectionMode.ORTHOGRAPHIC
            print(e.projecao_atual)

        case b"v":
            # Muda modo de visualização de sólidos
            if e.viewmode_atual == ViewMode.WIRE:
                e.viewmode_atual = ViewMode.SOLID
            elif e.viewmode_atual == ViewMode.SOLID:
                e.viewmode_atual = ViewMode.SOLID_WIRE
            else:
                e.viewmode_atual = ViewMode.WIRE
            print(e.viewmode_atual)

        case b" ":
            e.pausado = not e.pausado

        case _ if key in c.VELOCIDADES:
            e.velocidade_tecla = key

        case b"r":
            e.camera_azimute = c.AZIMUTE_PADRAO
            e.camera_elevacao = c.ELEVACAO_PADRAO
            e.camera_distancia = c.ZOOM_PADRAO
            e.camera_fov = c.FOV_PADRAO
            e.corpo_foco = None

        case b"f":
            if e.corpo_selecionado is not None and e.corpo_selecionado is not e.corpo_foco:
                e.corpo_foco = e.corpo_selecionado
            else:
                e.corpo_foco = None

        case b"g":
            e.mostrar_grade = not e.mostrar_grade

        case b"G":
            if e.gridmode_atual == GridMode.SIMPLE:
                e.gridmode_atual = GridMode.QUADRANT
            elif e.gridmode_atual == GridMode.QUADRANT:
                e.gridmode_atual = GridMode.CIRCULAR
            else:
                e.gridmode_atual = GridMode.SIMPLE
            print(e.gridmode_atual)

        case b"e":
            e.mostrar_eixos = not e.mostrar_eixos

        case b"h":
            e.mostrar_guia = not e.mostrar_guia

        case b"t":
            e.mostrar_trajetoria = not e.mostrar_trajetoria

        case b"s":
            if e.sizemode_atual == SizeMode.REAL:
                e.sizemode_atual = SizeMode.VISUAL
            elif e.sizemode_atual == SizeMode.VISUAL:
                e.sizemode_atual = SizeMode.REAL
            else:
                raise ValueError(f"Modo de tamanho desconhecido: {e.sizemode_atual}")
            print(e.sizemode_atual)

        case b"n":
            if e.namemode_atual == NameMode.MAJOR:
                e.namemode_atual = NameMode.ALL
            elif e.namemode_atual == NameMode.ALL:
                e.namemode_atual = NameMode.NEAR
            elif e.namemode_atual == NameMode.NEAR:
                e.namemode_atual = NameMode.NONE
            else:
                e.namemode_atual = NameMode.MAJOR
            print(e.namemode_atual)

        case b"z":
            e.mostrar_atracao = not e.mostrar_atracao

        case b"x":
            e.mostrar_velocidade = not e.mostrar_velocidade

        case b"c":
            e.mostrar_vetores = not e.mostrar_vetores

        case b"d":
            e.cor_bg, e.cor_fg = e.cor_fg, e.cor_bg
            gl.glClearColor(*e.cor_bg, 1.0)

        case b"i":
            e.mostrar_interface = not e.mostrar_interface

        case b"\t":  # tab
            if e.corpo_selecionado is None:
                e.corpo_selecionado = e.sistema.corpos[0] if e.sistema.corpos else None
            else:
                idx = e.sistema.corpos.index(e.corpo_selecionado)
                idx = (idx + 1) % len(e.sistema.corpos)
                e.corpo_selecionado = e.sistema.corpos[idx]

        case _:
            print(f"Tecla não mapeada: {key}")

    atualizar_tela()


def mouse(button: int, state: int, x: int, y: int) -> None:
    if button == glut.GLUT_LEFT_BUTTON:
        if state == glut.GLUT_DOWN:
            e.mouse_pressionado = True
            e.mouse_anterior = PointInt(x, y)
            e.mouse_inicio = PointInt(x, y)
            e.mouse_arrastado = False
        elif state == glut.GLUT_UP:
            e.mouse_pressionado = False
            if not e.mouse_arrastado:
                selecionar_orbital(x, y)
            e.mouse_arrastado = False

    if button == glut.GLUT_RIGHT_BUTTON and state == glut.GLUT_DOWN:
        pos = a.tela_para_mundo(x, y)
        if pos is not None:
            if e.regua_ponto is None:
                e.regua_ponto = pos
            elif a.distancia_3d(e.regua_ponto, pos) < 0.001:
                e.reguas = []
                e.regua_ponto = None
            else:
                e.reguas.append(Regua(p1=e.regua_ponto, p2=pos))
                e.regua_ponto = None


def mouse_move(x: int, y: int) -> None:
    if not e.mouse_pressionado:
        return

    if not e.mouse_arrastado:
        # só vira arrasto depois de se afastar LIMIAR_ARRASTO pixels de onde o botão foi pressionado
        dx_inicio = x - e.mouse_inicio.x
        dy_inicio = y - e.mouse_inicio.y
        if dx_inicio * dx_inicio + dy_inicio * dy_inicio > c.LIMIAR_ARRASTO * c.LIMIAR_ARRASTO:
            e.mouse_arrastado = True

    if e.mouse_arrastado:
        dx = x - e.mouse_anterior.x
        dy = y - e.mouse_anterior.y
        e.camera_azimute -= dx * c.MOUSE_SENSIBILIDADE
        e.camera_elevacao += dy * c.MOUSE_SENSIBILIDADE
        # Evita que a câmera ultrapasse os polos
        e.camera_elevacao = max(-89.9999999, min(89.9999999, e.camera_elevacao))
        atualizar_tela()

    e.mouse_anterior = PointInt(x, y)


def mouse_passive(x: int, y: int) -> None:
    e.mouse_anterior = PointInt(x, y)


def mouse_wheel(button: int, dir: int, x: int, y: int) -> None:
    mod = glut.glutGetModifiers()

    if mod & glut.GLUT_ACTIVE_SHIFT:
        if dir > 0:
            e.camera_fov -= c.FOV_PASSO
        else:
            e.camera_fov += c.FOV_PASSO
        e.camera_fov = a.clamp(e.camera_fov, c.FOV_MIN, c.FOV_MAX)

    else:
        if dir > 0:
            e.camera_distancia *= c.ZOOM_FATOR
        else:
            e.camera_distancia /= c.ZOOM_FATOR
        e.camera_distancia = a.clamp(e.camera_distancia, c.ZOOM_MIN, c.ZOOM_MAX)

    atualizar_tela()


# ======================================================== #
#                           MAIN                           #
# ======================================================== #


def main() -> None:
    """Função principal do programa."""
    if inicializar_janela() < 1:
        raise RuntimeError("Erro ao criar a janela do OpenGL.")

    registrar_callbacks()
    for corpo in criar_corpos():
        e.sistema.adicionar_corpo(corpo)
    e.sistema.referencial_baricentrico()  # centro de massa na origem e momento total zero (o Sol não fica parado)
    glut.glutMainLoop()


if __name__ == "__main__":
    main()
