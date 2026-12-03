import logging

import auxiliares as a
import estado as e
import fisica as f
from classes import Color, Point3D
from nbody import Orbital

# Nota: os dados de posição e velocidade são relacionados ao dia 01/12/2026, às 00:00:00 UTC
# Vetores são centrados no Sol (500@10)

AJUSTAR_DT_INSTAVEIS: bool = True
# Ajusta uma variável de DT máximo para estabilizar órbitas com períodos pequenos. Por consequência, o passo de integração é menor, mas podemos incluir todas os corpos listados com órbitas estabilizadas.
# Se desativado, o passo de integração é maior, e os corpos com órbitas de períodos pequenos demais são removidos.

log = logging.getLogger(__name__)


def criar_corpo(n: str, d: dict, l: bool = False) -> Orbital:
    pos = Point3D(*d["posição"])
    vel = converter_vetor_velocidade(d["velocidade"])
    massa = converter_massa(d["massa"])
    densidade = converter_densidade(d["densidade"])
    periodo = d["periodo"]
    raio = converter_raio(d["raio"])
    cor = CORES.get(n, Color(1.0, 0.0, 0.0))
    log.info(f"Corpo criado: {n}")
    return Orbital(
        nome=n, pos=pos, vel=vel, massa=massa, densidade=densidade, periodo=periodo, raio=raio, cor=cor, lua=l
    )


def criar_corpos() -> list[Orbital]:
    corpos: list[Orbital] = []

    corpos.extend([criar_corpo(n, d) for n, d in ESTRELAS.items()])
    corpos.extend([criar_corpo(n, d) for n, d in PLANETAS.items()])
    corpos.extend([criar_corpo(n, d) for n, d in PLANETAS_ANAOS.items()])
    corpos.extend([criar_corpo(n, d) for n, d in COMETAS.items()])
    corpos.extend([criar_corpo(n, d) for n, d in SONDAS.items()])
    corpos.extend([criar_corpo(n, d, l=True) for n, d in LUAS.items()])

    periodo_min = f.PASSOS_MIN_ORBITA * f.DT  # anos
    log.info(
        f"DT padrão: {a.anos_para_tempo(f.DT)[0]}. "
        f"Período orbital mínimo com {f.PASSOS_MIN_ORBITA} passos/órbita: {a.anos_para_tempo(periodo_min)[0]}."
    )

    # Verificar estabilidade das órbitas
    for corpo in corpos[:]:  # iterar sobre uma cópia da lista para poder remover corpos instáveis
        if corpo.periodo > 0.0 and corpo.periodo * f.PASSOS_POR_ANO < f.PASSOS_MIN_ORBITA:
            t_legivel = a.anos_para_tempo(corpo.periodo)[0]
            log.warning(
                f"Corpo {corpo.nome} tem período de {t_legivel} e menos de {f.PASSOS_MIN_ORBITA} passos por órbita ({corpo.periodo * f.PASSOS_POR_ANO:.2f})."
            )

            if not AJUSTAR_DT_INSTAVEIS:
                log.warning(f"Removendo corpo {corpo.nome} da simulação.")
                corpos.remove(corpo)

    if AJUSTAR_DT_INSTAVEIS:
        periodos = [c.periodo for c in corpos if c.periodo > 0.0]
        e.dt_maximo = min(periodos) / f.PASSOS_MIN_ORBITA if periodos else float("inf")
        t = a.anos_para_tempo(e.dt_maximo)
        log.info(f"Maior dt permitido: {t[0]} (para {f.PASSOS_MIN_ORBITA} passos na órbita mais curta)")

    return corpos


# Dados:
# https://ssd.jpl.nasa.gov/planets/phys_par.html para massa, densidade e raio
# https://ssd.jpl.nasa.gov/horizons/app.html para posição e velocidade
# https://en.wikipedia.org/wiki/List_of_Solar_System_objects_by_size se não achar nas outras fontes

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

