import math

from classes import Color, Point3D
from fisica import ANGULO_OURO_RAD, DT, GRAVITACAO, PASSOS_MIN_ORBITA, TRAJETORIA_PERIODO_PADRAO
from nbody import Orbital

# TODO: utilizar o JPL Horizons (ssd.jpl.nasa.gov/horizons) para obter dados precisos de órbitas (posição, velocidade, etc.) e outros sobre os corpos

# No momento, a gente tem corpos fazendo órbitas que não são realistas, mas que são 'estáveis'. O cometa Halley por exemplo.


def periodo_orbital(nome: str) -> float:
    """Periodo em anos da órbita circular do corpo em torno do seu pai."""
    r = DISTANCIAS[nome]
    pai = PAIS[nome]
    m = MASSAS[nome]
    pm = MASSAS[pai] if pai is not None else 0.0
    return 2 * math.pi * math.sqrt(r**3 / (GRAVITACAO * (m + pm)))  # T = 2π√(r³/GM)


def criar_corpo(nome: str, criados: dict[str, Orbital] | None = None, angulo: float = 0.0) -> Orbital:
    """Cria um corpo do sistema solar em órbita circular em torno do seu pai. A órbita é anti-horária no plano XY."""
    pai_nome = PAIS[nome]
    massa = MASSAS[nome]

    if pai_nome is None:
        pos = Point3D()
        vel = Point3D()
    else:
        if criados is None or pai_nome not in criados:
            raise ValueError(f"O pai de {nome!r} ({pai_nome!r}) precisa ser criado antes.")
        pai = criados[pai_nome]

        r = DISTANCIAS[nome]
        v = math.sqrt(GRAVITACAO * (pai.massa + massa) / r)  # velocidade orbital circular
        c, s = math.cos(angulo), math.sin(angulo)

        # Posição e velocidade absolutas = as do pai + as relativas ao pai
        pos = Point3D(pai.pos.x + r * c, pai.pos.y + r * s, pai.pos.z)
        vel = Point3D(pai.vel.x - v * s, pai.vel.y + v * c, pai.vel.z)

    lua = pai_nome is not None and pai_nome != "Sol"  # é lua se tiver pai e não for o Sol
    return Orbital(
        pos=pos,
        vel=vel,
        acc=Point3D(),
        massa=massa,
        densidade=DENSIDADES[nome],
        nome=nome,
        cor=CORES[nome],
        lua=lua,
        periodo=periodo_orbital(nome) if pai_nome is not None else TRAJETORIA_PERIODO_PADRAO,
    )


def criar_corpos() -> list[Orbital]:
    """Cria os corpos na ordem dada (o pai de cada um deve vir antes dele).

    Corpos cuja órbita tem menos de PASSOS_MIN_ORBITA passos de integração (ou cujo pai foi
    descartado) não são criados: o passo DT não consegue acompanhar eeles seriam lançados para longe.
    """
    criados: dict[str, Orbital] = {}
    descartados: list[str] = []

    for i, nome in enumerate(NOMES):
        pai = PAIS[nome]
        if pai is not None and (pai not in criados or periodo_orbital(nome) < PASSOS_MIN_ORBITA * DT):
            descartados.append(nome)
            continue

        angulo = (i * ANGULO_OURO_RAD) % (2 * math.pi)  # espalhar os corpos com ângulo dourado
        criados[nome] = criar_corpo(nome, criados, angulo)

    if descartados:
        print(f"Descartados {len(descartados)} corpos com órbitas instáveis: {', '.join(descartados)}")

    return list(criados.values())


# Valores do sistema solar
# Massa = massa solar (M_sol = 1,98847e30 kg)
# Densidade = kg/m³
# Distância = UA, semieixo maior da órbita relativo ao corpo em PAIS?????
#            (luas: distância ao planeta; demais: distância ao Sol)

NOMES: list[str] = [
    "Sol",
    "Mercúrio",  # Planetas
    "Vênus",
    "Terra",
    "Marte",
    "Júpiter",
    "Saturno",
    "Urano",
    "Netuno",
    "Lua",  # Lua da Terra
    "Fobos",  # Luas de Marte
    "Deimos",
    "Amalteia",  # Luas de Júpiter
    "Io",
    "Europa",
    "Ganimedes",
    "Calisto",
    "Mimas",  # Luas de Saturno
    "Encélado",
    "Tétis",
    "Dione",
    "Reia",
    "Titã",
    "Hipérion",
    "Jápeto",
    "Febe",
    "Miranda",  # Luas de Urano
    "Ariel",
    "Umbriel",
    "Titânia",
    "Oberon",
    "Proteu",  # Luas de Netuno
    "Tritão",
    "Ceres",  # Planetas-anões
    "Plutão",
    "Haumea",
    "Makemake",
    "Éris",
    "Caronte",  # Lua de Plutão
    "Vesta",  # Asteroides e cometas relevantes
    "Palas",
    "Halley",
]

