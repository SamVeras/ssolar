import os
os.environ["PYOPENGL_PLATFORM"] = "x11"

import logging
import math
import time

import OpenGL.GL as gl
import OpenGL.GLU as glu
import OpenGL.GLUT as glut

import auxiliares as a
import constantes as c
import desenhar as d
import estado as e
import fisica as f
from classes import (
    AxisMode,
    GridMode,
    GuideMode,
    NameMode,
    Point2D,
    Point3D,
    PointInt,
    ProjectionMode,
    Regua,
    SizeMode,
    VectorMode,
    ViewMode,
)
from nbody import Orbital
from sistema_solar_jpl import criar_corpos

log = logging.getLogger(__name__)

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

    if gl.glGetString(gl.GL_VERSION) is not None:
        log.info(f"OpenGL versão: {gl.glGetString(gl.GL_VERSION)}")

    log.info(f"Janela criada: {c.WIN_TITLE.decode()} ({c.WIN_WIDTH}x{c.WIN_HEIGHT})")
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
    glut.glutSpecialFunc(special_keyboard)
    log.info("Callbacks registrados com sucesso.")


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

    if e.corpo_selecionado is None and selecionado is not None:
        log.info(f"Corpo selecionado: {selecionado.nome}")

    if e.corpo_selecionado is not None and selecionado is None:
        log.info("Corpo deselecionado.")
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

        dt = min(f.DT, velocidade * c.TIMER / 1000 / c.PASSOS_POR_TICK, e.dt_maximo)  # anos simulados por tick
        e.ultimo_dt = dt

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

    if e.mostrar_caixa:
        d.desenhar_caixa(c.TAMANHO_GRADE_EIXOS)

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


AJUDA: list[str] = [
    "Teclas de atalho:",
    "Esc / Q       Sair da aplicação",
    "P             Alternar projeção",
    "V             Alternar modo de visualização",
    "Espaço        Pausar / despausar simulação",
    "Números       Alterar velocidade da simulação",
    "R             Resetar câmera, zoom e FOV",
    "F             Alternar foco no corpo selecionado",
    "G             Alternar modo de grade",
    "E             Alternar modo de eixos",
    "H             Alternar modo de guias",
    "T             Mostrar / ocultar trajetórias",
    "S             Alternar modo de tamanho",
    "N             Alternar modo de nomes",
    "Z             Alternar modo de vetores",
    "B             Mostrar / ocultar caixa delimitadora",
    "D             Alternar cores de fundo e primeiro plano",
    "I             Mostrar / ocultar interface",
    "Tab           Selecionar próximo corpo",
    "F1            Exibir esta ajuda",
]


