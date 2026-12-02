import math
from collections import deque
from dataclasses import dataclass, field
from typing import ClassVar

import auxiliares as a
from classes import Color, Point3D
from fisica import GRAVITACAO, MASSA_SOLAR, SUAVIZACAO, TRAJETORIA_MAX, TRAJETORIA_MIN_DIST, UA

# ================== FUNÇÕES AUXILIARES ================== #


def calcular_raio(massa: float, densidade: float) -> float:
    """Calcula o raio de uma esfera com base na massa e densidade."""
    # raio = math.cbrt(3 * massa / (4 * math.pi * densidade))
    raio = (3 * massa * MASSA_SOLAR / (4 * math.pi * densidade)) ** (1 / 3) / UA
    return raio


# ======================== CLASSES ======================= #


@dataclass
class Orbital:
    """Classe que representa um corpo orbital no sistema n-body."""

    pos: Point3D = field(default=Point3D())  # Posição (x, y, z) do corpo
    vel: Point3D = field(default=Point3D())  # Velocidade (vx, vy, vz) do corpo
    acc: Point3D = field(default=Point3D())  # Aceleração (ax, ay, az) do corpo
    massa: float = 0.0  # Massa do corpo
    densidade: float = 1.0  # Densidade do corpo
    raio: float = 1.0  # Raio da esfera do corpo, com base na massa e densidade
    nome: str = ""  # Nome do corpo (opcional, padrão: "Corpo #N" onde N é o número do corpo)
    cor: Color = field(default_factory=Color.rand)
    periodo: float = 1.0  # Período orbital (anos); a trajetória guarda cerca de 1 período (fallback = 1 ano)
    trajetoria: deque[Point3D] = field(init=False, default_factory=lambda: deque(maxlen=TRAJETORIA_MAX))
    # proximo_ponto: float = field(init=False, default=0.0)  # Tempo simulado para o próximo ponto da trajetória
    ultima_forca: Point3D = field(init=False, default_factory=Point3D)
    lua: bool = False

    contador: ClassVar[int] = 0  # Contador de instâncias da classe Orbital

    @property
    def volume(self) -> float:
        """Calcula o volume da esfera do corpo com base na massa e densidade."""
        return self.massa / self.densidade

    def registrar_trajetoria(self, tempo: float) -> None:
        """Guarda a posição na trajetória a cada (periodo / TRAJETORIA_MAX) de tempo simulados."""
        if not self.trajetoria or a.distancia_3d(self.pos, self.trajetoria[-1]) > TRAJETORIA_MIN_DIST:
            self.trajetoria.append(self.pos)

        # if tempo >= self.proximo_ponto:
        #     self.proximo_ponto = tempo + self.periodo / TRAJETORIA_MAX
        #     self.trajetoria.append(self.pos)

    def acelerar(self, dt: float) -> None:
        """Aplica a aceleração atual a velocidade durante intervalo dt."""
        self.vel += self.acc * dt

    def mover(self, dt: float) -> None:
        """Move o corpo com base na velocidade atual durante intervalo dt."""
        self.pos += self.vel * dt

    def __post_init__(self):
        if not self.nome:
            Orbital.contador += 1
            self.nome = f"Corpo #{Orbital.contador}"

        # self.raio = calcular_raio(self.massa, self.densidade)
        self.trajetoria.append(self.pos)


@dataclass
class SistemaOrbital:
    """Classe que representa um sistema n-body, contendo múltiplos corpos orbitais."""

    corpos: list[Orbital] = field(default_factory=list)  # Lista de corpos orbitais no sistema
    tempo: float = 0.0  # Tempo simulado (em anos)

    def adicionar_corpo(self, corpo: Orbital) -> None:
        """Adiciona um corpo orbital ao sistema."""
        self.corpos.append(corpo)
        self.calcular_aceleracoes()

    def calcular_aceleracoes(self) -> None:
        """Calcula a aceleração de cada corpo (gravitação de Newton com suavização de Plummer).

        a_i = Σ_j G · m_j · (r_j - r_i) / (|r_j - r_i|² + ε²)^(3/2)

        Cada par é calculado uma vez e aplicado nos dois corpos com sinais opostos (3ª lei de Newton).
        Usa floats e listas locais: criar objetos Point3D a cada par era o maior custo do passo.
        """
        corpos = self.corpos
        n = len(corpos)
        px = [corpo.pos.x for corpo in corpos]
        py = [corpo.pos.y for corpo in corpos]
        pz = [corpo.pos.z for corpo in corpos]
        massa = [corpo.massa for corpo in corpos]
        ax = [0.0] * n
        ay = [0.0] * n
        az = [0.0] * n
        eps2 = SUAVIZACAO**2

        for i in range(n):
            for j in range(i + 1, n):
                dx = px[j] - px[i]
                dy = py[j] - py[i]
                dz = pz[j] - pz[i]
                r2 = dx * dx + dy * dy + dz * dz + eps2
                f = GRAVITACAO / (r2 * math.sqrt(r2))  # G / r³ (suavizado)

                fi = f * massa[j]  # aceleração de i em direção a j
                fj = f * massa[i]  # aceleração de j em direção a i
                ax[i] += dx * fi
                ay[i] += dy * fi
                az[i] += dz * fi
                ax[j] -= dx * fj
                ay[j] -= dy * fj
                az[j] -= dz * fj

        for i, corpo in enumerate(corpos):
            corpo.acc = Point3D(ax[i], ay[i], az[i])

    def atualizar(self, dt: float) -> None:
        """Atualiza todos os corpos do sistema com base nas forças calculadas e no tempo delta."""
        for corpo in self.corpos:
            corpo.acelerar(dt / 2)  # meio chute, acc do fim do passo anterior
            corpo.mover(dt)

        self.calcular_aceleracoes()
        self.tempo += dt

        for corpo in self.corpos:
            corpo.acelerar(dt / 2)  # meio chute, nova aceleração
            corpo.ultima_forca = corpo.acc
            corpo.registrar_trajetoria(self.tempo)

    # def referencial_baricentrico(self) -> None:
    #     """Move o centro de massa para a origem e zera o momento linear total do sistema."""
    #     zero = Point3D()
    #     massa_total = sum(corpo.massa for corpo in self.corpos)
    #     centro = sum((corpo.pos * corpo.massa for corpo in self.corpos), zero) / massa_total
    #     vel_centro = sum((corpo.vel * corpo.massa for corpo in self.corpos), zero) / massa_total

    #     for corpo in self.corpos:
    #         corpo.pos = corpo.pos - centro
    #         corpo.vel = corpo.vel - vel_centro
    #         corpo.trajetoria.clear()
    #         corpo.trajetoria.append(corpo.pos)