PLANETAS_ANAOS: dict[str, dict] = {  # TODO
    "Plutão": {
        "massa": 1.307 * 1e-2,  # e22kg -> e24kg
        "densidade": 1.86,
        "raio": 1188.3,
        "periodo": 249.58932,
        "posição": (2.012747819980860e01, -2.930498119824094e01, -2.685546183208176e00),
        "velocidade": (2.677330285611971e-03, 1.068611246419744e-03, -9.022657772478825e-04),
    },
    "Ceres": {  # https://en.wikipedia.org/wiki/Ceres_(dwarf_planet)
        "massa": 0.938392 * 1e-3,  # e21kg -> e24kg
        "densidade": 2.1616,
        "raio": 469.72,
        "periodo": 4.60,
        "posição": (-3.618113877249336e-01, 2.599539968245914e00, 1.489422581864599e-01),
        "velocidade": (-1.047118522462382e-02, -2.251357768518422e-03, 1.857535828310896e-03),
    },
    # "Éris": {
    #     "massa": 0.0,
    #     "densidade": 0.0,
    #     "raio": 0.0,
    #     "periodo": 0.0,
    #     "posição": (0.0, 0.0, 0.0),
    #     "velocidade": (0.0, 0.0, 0.0),
    # },
    # "Makemake": {
    #     "massa": 0.0,
    #     "densidade": 0.0,
    #     "raio": 0.0,
    #     "periodo": 0.0,
    #     "posição": (0.0, 0.0, 0.0),
    #     "velocidade": (0.0, 0.0, 0.0),
    # },
    # "Haumea": {
    #     "massa": 0.0,
    #     "densidade": 0.0,
    #     "raio": 0.0,
    #     "periodo": 0.0,
    #     "posição": (0.0, 0.0, 0.0),
    #     "velocidade": (0.0, 0.0, 0.0),
    # },
}

# Massa, densidade e raio vêm da JPL, período vem da JPL observer table, posição e velocidade vem do JPL Horizons
# Períodos orbitais são convertido de dias para anos diretamente no dicionário
# As massas vêm em múltiplos de 10 diferentes, então corrigimos para a mesma unidade (x10^24 kg) no dicionário

# Onde não tiver os dados, vêm de https://ssd.jpl.nasa.gov/sats/phys_par/

