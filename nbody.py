import math
from dataclasses import dataclass, field
from typing import ClassVar

from classes import Color, Point3D

# densidade = massa / volume
# volume = (4/3) * pi * raio^3
# raio = cbrt((3 * massa) / (4 * pi * densidade))

# lei da gravitação universal: F = G * (m1 * m2) / (distancia^2)

# ====================== CONSTANTES ====================== #
# ESCALA: float = 500_000_000  # 1px = 500.000.000 metros (500 milhões de metros)
DENSIDADE_PADRAO: float = 1.0  # Densidade padrão para corpos orbitais
GRAVITACAO: float = 6.67430e-11  # Constante gravitacional universal [6.67430e-11]
SUAVIZACAO: float = 100.0  # Fator de suavização para evitar singularidades na força gravitacional
TRAJETORIA_MAX: int = 2000  # Número máximo de pontos na trajetória de um corpo orbital
TRAJETORIA_ALPHA: float = 0.5  # Maior transparência da trajetória

# ================== FUNÇÕES AUXILIARES ================== #


def calcular_raio_2d(massa: float, densidade: float) -> float:
    """Calcula o raio de uma esfera em 2D com base na massa e densidade."""
    raio = math.sqrt(massa / (math.pi * densidade))
    return raio


def calcular_raio(massa: float, densidade: float) -> float:
    """Calcula o raio de uma esfera com base na massa e densidade."""
    raio = math.cbrt(3 * massa / (4 * math.pi * densidade))
    return raio


def calcular_atracao(o1: "Orbital", o2: "Orbital") -> Point3D:
    """Calcula a força gravitacional entre dois corpos com base em suas massas e distância."""
    vetor = o2.pos - o1.pos
    distancia_quadrada = vetor.x**2 + vetor.y**2 + vetor.z**2

    forca = GRAVITACAO * (o1.massa * o2.massa) / (distancia_quadrada + SUAVIZACAO**2) ** 1.5

    # A suavização soma SUAVIZACAO^2 a distância ao quadrado evitando divisão por zero.  O expoente
    # (3/2) junta a normalização do vetor à fórmula gravitacional suavizada, não precisandoo cálculo
    # da distância e a normalização explícita do vetor.

    return vetor * forca


# ======================== CLASSES ======================= #


@dataclass
class Orbital:
    """Classe que representa um corpo orbital no sistema n-body."""

    pos: Point3D  # Posição (x, y, z) do corpo
    vel: Point3D  # Velocidade (vx, vy, vz) do corpo
    acc: Point3D  # Aceleração (ax, ay, az) do corpo
    massa: float  # Massa do corpo
    densidade: float = DENSIDADE_PADRAO  # Densidade do corpo (padrão: 1.0)
    raio: float = field(init=False)  # Raio da esfera do corpo, com base na massa e densidade
    nome: str = ""  # Nome do corpo (opcional, padrão: "Corpo #N" onde N é o número do corpo)
    cor: Color = field(default_factory=Color.rand)  # Cor do corpo (padrão: branco)
    trajetoria: list[Point3D] = field(init=False, default_factory=list)
    ultima_forca: Point3D = field(init=False, default_factory=lambda: Point3D(0.0, 0.0, 0.0))

    contador: ClassVar[int] = 0  # Contador de instâncias da classe Orbital

    @property
    def volume(self) -> float:
        """Calcula o volume da esfera do corpo com base na massa e densidade."""
        return self.massa / self.densidade

    def adicionar_trajetoria(self, ponto: Point3D) -> None:
        """Adiciona um ponto à trajetória do corpo."""
        self.trajetoria.append(ponto)
        if len(self.trajetoria) > TRAJETORIA_MAX:
            self.trajetoria.pop(0)  # Remove o ponto mais antigo se exceder o limite

    def aplicar_forca(self, forca: Point3D) -> None:
        """Aplica uma força ao corpo, alterando sua aceleração."""
        self.acc += forca / self.massa

    def atualizar(self, dt: float) -> None:
        """Atualiza a posição e velocidade do corpo com base na aceleração e no tempo delta."""
        self.vel += self.acc * dt
        self.pos += self.vel * dt
        self.ultima_forca = self.acc
        self.acc = Point3D(0.0, 0.0, 0.0)  # Reseta a aceleração após a atualização
        self.adicionar_trajetoria(self.pos)

    def __post_init__(self):
        if not self.nome:
            Orbital.contador += 1
            self.nome = f"Corpo #{Orbital.contador}"

        self.raio = calcular_raio(self.massa, self.densidade)
        self.adicionar_trajetoria(self.pos)


@dataclass
class SistemaOrbital:
    """Classe que representa um sistema n-body, contendo múltiplos corpos orbitais."""

    corpos: list[Orbital] = field(default_factory=list)  # Lista de corpos orbitais no sistema

    def adicionar_corpo(self, corpo: Orbital) -> None:
        """Adiciona um corpo orbital ao sistema."""
        self.corpos.append(corpo)

    def calcular_forcas(self) -> None:
        """Calcula e aplica as forças gravitacionais entre todos os corpos do sistema."""
        for i, corpo1 in enumerate(self.corpos):
            for j, corpo2 in enumerate(self.corpos):
                if i != j:
                    forca = calcular_atracao(corpo1, corpo2)
                    corpo1.aplicar_forca(forca)
                    # TODO: Simplificar aplicação de força para corpo2, já que a força é oposta.

    def atualizar(self, dt: float) -> None:
        """Atualiza todos os corpos do sistema com base nas forças calculadas e no tempo delta."""
        self.calcular_forcas()
        for corpo in self.corpos:
            corpo.atualizar(dt)
