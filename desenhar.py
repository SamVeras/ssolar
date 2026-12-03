import logging
import math

import OpenGL.GL as gl
import OpenGL.GLU as glu
import OpenGL.GLUT as glut

import auxiliares as a
import constantes as c
import estado as e
from classes import (
    AxisMode,
    Color,
    GridMode,
    GuideMode,
    NameMode,
    Point2D,
    Point3D,
    Regua,
    SizeMode,
    VectorMode,
    ViewMode,
)
from nbody import Orbital

FONTE_2D = glut.GLUT_BITMAP_HELVETICA_12  # pyright: ignore
FONTE_3D = glut.GLUT_STROKE_ROMAN  # pyright: ignore

log = logging.getLogger(__name__)


def desenhar_interface() -> None:
    """Desenha a interface na tela."""
    if not e.mostrar_interface:
        return

    # calcular as posições 2d antes de mexer nas matrizes
    posicoes = [(corpo, a.mundo_para_tela(corpo.pos)) for corpo in e.sistema.corpos]

    largura = glut.glutGet(glut.GLUT_WINDOW_WIDTH)
    altura = glut.glutGet(glut.GLUT_WINDOW_HEIGHT)

    gl.glMatrixMode(gl.GL_PROJECTION)
    gl.glPushMatrix()
    gl.glLoadIdentity()
    glu.gluOrtho2D(0, largura, 0, altura)

    gl.glMatrixMode(gl.GL_MODELVIEW)
    gl.glPushMatrix()
    gl.glLoadIdentity()

    gl.glDisable(gl.GL_DEPTH_TEST)  # não queremos que a interface seja afetada pela profundidade

    # ==================================================== #

    desenhar_texto(
        f"{c.WIN_TITLE.decode()}, DT={a.anos_para_tempo(e.ultimo_dt)[0]} ({e.ultimo_dt:.3e})",
        20,
        altura - 30,
        cor=e.cor_fg,
    )
    desenhar_texto(f"FPS: {e.fps:.2f}", 20, altura - 50, cor=e.cor_fg)
    desenhar_texto(f"Número de corpos: {len(e.sistema.corpos)}", 20, altura - 70, cor=e.cor_fg)
    nome_velocidade = c.VELOCIDADES[e.velocidade_tecla][0]
    aviso_cpu = " (CPU limitada)" if e.limitado_cpu else ""
    desenhar_texto(f"Velocidade: {nome_velocidade}{aviso_cpu}", 20, altura - 90, cor=e.cor_fg)
    t, d = a.anos_para_tempo(e.sistema.tempo)
    desenhar_texto(f"Data: {d}", 20, altura - 110, cor=e.cor_fg)
    desenhar_texto(f"Tempo simulado: {t}", 20, altura - 130, cor=e.cor_fg)

    if e.pausado:
        desenhar_texto("PAUSADO", largura - 80, altura - 30, cor=e.cor_fg)

    if e.corpo_foco is not None:
        desenhar_texto(f"Foco: {e.corpo_foco.nome}", 20, altura - 130, cor=e.cor_fg)

    if e.corpo_selecionado:
        mostrar_informacoes(e.corpo_selecionado)
    for corpo, pos in posicoes:
        if pos is not None:
            desenhar_nome(corpo, pos)

    # ==================================================== #

    gl.glEnable(gl.GL_DEPTH_TEST)

    # Restaurar matrizes 3D
    gl.glPopMatrix()
    gl.glMatrixMode(gl.GL_PROJECTION)
    gl.glPopMatrix()
    gl.glMatrixMode(gl.GL_MODELVIEW)


def desenhar_texto(texto: str, x: float, y: float, z: float = 0.0, cor: Color | None = None) -> None:
    if cor is not None:
        gl.glColor3f(*cor)

    gl.glRasterPos3f(x, y, z)
    glut.glutBitmapString(FONTE_2D, texto.encode("latin-1", errors="replace"))


