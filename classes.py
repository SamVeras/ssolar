from collections.abc import Iterator
from dataclasses import dataclass
from enum import Enum, auto
from typing import NamedTuple, Self

from numpy.random import uniform

# ======================================================== #


class SizeMode(Enum):
    VISUAL = auto()
    REAL = auto()


class GridMode(Enum):
    SIMPLE = auto()
    QUADRANT = auto()
    CIRCULAR = auto()
    NONE = auto()


class ProjectionMode(Enum):
    PERSPECTIVE = auto()
    ORTHOGRAPHIC = auto()


class ViewMode(Enum):
    SOLID = auto()
    WIRE = auto()
    SOLID_WIRE = auto()


class NameMode(Enum):
    MAJOR = auto()
    ALL = auto()
    NONE = auto()
    NEAR = auto()


class AxisMode(Enum):
    NONE = auto()
    XYZ = auto()
    XY = auto()


class GuideMode(Enum):
    NONE = auto()
    XY = auto()
    XYZ = auto()
    Z = auto()


class VectorMode(Enum):
    NONE = auto()
    ATTRACTION = auto()
    VELOCITY = auto()
    BOTH = auto()


class Color(NamedTuple):
    r: float = 1.0
    g: float = 1.0
    b: float = 1.0

    @staticmethod
    def rand() -> "Color":
        """Gera uma cor aleatória."""
        return Color(uniform(0, 1), uniform(0, 1), uniform(0, 1))


@dataclass(frozen=True)
class PointInt:
    x: int = 0
    y: int = 0


@dataclass(frozen=True)
class Point2D:
    x: float = 0.0
    y: float = 0.0

    def __iter__(self) -> Iterator[float]:
        yield self.x
        yield self.y

    def __add__(self, other: Self) -> Self:
        return type(self)(self.x + other.x, self.y + other.y)

    def __sub__(self, other: Self) -> Self:
        return type(self)(self.x - other.x, self.y - other.y)

    def __mul__(self, scalar: float) -> Self:
        return type(self)(self.x * scalar, self.y * scalar)

    def __truediv__(self, scalar: float) -> Self:
        return type(self)(self.x / scalar, self.y / scalar)

    __rmul__ = __mul__


@dataclass(frozen=True)
class Point3D:
    x: float = 0.0
    y: float = 0.0
    z: float = 0.0

    def __iter__(self) -> Iterator[float]:
        yield self.x
        yield self.y
        yield self.z

    def __add__(self, other: Self) -> Self:
        return type(self)(self.x + other.x, self.y + other.y, self.z + other.z)

    def __sub__(self, other: Self) -> Self:
        return type(self)(self.x - other.x, self.y - other.y, self.z - other.z)

    def __mul__(self, scalar: float) -> Self:
        return type(self)(self.x * scalar, self.y * scalar, self.z * scalar)

    def __truediv__(self, scalar: float) -> Self:
        return type(self)(self.x / scalar, self.y / scalar, self.z / scalar)

    def __neg__(self):
        return type(self)(-self.x, -self.y, -self.z)

    def __str__(self):
        return f"({self.x:.3f}, {self.y:.3f}, {self.z:.3f})"

    __rmul__ = __mul__


@dataclass
class Regua:
    """Representa uma régua no espaço 3D, definida por dois pontos."""

    p1: Point3D
    p2: Point3D
    comprimento: float | None = None  # Calculado dinamicamente

    def __post_init__(self):
        """Calcula o comprimento da régua após a inicialização."""
        dx = self.p2.x - self.p1.x
        dy = self.p2.y - self.p1.y
        dz = self.p2.z - self.p1.z
        object.__setattr__(self, "comprimento", (dx**2 + dy**2 + dz**2) ** 0.5)