MASSAS: dict[str, float] = {
    "Sol": 1.0,
    "Mercúrio": 1.6601e-07,  # Planetas
    "Vênus": 2.4479e-06,
    "Terra": 3.0035e-06,
    "Marte": 3.2272e-07,
    "Júpiter": 0.00095457,
    "Saturno": 0.00028582,
    "Urano": 4.3657e-05,
    "Netuno": 5.1503e-05,
    "Lua": 3.694e-08,  # Lua da Terra
    "Fobos": 5.3604e-15,  # Luas de Marte
    "Deimos": 7.4238e-16,
    "Amalteia": 1.046e-12,  # Luas de Júpiter
    "Io": 4.4918e-08,
    "Europa": 2.4138e-08,
    "Ganimedes": 7.4525e-08,
    "Calisto": 5.4107e-08,
    "Mimas": 1.8855e-11,  # Luas de Saturno
    "Encélado": 5.4323e-11,
    "Tétis": 3.1052e-10,
    "Dione": 5.5093e-10,
    "Reia": 1.1599e-09,
    "Titã": 6.765e-08,
    "Hipérion": 2.7659e-12,
    "Jápeto": 9.0803e-10,
    "Febe": 4.17e-12,
    "Miranda": 3.2186e-11,  # Luas de Urano
    "Ariel": 6.2913e-10,
    "Umbriel": 6.412e-10,
    "Titânia": 1.7099e-09,
    "Oberon": 1.5469e-09,
    "Proteu": 2.2128e-11,  # Luas de Netuno
    "Tritão": 1.0757e-08,
    "Ceres": 4.719e-10,  # Planetas-anões
    "Plutão": 6.5528e-09,
    "Haumea": 2.0146e-09,
    "Makemake": 1.559e-09,
    "Éris": 8.3481e-09,
    "Caronte": 7.976e-10,  # Lua de Plutão
    "Vesta": 1.3029e-10,  # Asteroides e cometas relevantes
    "Palas": 1.0259e-10,
    "Halley": 1.1064e-16,
}

DENSIDADES: dict[str, float] = {
    "Sol": 1408.0,
    "Mercúrio": 5427.0,  # Planetas
    "Vênus": 5243.0,
    "Terra": 5514.0,
    "Marte": 3933.0,
    "Júpiter": 1326.0,
    "Saturno": 687.0,
    "Urano": 1271.0,
    "Netuno": 1638.0,
    "Lua": 3344.0,  # Lua da Terra
    "Fobos": 1876.0,  # Luas de Marte
    "Deimos": 1471.0,
    "Amalteia": 857.0,  # Luas de Júpiter
    "Io": 3528.0,
    "Europa": 3013.0,
    "Ganimedes": 1942.0,
    "Calisto": 1834.0,
    "Mimas": 1149.0,  # Luas de Saturno
    "Encélado": 1609.0,
    "Tétis": 984.0,
    "Dione": 1478.0,
    "Reia": 1236.0,
    "Titã": 1882.0,
    "Hipérion": 544.0,
    "Jápeto": 1088.0,
    "Febe": 1638.0,
    "Miranda": 1200.0,  # Luas de Urano
    "Ariel": 1592.0,
    "Umbriel": 1459.0,
    "Titânia": 1662.0,
    "Oberon": 1559.0,
    "Proteu": 1300.0,  # Luas de Netuno
    "Tritão": 2061.0,
    "Ceres": 2162.0,  # Planetas-anões
    "Plutão": 1854.0,
    "Haumea": 1885.0,
    "Makemake": 1700.0,
    "Éris": 2430.0,
    "Caronte": 1702.0,  # Lua de Plutão
    "Vesta": 3456.0,  # Asteroides e cometas relevantes
    "Palas": 2920.0,
    "Halley": 600.0,
}

PAIS: dict[str, str | None] = {
    "Sol": None,  # Sol
    "Mercúrio": "Sol",  # Planetas
    "Vênus": "Sol",
    "Terra": "Sol",
    "Marte": "Sol",
    "Júpiter": "Sol",
    "Saturno": "Sol",
    "Urano": "Sol",
    "Netuno": "Sol",
    "Lua": "Terra",  # Lua da Terra
    "Fobos": "Marte",  # Luas de Marte
    "Deimos": "Marte",
    "Amalteia": "Júpiter",  # Luas de Júpiter
    "Io": "Júpiter",
    "Europa": "Júpiter",
    "Ganimedes": "Júpiter",
    "Calisto": "Júpiter",
    "Mimas": "Saturno",  # Luas de Saturno
    "Encélado": "Saturno",
    "Tétis": "Saturno",
    "Dione": "Saturno",
    "Reia": "Saturno",
    "Titã": "Saturno",
    "Hipérion": "Saturno",
    "Jápeto": "Saturno",
    "Febe": "Saturno",
    "Miranda": "Urano",  # Luas de Urano
    "Ariel": "Urano",
    "Umbriel": "Urano",
    "Titânia": "Urano",
    "Oberon": "Urano",
    "Proteu": "Netuno",  # Luas de Netuno
    "Tritão": "Netuno",
    "Ceres": "Sol",  # Planetas-anões
    "Plutão": "Sol",
    "Haumea": "Sol",
    "Makemake": "Sol",
    "Éris": "Sol",
    "Caronte": "Plutão",  # Lua de Plutão
    "Vesta": "Sol",  # Asteroides e cometas relevantes
    "Palas": "Sol",
    "Halley": "Sol",
}