def mostrar_informacoes(orbital: Orbital) -> None:
    """Mostra informações sobre o corpo orbital na tela."""

    x, y, z = orbital.pos
    vx, vy, vz = orbital.vel

    desenhar_texto(f"Posição: ({x:.2f}, {y:.2f}, {z:.2f})", 20, 20, cor=e.cor_fg)
    desenhar_texto(
        f"Velocidade: {a.magnitude(orbital.vel):.3f} UA/ano ({vx:.2f}, {vy:.2f}, {vz:.2f})", 20, 40, cor=e.cor_fg
    )
    desenhar_texto(f"Massa: {orbital.massa:.3e} MSol", 20, 60, cor=e.cor_fg)
    desenhar_texto(f"Densidade: {orbital.densidade:.3f} kg/m³", 20, 80, cor=e.cor_fg)
    desenhar_texto(f"Raio: {orbital.raio:.3e} UA", 20, 100, cor=e.cor_fg)
    desenhar_texto(f"Corpo: {orbital.nome}", 20, 120, cor=e.cor_fg)


def desenhar_caixa(tamanho: float = 100) -> None:
    """Desenha uma caixa 3D no espaço para referência visual."""
    gl.glColor4f(1.0, 1.0, 1.0, 0.1)  # cor branca com transparência
    gl.glBegin(gl.GL_LINES)

    # Linhas da caixa
    for x in (-tamanho, tamanho):
        for y in (-tamanho, tamanho):
            gl.glVertex3f(x, y, -tamanho)
            gl.glVertex3f(x, y, tamanho)
            gl.glVertex3f(x, -tamanho, y)
            gl.glVertex3f(x, tamanho, y)
            gl.glVertex3f(-tamanho, x, y)
            gl.glVertex3f(tamanho, x, y)

    gl.glEnd()


def desenhar_regua(regua: Regua) -> None:
    gl.glEnable(gl.GL_LINE_STIPPLE)
    gl.glLineStipple(1, 0x00AA)

    gl.glBegin(gl.GL_LINES)
    gl.glColor4f(*c.REGUA_COR, 1.0)
    gl.glVertex3f(regua.p1.x, regua.p1.y, regua.p1.z)
    gl.glVertex3f(regua.p2.x, regua.p2.y, regua.p2.z)
    gl.glEnd()

    gl.glDisable(gl.GL_LINE_STIPPLE)

    gl.glBegin(gl.GL_LINES)
    gl.glVertex3f(regua.p1.x, regua.p1.y, regua.p1.z - 0.01)
    gl.glVertex3f(regua.p1.x, regua.p1.y, regua.p1.z + 0.01)
    gl.glVertex3f(regua.p2.x, regua.p2.y, regua.p2.z - 0.01)
    gl.glVertex3f(regua.p2.x, regua.p2.y, regua.p2.z + 0.01)
    gl.glEnd()

    desenhar_texto(f"{regua.comprimento:.5f} UA", *(regua.p1 + regua.p2) * 0.5, cor=c.REGUA_COR)


def desenhar_eixos(comprimento: float = 1000.0) -> None:
    """Desenha os eixos X, Y e Z na tela."""
    if e.axismode_atual == AxisMode.NONE:
        return

    ### Parte positiva dos eixos
    gl.glBegin(gl.GL_LINES)
    # Eixo X (vermelho)
    gl.glColor4f(*c.EIXO_X_COR, 1.0)
    gl.glVertex3f(comprimento, 0, 0)
    gl.glVertex3f(0, 0, 0)

    # Eixos Y (verde)
    gl.glColor4f(*c.EIXO_Y_COR, 1.0)
    gl.glVertex3f(0, comprimento, 0)
    gl.glVertex3f(0, 0, 0)

    if e.axismode_atual == AxisMode.XYZ:
        # Eixo Z (azul)
        gl.glColor4f(*c.EIXO_Z_COR, 1.0)
        gl.glVertex3f(0, 0, comprimento)
        gl.glVertex3f(0, 0, 0)

    gl.glEnd()

    gl.glEnable(gl.GL_LINE_STIPPLE)
    gl.glLineStipple(1, 0x0101)
    ### Parte negativa dos eixos
    gl.glBegin(gl.GL_LINES)
    # Eixo X (vermelho)
    gl.glColor4f(*c.EIXO_X_COR, 1.0)
    gl.glVertex3f(0, 0, 0)
    gl.glVertex3f(-comprimento, 0, 0)

    # Eixos Y (verde)
    gl.glColor4f(*c.EIXO_Y_COR, 1.0)
    gl.glVertex3f(0, 0, 0)
    gl.glVertex3f(0, -comprimento, 0)

    if e.axismode_atual == AxisMode.XYZ:
        # Eixo Z (azul)
        gl.glColor4f(*c.EIXO_Z_COR, 1.0)
        gl.glVertex3f(0, 0, 0)
        gl.glVertex3f(0, 0, -comprimento)

    gl.glEnd()
    gl.glDisable(gl.GL_LINE_STIPPLE)


