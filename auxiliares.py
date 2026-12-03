import math

import OpenGL.GL as gl
import OpenGL.GLU as glu

from classes import Point2D, Point3D

# ======================================================== #
#                    FUNÇÕES AUXILIARES                    #
# ======================================================== #


def anos_para_tempo(anos: float, data: tuple[int, int, int] = (1, 12, 2026)) -> tuple[str, str]:
    """Converte anos em uma string de tempo legível (anos, dias, horas, minutos, segundos, ms)."""
    total: int = round(anos * 31_557_600 * 1000)  # em milissegundos
    a, total = divmod(total, 31_557_600_000)
    d, total = divmod(total, 86_400_000)
    h, total = divmod(total, 3_600_000)
    m, total = divmod(total, 60_000)
    s, ms = divmod(total, 1000)

    strings: list[str] = [
        f"{a}a" if a else "",
        f"{d}d" if d else "",
        f"{h}h" if h else "",
        f"{m}m" if m else "",
        f"{s}s" if s else "",
        f"{ms}ms" if ms else "",
    ]

    dia = data[0] + d
    mes = data[1] + a // 12
    ano = data[2] + a

    return " ".join([p for p in strings if p]) or "0ms", f"{dia:02d}/{mes:02d}/{ano:04d} {h:02d}:{m:02d}:{s:02d}"


def unidades_por_pixel(altura: int, distancia_tela: float, fov: float) -> float:
    """Unidades da cena que cabem em um pixel, na distância da tela (em unidades da cena)."""
    return 2 * distancia_tela * math.tan(math.radians(fov) / 2) / max(1, altura)


def mundo_para_tela(pos: Point3D) -> Point2D | None:
    """Converte coordenadas do mundo 3D para coordenadas da tela 2D."""
    mm = gl.glGetDoublev(gl.GL_MODELVIEW_MATRIX)
    pm = gl.glGetDoublev(gl.GL_PROJECTION_MATRIX)
    vp = gl.glGetIntegerv(gl.GL_VIEWPORT)

    x, y, z = glu.gluProject(*pos, mm, pm, vp)

    if z < 0 or z > 1:
        return None  # fora do plano de visão

    return Point2D(x, vp[3] - y)  # inverte o eixo Y para coordenadas de tela


def tela_para_mundo(x: int, y: int) -> Point3D | None:
    """Converte coordenadas da tela 2D para coordenadas do mundo 3D no plano XY (z=0)."""
    mm = gl.glGetDoublev(gl.GL_MODELVIEW_MATRIX)
    pm = gl.glGetDoublev(gl.GL_PROJECTION_MATRIX)
    vp = gl.glGetIntegerv(gl.GL_VIEWPORT)

    y = vp[3] - y  # inverte o eixo Y para coordenadas OpenGL

    perto = glu.gluUnProject(x, y, 0.0, mm, pm, vp)  # desprojetar 2 pontos para formar um raio
    longe = glu.gluUnProject(x, y, 1.0, mm, pm, vp)

    # direção do raio
    dx = longe[0] - perto[0]
    dy = longe[1] - perto[1]
    dz = longe[2] - perto[2]

    if dz == 0:
        return None  # o raio é paralelo ao plano XY, não podemos determinar uma posição única

    t = -perto[2] / dz  # encontrar o ponto onde z = 0 (intersecção plano XY)

    if t < 0:
        return None  # o ponto de intersecção está atrás da câmera

    return Point3D(perto[0] + t * dx, perto[1] + t * dy, 0.0)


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
        return Point3D()
    return Point3D(v.x / mag, v.y / mag, v.z / mag)


def distancia_2d(p1: Point2D, p2: Point2D) -> float:
    """Calcula a distância entre dois pontos 2D."""
    return math.sqrt((p1.x - p2.x) ** 2 + (p1.y - p2.y) ** 2)


def distancia_3d(p1: Point3D, p2: Point3D) -> float:
    """Calcula a distância entre dois pontos 3D."""
    return math.sqrt((p1.x - p2.x) ** 2 + (p1.y - p2.y) ** 2 + (p1.z - p2.z) ** 2)