DISTANCIAS: dict[str, float] = {
    "Sol": 0.0,
    "Mercúrio": 0.38709927,  # Planetas
    "Vênus": 0.72333566,
    "Terra": 1.0,
    "Marte": 1.52371034,
    "Júpiter": 5.202887,
    "Saturno": 9.53667594,
    "Urano": 19.1891646,
    "Netuno": 30.0699228,
    "Lua": 0.00256955529,  # Lua da Terra
    "Fobos": 6.26746889e-05,  # Luas de Marte
    "Deimos": 0.000156840468,
    "Amalteia": 0.00121235683,  # Luas de Júpiter
    "Io": 0.00281955885,
    "Europa": 0.00448602642,
    "Ganimedes": 0.00715518206,
    "Calisto": 0.0125850722,
    "Mimas": 0.00124025829,  # Luas de Saturno
    "Encélado": 0.00159119912,
    "Tétis": 0.00196974729,
    "Dione": 0.00252289687,
    "Reia": 0.00352324533,
    "Titã": 0.00816769647,
    "Hipérion": 0.0100327631,
    "Jápeto": 0.0238027452,
    "Febe": 0.0865505634,
    "Miranda": 0.000868327867,  # Luas de Urano
    "Ariel": 0.00127608768,
    "Umbriel": 0.00177810017,
    "Titânia": 0.00291648536,
    "Oberon": 0.00390045659,
    "Proteu": 0.000786421621,  # Luas de Netuno
    "Tritão": 0.00237141744,
    "Ceres": 2.7675,  # Planetas-anões
    "Plutão": 39.482,
    "Haumea": 43.13,
    "Makemake": 45.43,
    "Éris": 67.864,
    "Caronte": 0.000130991169,  # Lua de Plutão
    "Vesta": 2.3615,  # Asteroides e cometas relevantes
    "Palas": 2.7722,
    "Halley": 17.834,
}

CORES: dict[str, Color] = {
    "Sol": Color(1.0, 0.9, 0.47),
    "Mercúrio": Color(0.63, 0.61, 0.59),  # Planetas
    "Vênus": Color(0.9, 0.78, 0.55),
    "Terra": Color(0.24, 0.43, 0.75),
    "Marte": Color(0.75, 0.35, 0.24),
    "Júpiter": Color(0.82, 0.67, 0.51),
    "Saturno": Color(0.9, 0.82, 0.59),
    "Urano": Color(0.67, 0.88, 0.9),
    "Netuno": Color(0.24, 0.35, 0.78),
    "Lua": Color(0.75, 0.75, 0.75),  # Lua da Terra
    "Fobos": Color(0.47, 0.41, 0.37),  # Luas de Marte
    "Deimos": Color(0.55, 0.49, 0.43),
    "Amalteia": Color(0.63, 0.35, 0.27),  # Luas de Júpiter
    "Io": Color(0.9, 0.82, 0.35),
    "Europa": Color(0.84, 0.78, 0.69),
    "Ganimedes": Color(0.59, 0.55, 0.51),
    "Calisto": Color(0.37, 0.33, 0.29),
    "Mimas": Color(0.78, 0.78, 0.78),  # Luas de Saturno
    "Encélado": Color(0.96, 0.97, 0.98),
    "Tétis": Color(0.84, 0.84, 0.82),
    "Dione": Color(0.82, 0.82, 0.8),
    "Reia": Color(0.78, 0.78, 0.76),
    "Titã": Color(0.84, 0.59, 0.24),
    "Hipérion": Color(0.67, 0.59, 0.51),
    "Jápeto": Color(0.55, 0.47, 0.39),
    "Febe": Color(0.31, 0.29, 0.29),
    "Miranda": Color(0.71, 0.71, 0.73),  # Luas de Urano
    "Ariel": Color(0.75, 0.75, 0.76),
    "Umbriel": Color(0.39, 0.39, 0.41),
    "Titânia": Color(0.67, 0.63, 0.61),
    "Oberon": Color(0.59, 0.53, 0.51),
    "Proteu": Color(0.43, 0.41, 0.41),  # Luas de Netuno
    "Tritão": Color(0.88, 0.8, 0.78),
    "Ceres": Color(0.51, 0.49, 0.47),  # Planetas-anões
    "Plutão": Color(0.84, 0.73, 0.59),
    "Haumea": Color(0.88, 0.88, 0.9),
    "Makemake": Color(0.75, 0.47, 0.35),
    "Éris": Color(0.92, 0.92, 0.92),
    "Caronte": Color(0.59, 0.55, 0.53),  # Lua de Plutão
    "Vesta": Color(0.67, 0.63, 0.59),  # Asteroides e cometas relevantes
    "Palas": Color(0.55, 0.53, 0.51),
    "Halley": Color(0.31, 0.31, 0.33),
}