# Vou incluir a Lua, as luas de Marte, Fobos e Deimos.
LUAS: dict[str, dict] = {
    "Luna": {
        "massa": 7.349 * 1e-2,  # e22kg -> e24kg
        "densidade": 3.344,
        "raio": 1737.4,
        "periodo": 27.321582 / 365.25,
        "posição": (3.604512470016122e-01, 9.181096440812644e-01, -1.039685802420975e-04),
        "velocidade": (-1.655520644116056e-02, 5.740258022513546e-03, -5.194594098381067e-05),
    },
    # Marte
    "Fobos": {
        "massa": 1.08e-4 * 1e-4,  # e16kg -> e24kg
        "densidade": 1.90,
        "raio": 11.4,
        "periodo": 0.319 / 365.25,
        "posição": (-6.717830742167455e-01, 1.477439221553063e00, 4.740878763945505e-02),
        "velocidade": (-1.233707940571968e-02, -3.363747473148383e-03, 3.312705679174186e-04),
    },
    "Deimos": {
        "massa": 1.80e-5 * 1e-4,  # e15kg -> e24kg
        "densidade": 1.76,
        "raio": 6.0,
        "periodo": 1.263 / 365.25,
        "posição": (-6.718536785160919e-01, 1.477275038088216e00, 4.743137703981253e-02),
        "velocidade": (-1.149949535709397e-02, -4.665044960509299e-03, -1.153029906376569e-04),
    },
    # Como Júpiter e Saturno têm muitas luas, iremos adicionar apenas algumas das mais conhecidas ou massivas.
    # Júpiter
    "Ganimedes": {
        "massa": 148.148 * 1e-3,  # e21kg -> e24kg
        "densidade": 1.942,
        "raio": 2631.2,
        "periodo": 7.155 / 365.25,
        "posição": (-3.834461824909980e00, 3.695982732577201e00, 7.003546643199933e-02),
        "velocidade": (-7.345359671263959e-04, -9.347294766627566e-03, 4.468432514172274e-05),
    },
    "Calisto": {
        "massa": 107.594 * 1e-3,  # e21kg -> e24kg
        "densidade": 1.834,
        "raio": 2410.3,
        "periodo": 16.691 / 365.25,
        "posição": (-3.830553883401180e00, 3.713744713690168e00, 7.068633877498358e-02),
        "velocidade": (-1.006609546684363e-02, -5.410871619942691e-03, 6.646829749196397e-05),
    },
    "Io": {
        "massa": 89.296 * 1e-3,  # e21kg -> e24kg
        "densidade": 3.528,
        "raio": 1821.49,
        "periodo": 1.77 / 365.25,
        "posição": (-3.830254640917647e00, 3.698481386040589e00, 7.019826675759175e-02),
        "velocidade": (4.397015926026778e-03, -7.450113242298599e-03, 1.944387503718673e-04),
    },
    # "Europa": {
    #     "massa": 0.0,
    #     "densidade": 0.0,
    #     "raio": 0.0,
    #     "periodo": 0.0,
    #     "posição": (0.0, 0.0, 0.0),
    #     "velocidade": (0.0, 0.0, 0.0),
    # },
    # "Amalteia": {
    #     "massa": 0.0,
    #     "densidade": 0.0,
    #     "raio": 0.0,
    #     "periodo": 0.0,
    #     "posição": (0.0, 0.0, 0.0),
    #     "velocidade": (0.0, 0.0, 0.0),
    # },
    # "Tebe": {
    #     "massa": 0.0,
    #     "densidade": 0.0,
    #     "raio": 0.0,
    #     "periodo": 0.0,
    #     "posição": (0.0, 0.0, 0.0),
    #     "velocidade": (0.0, 0.0, 0.0),
    # },
    # Saturno
    "Titã": {
        "massa": 13455.3 * 1e-5,  # e19kg -> e24kg
        "densidade": 1.880,
        "raio": 2575.5,
        "periodo": 15.945421 / 365.25,
        "posição": (9.176484820174579e00, 2.094057504312227e00, -3.997098909498193e-01),
        "velocidade": (5.377342665957833e-04, 7.602010038520794e-03, -1.363820897351436e-03),
    },
    "Reia": {
        "massa": 230.9 * 1e-5,  # e19kg -> e24kg
        "densidade": 1.233,
        "raio": 764.5,
        "periodo": 4.518 / 365.25,
        "posição": (9.167591167036552e00, 2.097159783752098e00, -4.004166042843785e-01),
        "velocidade": (1.313468426200862e-03, 1.810348579682248e-03, 1.612439744938087e-03),
    },
    "Jápeto": {
        "massa": 180.59 * 1e-5,  # e19kg -> e24kg
        "densidade": 1.088,
        "raio": 734.5,
        "periodo": 79.33 / 365.25,
        "posição": (9.146713038658701e00, 2.096117316078473e00, -3.961950766730825e-01),
        "velocidade": (-1.270381228552465e-03, 3.648183307996847e-03, 3.185803352783004e-04),
    },
    # "Dione": {
    #     "massa": 0.0,
    #     "densidade": 0.0,
    #     "raio": 0.0,
    #     "periodo": 0.0,
    #     "posição": (0.0, 0.0, 0.0),
    #     "velocidade": (0.0, 0.0, 0.0),
    # },
    # "Tétis": {
    #     "massa": 0.0,
    #     "densidade": 0.0,
    #     "raio": 0.0,
    #     "periodo": 0.0,
    #     "posição": (0.0, 0.0, 0.0),
    #     "velocidade": (0.0, 0.0, 0.0),
    # },
    # "Encélado": {
    #     "massa": 0.0,
    #     "densidade": 0.0,
    #     "raio": 0.0,
    #     "periodo": 0.0,
    #     "posição": (0.0, 0.0, 0.0),
    #     "velocidade": (0.0, 0.0, 0.0),
    # },
    # "Mimas": {
    #     "massa": 0.0,
    #     "densidade": 0.0,
    #     "raio": 0.0,
    #     "periodo": 0.0,
    #     "posição": (0.0, 0.0, 0.0),
    #     "velocidade": (0.0, 0.0, 0.0),
    # },
    # "Hipérion": {
    #     "massa": 0.0,
    #     "densidade": 0.0,
    #     "raio": 0.0,
    #     "periodo": 0.0,
    #     "posição": (0.0, 0.0, 0.0),
    #     "velocidade": (0.0, 0.0, 0.0),
    # },
    # Urano
    "Titânia": {
        "massa": 3.338 * 1e-3,  # e21kg -> e24kg
        "densidade": 1.65,
        "raio": 788.9,
        "periodo": 8.706 / 365.25,
        "posição": (8.712098913876934e00, 1.736658807616582e01, -4.939844679821131e-02),
        "velocidade": (-4.134998723212476e-03, 1.982404441606273e-03, 2.031834110594434e-03),
    },
    "Oberon": {
        "massa": 3.209 * 1e-3,  # e21kg -> e24kg
        "densidade": 1.66,
        "raio": 761.4,
        "periodo": 13.463 / 365.25,
        "posição": (8.712466249339609e00, 1.736705033834728e01, -4.554385276922195e-02),
        "velocidade": (-2.155070767642765e-03, 1.438854101077990e-03, 1.211598935533172e-03),
    },
    "Umbriel": {
        "massa": 1.280 * 1e-3,  # e21kg -> e24kg
        "densidade": 1.52,
        "raio": 584.7,
        "periodo": 4.144 / 365.25,
        "posição": (8.714179868974901e00, 1.736602693358286e01, -5.015667507365460e-02),
        "velocidade": (-5.982472326066299e-03, 2.236931768901440e-03, 9.875860599999082e-04),
    },
    # "Ariel": {
    #     "massa": 0.0,
    #     "densidade": 0.0,
    #     "raio": 0.0,
    #     "periodo": 0.0,
    #     "posição": (0.0, 0.0, 0.0),
    #     "velocidade": (0.0, 0.0, 0.0),
    # },
    # "Miranda": {
    #     "massa": 0.0,
    #     "densidade": 0.0,
    #     "raio": 0.0,
    #     "periodo": 0.0,
    #     "posição": (0.0, 0.0, 0.0),
    #     "velocidade": (0.0, 0.0, 0.0),
    # },
    # Netuno
    "Tritão": {
        "massa": 21.39 * 1e-3,  # e21kg -> e24kg
        "densidade": 2.065,
        "raio": 1352.6,
        "periodo": 5.876994 / 365.25,
        "posição": (2.982498703691688e01, 1.570593627853509e00, -7.200528065617146e-01),
        "velocidade": (-1.591389559650407e-03, 3.997983172940009e-03, 1.874823259404618e-03),
    },
    "Proteu": {
        "massa": 2.325 * 1e-5,  # e19kg -> e24kg (média aritmética da massa estimada [1.55e19kg e 3.10e19kg])
        "densidade": 1.03,
        "raio": 208,
        "periodo": 1.122315 / 365.25,
        "posição": (2.982721149353016e01, 1.572238470459867e00, -7.200677638973889e-01),
        "velocidade": (1.094766475989591e-03, 7.248807844387543e-03, 9.038406897117300e-04),
    },
    "Nereida": {
        "massa": 35.7 * 1e-6,  # e18kg -> e24kg
        "densidade": 1.73,  # Valor estimado com raio e massa, não tem no JPL
        "raio": 170,
        "periodo": 360.1403 / 365.25,
        "posição": (2.980795428612950e01, 1.597240004651180e00, -7.191292744081677e-01),
        "velocidade": (-2.647682759451614e-04, 2.401738717265027e-03, -1.149018692454835e-04),
    },
    # "Larissa": {
    #     "massa": 0.0,
    #     "densidade": 0.0,
    #     "raio": 0.0,
    #     "periodo": 0.0,
    #     "posição": (0.0, 0.0, 0.0),
    #     "velocidade": (0.0, 0.0, 0.0),
    # },
    # "Galateia": {
    #     "massa": 0.0,
    #     "densidade": 0.0,
    #     "raio": 0.0,
    #     "periodo": 0.0,
    #     "posição": (0.0, 0.0, 0.0),
    #     "velocidade": (0.0, 0.0, 0.0),
    # },
}