def desenhar_grade(tamanho: float = 1000.0, passo: float = 50.0, cor: Color | None = None) -> None:
    """Desenha uma grade no plano XY."""
    if e.gridmode_atual == GridMode.QUADRANT:
        desenhar_grade_quadrante(tamanho, passo, cor)
    elif e.gridmode_atual == GridMode.CIRCULAR:
        desenhar_grade_circular(tamanho, passo, cor)
    elif e.gridmode_atual == GridMode.SIMPLE:
        desenhar_grade_simples(tamanho, cor)
    elif e.gridmode_atual == GridMode.NONE:
        return
    else:
        raise ValueError(f"Modo de grade desconhecido: {e.gridmode_atual}")


def desenhar_grade_simples(tamanho: float = 1000.0, cor: Color | None = None) -> None:
    """Desenha uma grade simples no plano XY."""
    if cor is None:
        cor = Color(1.0, 1.0, 1.0)

    gl.glColor4f(*cor, 0.1)

    gl.glBegin(gl.GL_LINES)

    if e.axismode_atual == AxisMode.NONE:
        # Eixo X
        gl.glVertex3f(-tamanho, 0.0, 0.0)
        gl.glVertex3f(tamanho, 0.0, 0.0)

        # Eixo Y
        gl.glVertex3f(0.0, -tamanho, 0.0)
        gl.glVertex3f(0.0, tamanho, 0.0)

    # Limites
    gl.glVertex3f(-tamanho, -tamanho, 0.0)
    gl.glVertex3f(tamanho, -tamanho, 0.0)

    gl.glVertex3f(tamanho, tamanho, 0.0)
    gl.glVertex3f(-tamanho, tamanho, 0.0)

    gl.glVertex3f(-tamanho, -tamanho, 0.0)
    gl.glVertex3f(-tamanho, tamanho, 0.0)

    gl.glVertex3f(tamanho, -tamanho, 0.0)
    gl.glVertex3f(tamanho, tamanho, 0.0)

    gl.glEnd()


