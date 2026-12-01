from classes import Color, Point3D
from nbody import Orbital

# Nota: os dados de posição e velocidade são relacionados ao dia 01/12/2026, às 00:00:00 UTC


def criar_corpo(n: str, d: dict, l: bool = False) -> Orbital:
    pos = Point3D(*d["posição"])
    vel = converter_vetor_velocidade(d["velocidade"])
    massa = converter_massa(d["massa"])
    densidade = converter_densidade(d["densidade"])
    periodo = d["periodo"]
    raio = converter_raio(d["raio"])
    cor = CORES.get(n, Color(1.0, 0.0, 0.0))
    return Orbital(
        nome=n, pos=pos, vel=vel, massa=massa, densidade=densidade, periodo=periodo, raio=raio, cor=cor, lua=l
    )


def criar_corpos() -> list[Orbital]:
    corpos: list[Orbital] = []

    corpos.extend([criar_corpo(n, d) for n, d in ESTRELAS.items()])
    corpos.extend([criar_corpo(n, d) for n, d in PLANETAS.items()])
    corpos.extend([criar_corpo(n, d, l=True) for n, d in LUAS.items()])

    return corpos


# Dados:
# https://ssd.jpl.nasa.gov/planets/phys_par.html para massa, densidade e raio
# https://ssd.jpl.nasa.gov/horizons/app.html para posição e velocidade

# Unidade    | Projeto | JPL
# Massa      | M_Solar | x10^24 kg
# Densidade  | kg/m^3  | g cm^3
# Distância  | km      | AU
# Velocidade | AU/ano  | AU/dia
# Período    | anos    | anos
# Ao invés de converter manualmente, vou deixar com os valores do JPL e usar funções auxiliares pra converter


def converter_massa(massa_jpl: float) -> float:
    """Converte massa x10^24 kg para M_Solar."""
    return massa_jpl / 1988475.0


def converter_densidade(densidade_jpl: float) -> float:
    """Converte densidade g/cm^3 para kg/m^3."""
    return densidade_jpl * 1000.0


def converter_raio(raio_jpl: float) -> float:
    """Converte raio km para AU."""
    return raio_jpl / 149597870.7


def converter_velocidade(velocidade_jpl: float) -> float:
    """Converte velocidade AU/dia para AU/ano."""
    return velocidade_jpl * 365.25


def converter_vetor_velocidade(velocidade_jpl: tuple[float, float, float]) -> Point3D:
    """Converte vetor de velocidade de AU/dia para AU/ano."""
    return Point3D(
        converter_velocidade(velocidade_jpl[0]),
        converter_velocidade(velocidade_jpl[1]),
        converter_velocidade(velocidade_jpl[2]),
    )


ESTRELAS: dict[str, dict] = {
    # Não tem os dados do Sol nas fontes que eu usei pros planetas, então usei a página da wikipedia mesmo
    # https://en.wikipedia.org/wiki/Sun
    "Sol": {
        "massa": 1988475.0,
        "densidade": 1.408,
        "raio": 695700,
        "periodo": 0.0,
        "posição": (0.0, 0.0, 0.0),
        "velocidade": (0.0, 0.0, 0.0),
    }
}

PLANETAS: dict[str, dict] = {
    "Mercúrio": {
        "massa": 0.330103,
        "densidade": 5.4289,
        "raio": 2440.53,
        "periodo": 0.2408467,
        "posição": (-3.924661975535436e-01, -3.839750268022053e-02, 3.285747808353648e-02),
        "velocidade": (-3.112985981163860e-03, -2.679290078500969e-02, -1.904120201704599e-03),
    },
    "Vênus": {
        "massa": 4.86731,
        "densidade": 5.243,
        "periodo": 0.61519726,
        "raio": 6051.8,
        "posição": (-1.504786478939432e-02, 7.193692841657036e-01, 1.075441019589473e-02),
        "velocidade": (-2.029034975963515e-02, -5.301887441335313e-04, 1.163464505268587e-03),
    },
    "Terra": {
        "massa": 5.97217,
        "densidade": 5.5134,
        "raio": 6378.1366,
        "periodo": 1.0000174,
        "posição": (3.627354225881210e-01, 9.170542699925136e-01, -5.872375294198068e-05),
        "velocidade": (-1.627485433351427e-02, 6.268918085983133e-03, 3.259688997559935e-07),
    },
    "Marte": {
        "massa": 0.641691,
        "densidade": 3.9340,
        "raio": 3396.19,
        "periodo": 1.8808476,
        "posição": (-6.718385059595759e-01, 1.477431105630115e00, 4.743482116920553e-02),
        "velocidade": (-1.220918289247774e-02, -4.602961267167350e-03, 2.028974305049953e-04),
    },
    "Júpiter": {
        "massa": 1898.125,
        "densidade": 1.3262,
        "raio": 71492,
        "periodo": 11.862615,
        "posição": (-3.829577310923741e00, 3.701214215341874e00, 7.030698159779319e-02),
        "velocidade": (-5.337121862569426e-03, -5.078242611378740e-03, 1.404970578976286e-04),
    },
    "Saturno": {
        "massa": 568.317,
        "densidade": 0.6871,
        "raio": 60268,
        "periodo": 29.447498,
        "posição": (9.170435726890943e00, 2.098878030820207e00, -4.015937288683910e-01),
        "velocidade": (-1.554067828546082e-03, 5.423183933770837e-03, -3.232500025888790e-05),
    },
    "Urano": {
        "massa": 86.8099,
        "densidade": 1.270,
        "raio": 25559,
        "periodo": 84.016846,
        "posição": (8.714834088477437e00, 1.736611420488217e01, -4.850052218217211e-02),
        "velocidade": (-3.549937120489807e-03, 1.577939439015308e-03, 5.173398479630161e-05),
    },
    "Netuno": {
        "massa": 102.4092,
        "densidade": 1.638,
        "raio": 24764,
        "periodo": 164.79132,
        "posição": (2.982651633666164e01, 1.572376715451286e00, -7.197269537902374e-01),
        "velocidade": (-1.908793686772219e-04, 3.150193691288888e-03, -6.094614044797920e-05),
    },
}


# https://ssd.jpl.nasa.gov/sats/phys_par/
# https://en.wikipedia.org/wiki/List_of_Solar_System_objects_by_size
# https://en.wikipedia.org/wiki/List_of_natural_satellites
# Períodos orbitais vem da JPL observer table, convertido de dias para anos

LUAS: dict[str, dict] = {
    "Lua": {
        "massa": 0.07346,
        "densidade": 3.344,
        "raio": 1737.4,
        "periodo": 0.07480241478,
        "posição": (3.604512470016122e-01, 9.181096440812644e-01, -1.039685802420975e-04),
        "velocidade": (-1.655520644116056e-02, 5.740258022513546e-03, -5.194594098381067e-05),
    }
}

CORES: dict[str, Color] = {
    "Sol": Color(1.0, 0.9, 0.47),
    "Mercúrio": Color(0.63, 0.61, 0.59),
    "Vênus": Color(0.9, 0.78, 0.55),
    "Terra": Color(0.24, 0.43, 0.75),
    "Marte": Color(0.75, 0.35, 0.24),
    "Júpiter": Color(0.82, 0.67, 0.51),
    "Saturno": Color(0.9, 0.82, 0.59),
    "Urano": Color(0.67, 0.88, 0.9),
    "Netuno": Color(0.24, 0.35, 0.78),
    "Lua": Color(0.75, 0.75, 0.75),
}