def keyboard(key: bytes, x: int, y: int) -> None:
    match key:
        case b"\x1b" | b"q":  # esc
            glut.glutLeaveMainLoop()
            log.info("Saindo da aplicação.")

        case b"p":
            # Muda entre projeçç~ao ortográfica e perspectiva
            e.projecao_atual = ProjectionMode(e.projecao_atual.value % len(ProjectionMode) + 1)
            log.info(f"Projeção mudada: {e.projecao_atual.name}")

        case b"v":
            # Muda modo de visualização de sólidos
            e.viewmode_atual = ViewMode(e.viewmode_atual.value % len(ViewMode) + 1)
            log.info(f"Modo de visualização mudado: {e.viewmode_atual.name}")

        case b" ":
            e.pausado = not e.pausado
            log.info(f"Simulação {'pausada' if e.pausado else 'despausada'}.")

        case _ if key in c.VELOCIDADES:
            e.velocidade_tecla = key
            log.info(f"Velocidade mudada: {c.VELOCIDADES[key][0]}")

        case b"r":
            e.camera_azimute = c.AZIMUTE_PADRAO
            e.camera_elevacao = c.ELEVACAO_PADRAO
            e.camera_distancia = c.ZOOM_PADRAO
            e.camera_fov = c.FOV_PADRAO
            e.corpo_foco = None
            log.info("Câmera, zoom e FOV resetados.")

        case b"f":
            if e.corpo_selecionado is not None and e.corpo_selecionado is not e.corpo_foco:
                e.corpo_foco = e.corpo_selecionado
                log.info(f"Corpo de foco mudado: {e.corpo_foco.nome}")
            else:
                e.corpo_foco = None
                log.info("Corpo de foco removido.")

        case b"g":
            e.gridmode_atual = GridMode(e.gridmode_atual.value % len(GridMode) + 1)
            log.info(f"Modo de grade mudado: {e.gridmode_atual.name}")

        case b"e":
            e.axismode_atual = AxisMode(e.axismode_atual.value % len(AxisMode) + 1)
            log.info(f"Modo de eixo mudado: {e.axismode_atual.name}")

        case b"h":
            e.guidemode_atual = GuideMode(e.guidemode_atual.value % len(GuideMode) + 1)
            log.info(f"Modo de guia mudado: {e.guidemode_atual.name}")

        case b"t":
            e.mostrar_trajetoria = not e.mostrar_trajetoria
            log.info(f"Trajetórias {'mostradas' if e.mostrar_trajetoria else 'ocultadas'}.")

        case b"s":
            e.sizemode_atual = SizeMode(e.sizemode_atual.value % len(SizeMode) + 1)
            log.info(f"Modo de tamanho mudado: {e.sizemode_atual.name}")

        case b"n":
            e.namemode_atual = NameMode(e.namemode_atual.value % len(NameMode) + 1)
            log.info(f"Modo de nome mudado: {e.namemode_atual.name}")

        case b"z":
            e.vectormode_atual = VectorMode(e.vectormode_atual.value % len(VectorMode) + 1)
            log.info(f"Modo de vetores mudado: {e.vectormode_atual.name}")

        case b"b":
            e.mostrar_caixa = not e.mostrar_caixa
            log.info(f"Caixa delimitadora {'mostrada' if e.mostrar_caixa else 'ocultada'}.")

        case b"d":
            e.cor_bg, e.cor_fg = e.cor_fg, e.cor_bg
            gl.glClearColor(*e.cor_bg, 1.0)

        case b"i":
            e.mostrar_interface = not e.mostrar_interface
            log.info(f"Interface {'mostrada' if e.mostrar_interface else 'ocultada'}.")

        case b"\t":  # tab
            if e.corpo_selecionado is None:
                e.corpo_selecionado = e.sistema.corpos[0] if e.sistema.corpos else None
            else:
                idx = e.sistema.corpos.index(e.corpo_selecionado)
                idx = (idx + 1) % len(e.sistema.corpos)
                e.corpo_selecionado = e.sistema.corpos[idx]

            if e.corpo_selecionado is None:
                log.warning("Nenhum corpo selecionado com Tab. Nenhum corpo no sistema?")
                return

            log.info(f"Corpo selecionado: {e.corpo_selecionado.nome}")

        case _:
            log.warning(f"Tecla não mapeada: {key}")

    atualizar_tela()


def special_keyboard(key: int, x: int, y: int) -> None:
    match key:
        case glut.GLUT_KEY_F1:
            for i, linha in enumerate(AJUDA):
                log.info(linha)

        case _:
            log.warning(f"Tecla especial não mapeada: {key}")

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
                log.info(f"Primeiro ponto da régua definido em {pos}.")
            elif a.distancia_3d(e.regua_ponto, pos) < 0.001:
                e.reguas = []
                e.regua_ponto = None
                log.info("Réguas removidas.")
            else:
                e.reguas.append(Regua(p1=e.regua_ponto, p2=pos))
                e.regua_ponto = None
                log.info(
                    f"Régua adicionada: {e.reguas[-1].p1} -> {e.reguas[-1].p2} ({e.reguas[-1].comprimento:.3f} UA)."
                )
                if len(e.reguas) > c.MAX_REGUAS:
                    e.reguas.pop(0)
                    log.info(f"Máximo de {c.MAX_REGUAS} réguas atingido. Removendo a mais antiga.")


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
    logging.basicConfig(
        level=logging.DEBUG,
        format="%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    if inicializar_janela() < 1:
        log.error("Falha ao criar a janela OpenGL.")
        raise RuntimeError("Erro ao criar a janela do OpenGL.")

    registrar_callbacks()
    for corpo in criar_corpos():
        e.sistema.adicionar_corpo(corpo)

    n_corpos = len(e.sistema.corpos)
    log.info(f"Simulação iniciada com {n_corpos} corpos.")
    # e.sistema.referencial_baricentrico()  # centro de massa na origem e momento total zero (o Sol não fica parado)
    glut.glutMainLoop()


if __name__ == "__main__":
    main()