def desenhar_grade_circular(
    tamanho: float = 1000.0,
    passo: float = 50.0,
    cor: Color | None = None,
    segmentos: int = 64,
) -> None:
    """Desenha grade circular no plano XY."""
    if cor is None:
        cor = Color(1.0, 1.0, 1.0)

    gl.glColor4f(*cor, 0.1)

    gl.glBegin(gl.GL_LINE_LOOP)

    for raio in range(1, int(tamanho // passo) + 1):
        r = raio * passo

        for i in range(segmentos):
            angulo = 2 * math.pi * i / segmentos
            x = r * math.cos(angulo)
            y = r * math.sin(angulo)
            gl.glVertex3f(x, y, 0.0)

        gl.glEnd()
        gl.glBegin(gl.GL_LINE_LOOP)

    gl.glEnd()

    if e.axismode_atual != AxisMode.NONE:
        return

    # Divisão em quadrantes
    gl.glBegin(gl.GL_LINES)

    for angulo in range(0, 360, 90):
        rad = math.radians(angulo)

        x = tamanho * math.cos(rad)
        y = tamanho * math.sin(rad)

        gl.glVertex3f(-x, -y, 0.0)
        gl.glVertex3f(x, y, 0.0)

    gl.glEnd()


def desenhar_grade_quadrante(tamanho: float = 1000.0, passo: float = 50.0, cor: Color | None = None) -> None:
    """Desenha uma grade no plano XY."""
    if cor is None:
        cor = Color(1.0, 1.0, 1.0)

    gl.glColor4f(*cor, 0.1)

    gl.glBegin(gl.GL_LINES)

    x = -tamanho
    while x <= tamanho:
        if x == 0 and e.axismode_atual != AxisMode.NONE:
            x += passo
            continue

        gl.glVertex3f(x, -tamanho, 0.0)
        gl.glVertex3f(x, tamanho, 0.0)
        x += passo

    y = -tamanho
    while y <= tamanho:
        if y == 0 and e.axismode_atual != AxisMode.NONE:
            y += passo
            continue

        gl.glVertex3f(-tamanho, y, 0.0)
        gl.glVertex3f(tamanho, y, 0.0)
        y += passo
    gl.glEnd()


def desenhar_guia(orbital: Orbital) -> None:
    """Desenha a projeção do corpo no plano XY e suas guias até os eixos."""
    if e.guidemode_atual == GuideMode.NONE:
        return

    x, y, z = orbital.pos

    gl.glEnable(gl.GL_LINE_STIPPLE)

    if e.guidemode_atual == GuideMode.XYZ or e.guidemode_atual == GuideMode.Z:
        # Linha vertical do corpo até o plano XY
        gl.glLineStipple(1, 0x3333)
        gl.glColor4f(*c.EIXO_Z_COR, 0.7)
        gl.glBegin(gl.GL_LINES)
        gl.glVertex3f(x, y, z)
        gl.glVertex3f(x, y, 0.0)
        gl.glEnd()

    if e.guidemode_atual == GuideMode.XYZ or e.guidemode_atual == GuideMode.XY:
        # Linhas no plano XY até os eixos X e Y
        gl.glLineStipple(1, 0x0F0F)
        gl.glBegin(gl.GL_LINES)

        # até o eixo X (ou seja, y = 0)
        gl.glColor4f(*c.EIXO_Y_COR, 0.5)
        gl.glVertex3f(x, y, 0.0)
        gl.glVertex3f(x, 0.0, 0.0)

        # até o eixo Y (ou seja, x = 0)
        gl.glColor4f(*c.EIXO_X_COR, 0.5)
        gl.glVertex3f(x, y, 0.0)
        gl.glVertex3f(0.0, y, 0.0)

        gl.glEnd()

    gl.glDisable(gl.GL_LINE_STIPPLE)


def desenhar_trajetoria(orbital: Orbital) -> None:
    """Desenha a trajetória do corpo orbital."""
    if not e.mostrar_trajetoria:
        return

    if len(orbital.trajetoria) < 2:
        return

    # gl.glEnable(gl.GL_LINE_STIPPLE)
    # gl.glLineStipple(2, 0xAAAA)
    # gl.glColor4f(*orbital.cor, 1.0)
    gl.glBegin(gl.GL_LINE_STRIP)

    for i, ponto in enumerate(orbital.trajetoria):
        alpha = min(
            c.TRAJETORIA_ALPHA, i / len(orbital.trajetoria)
        )  # 0.1 = 10% do comprimento da trajetória é gradiente
        gl.glColor4f(*orbital.cor, alpha)  # Gradiente
        gl.glVertex3f(*ponto)

    # o último ponto guardado pode estar atrás do corpo; fecha a linha na posição atual
    gl.glColor4f(*orbital.cor, c.TRAJETORIA_ALPHA)
    gl.glVertex3f(*orbital.pos)

    gl.glEnd()
    # gl.glDisable(gl.GL_LINE_STIPPLE)


def desenhar_trajetoria_alt(orbital: Orbital) -> None:
    """Desenha a trajetória do corpo orbital com uma cor alternativa."""
    if not e.mostrar_trajetoria:
        return

    if len(orbital.trajetoria) < 2:
        return

    # mostrar pontos da trajetória ao invés de linhas

    gl.glBegin(gl.GL_POINTS)

    for i, ponto in enumerate(orbital.trajetoria):
        alpha = min(1.0, i / len(orbital.trajetoria))  # 0.1 = 10% do comprimento da trajetória é gradiente
        gl.glColor4f(*orbital.cor, alpha)  # Gradiente
        gl.glVertex3f(*ponto)

    gl.glEnd()


def desenhar_vetor(pos: Point3D, vetor: Point3D, cor: Color | None = None, comprimento: float = 0.0) -> None:
    """Desenha um vetor a partir de uma posição inicial."""
    if cor is None:
        cor = Color.rand()

    # Se o comprimento for zero ou menor, nós mostramos o vetor com seu comprimento original.
    if comprimento > 0.0:
        vetor = a.normalizar(vetor) * comprimento

    gl.glColor4f(*cor, 1.0)
    gl.glBegin(gl.GL_LINES)
    gl.glVertex3f(*pos)
    gl.glVertex3f(*(pos + vetor))
    gl.glEnd()


def desenhar_nome(orbital: Orbital, pos: Point2D | None) -> None:
    """Desenha o nome do corpo orbital na tela."""
    if e.namemode_atual == NameMode.NONE:
        return

    if pos is None:
        return  # ponto fora da tela

    mouse_dist = a.distancia_2d(pos, Point2D(e.mouse_anterior.x, e.mouse_anterior.y))
    if e.namemode_atual == NameMode.NEAR and mouse_dist >= c.DISTANCIA_MOUSE_NOMES:
        return

    if e.namemode_atual == NameMode.MAJOR and orbital.lua and e.camera_distancia > c.DISTANCIA_NOME_LUAS:
        return

    texto = orbital.nome.encode("latin-1", errors="replace")
    largura = sum(glut.glutBitmapWidth(FONTE_2D, ch) for ch in texto)
    offset = 20  # Ajuste para posicionar o texto acima
    altura = glut.glutGet(glut.GLUT_WINDOW_HEIGHT)

    gl.glColor3f(*e.cor_fg)
    gl.glRasterPos2f(pos.x, altura - pos.y)
    gl.glBitmap(0, 0, 0, 0, -largura / 2, offset, None)  # centralizar
    glut.glutBitmapString(FONTE_2D, texto)


def desenhar_velocidade(orbital: Orbital) -> None:
    """Desenha o vetor de velocidade do corpo orbital."""
    desenhar_vetor(orbital.pos, orbital.vel * c.VETORES_ESCALA, cor=c.VEL_COR)


def desenhar_atracao(orbital: Orbital) -> None:
    """Desenha o vetor de atração do corpo orbital."""
    desenhar_vetor(orbital.pos, orbital.ultima_forca * c.VETORES_ESCALA, cor=c.ATRACAO_COR)


def desenhar_vetores(orbital: Orbital) -> None:
    """Desenha os vetores de velocidade, aceleração e atração do corpo orbital."""
    if e.vectormode_atual == VectorMode.NONE:
        return
    if e.vectormode_atual == VectorMode.VELOCITY or e.vectormode_atual == VectorMode.BOTH:
        desenhar_velocidade(orbital)
    if e.vectormode_atual == VectorMode.ATTRACTION or e.vectormode_atual == VectorMode.BOTH:
        desenhar_atracao(orbital)


def raio_desenho(orbital: Orbital) -> float:
    altura = glut.glutGet(glut.GLUT_WINDOW_HEIGHT)
    raio_min = c.RAIO_MIN_PIXELS_LUA if orbital.lua else c.RAIO_MIN_PIXELS
    minimo = raio_min * a.unidades_por_pixel(altura, e.camera_distancia, e.camera_fov) / c.ESCALA_ESPACIAL
    return max(orbital.raio, minimo)  # nunca desenhar menor que o mínimo


def desenhar_orbital(orbital: Orbital) -> None:
    """Desenha um corpo orbital na tela."""

    if e.sizemode_atual == SizeMode.REAL:
        raio = orbital.raio
    elif e.sizemode_atual == SizeMode.VISUAL:
        raio = raio_desenho(orbital)
    else:
        raise ValueError(f"Modo de tamanho desconhecido: {e.sizemode_atual}")

    gl.glPushMatrix()
    gl.glTranslatef(*orbital.pos)
    gl.glColor3f(*orbital.cor)

    match e.viewmode_atual:
        case ViewMode.WIRE:
            glut.glutWireSphere(raio, 24, 16)
        case ViewMode.SOLID:
            glut.glutSolidSphere(raio, 24, 16)
        case ViewMode.SOLID_WIRE:
            gl.glColor3f(*c.WIN_BG_COLOR)  # preto fica melhor em light e dark
            glut.glutWireSphere(raio, 24, 16)
            gl.glColor3f(*orbital.cor)
            glut.glutSolidSphere(raio * 0.95, 24, 16)

    gl.glPopMatrix()
