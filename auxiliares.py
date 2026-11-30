import math

import OpenGL.GL as gl
import OpenGL.GLU as glu

from classes import Point2D, Point3D

# ======================================================== #
#                    FUNÇÕES AUXILIARES                    #
# ======================================================== #

# TODO funções que convertem valores reais em unidades astronômicas (e vice-versa) para auxiliar na criação de corpos e visualização de dados


def unidades_por_pixel(altura: int, distancia_tela: float, fov: float) -> float:
    """Unidades da cena que cabem em um pixel, na distância da tela (em unidades da cena)."""
    return 2 * distancia_tela * math.tan(math.radians(fov) / 2) / max(1, altura)


def distancia_mouse_ponto3d(ponto: Point3D, mouse_x: int, mouse_y: int) -> float:
    """Calcula a distância entre um ponto 3D e a posição do mouse na tela."""
    ponto_tela = mundo_para_tela(ponto)
    if ponto_tela is None:
        return float("inf")  # ponto fora da tela

    dx = ponto_tela.x - mouse_x
    dy = ponto_tela.y - mouse_y
    return math.sqrt(dx * dx + dy * dy)


def mundo_para_tela(pos: Point3D) -> Point2D | None:
    """Converte coordenadas do mundo 3D para coordenadas da tela 2D."""
    mm = gl.glGetDoublev(gl.GL_MODELVIEW_MATRIX)
    pm = gl.glGetDoublev(gl.GL_PROJECTION_MATRIX)
    vp = gl.glGetIntegerv(gl.GL_VIEWPORT)

    x, y, z = glu.gluProject(*pos, mm, pm, vp)

    if z < 0 or z > 1:
        return None  # fora do plano de visão

    return Point2D(x, vp[3] - y)  # inverte o eixo Y para coordenadas de tela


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