COMETAS: dict[str, dict] = {  # TODO maior resolução de resolução no periélio, periodo orbital é enganoso
    "Halley": {
        "massa": 2.2 * 1e-10,  # e14kg -> e24kg https://en.wikipedia.org/wiki/Halley%27s_Comet
        "densidade": 0.55,  # wikipedia também
        "raio": 5.5,
        "periodo": 75.9152528074041,
        "posição": (-1.932215296528307e01, 2.747533120126727e01, -9.845831634720570e00),
        "velocidade": (5.561534360869895e-04, 1.075396450456389e-04, 1.357662667663401e-04),
    },
}

SONDAS: dict[str, dict] = {  # TODO
    "Voyager 1": {
        "massa": 721.9 * 1e-24,  # kg -> e24kg https://en.wikipedia.org/wiki/Voyager_1
        "densidade": 1.0,  # valor aproximado para representação visual
        "raio": 0.56,  # raio esférico equivalente
        "periodo": 50.0,  # valor fictício para manter a trajetória visível por bastante tempo
        "posição": (-3.223593702310762e01, -1.373041376757086e02, 9.934161073231640e01),
        "velocidade": (-1.195095238040139e-03, -7.861238807062309e-03, 5.678083775912686e-03),
    },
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
    "Plutão": Color(0.78, 0.63, 0.54),
    "Ceres": Color(0.48, 0.47, 0.44),
    "Halley": Color(0.28, 0.25, 0.22),
    "Voyager 1": Color(0.86, 0.72, 0.43),
    "Luna": Color(0.62, 0.62, 0.59),
    "Fobos": Color(0.43, 0.34, 0.29),
    "Deimos": Color(0.57, 0.53, 0.47),
    "Ganimedes": Color(0.58, 0.54, 0.48),
    "Calisto": Color(0.35, 0.31, 0.28),
    "Io": Color(0.91, 0.67, 0.28),
    "Titã": Color(0.78, 0.55, 0.31),
    "Reia": Color(0.68, 0.67, 0.63),
    "Jápeto": Color(0.42, 0.36, 0.30),
    "Titânia": Color(0.60, 0.56, 0.52),
    "Oberon": Color(0.48, 0.44, 0.41),
    "Umbriel": Color(0.25, 0.24, 0.23),
    "Tritão": Color(0.72, 0.64, 0.62),
    "Proteu": Color(0.39, 0.39, 0.37),
    "Nereida": Color(0.57, 0.55, 0.52),
}
