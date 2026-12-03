# Simulação de Sistema Solar

Simulação aproximada do sistema solar incluindo os corpos orbitais mais relevantes (planetas, luas
principais, alguns dos planetas-anões, além do Cometa Halley e a sonda Voyager 1). É baseado em
dados reais coletados pela interface web do [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/) da
NASA, relativos à data 1/Dezembro/2026 às 00:00 UTC.

## Execução

### 1. Pré-requisitos

- Python 3
- Bibliotecas do OpenGL e FreeGLUT

No Ubuntu/Debian:

```bash
sudo apt install python3 python3-venv python3-pip freeglut3-dev
```

### 2. Criar ambiente virtual

Na pasta do projeto:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Instalar dependências

```bash
pip install -r requirements.txt
```

### 4. Executar

```bash
python main.py
```
### 5. Controles

Botão esquerdo do mouse é utilizado para mover a câmera e selecionar corpos orbitais. O botão
direito pode ser usado para criar 'réguas' para medir distâncias no plano XY. Utilize a roda do
mouse para alterar o zoom da câmera, e Ctrl+Roda para alterar o campo de visão (FOV).

#### Teclas de atalho

| Tecla       | Ação                                     |
| :---------- | :--------------------------------------- |
| `Esc` / `Q` | Sair da aplicação                        |
| `P`         | Alternar projeção                        |
| `V`         | Alternar modo de visualização            |
| `Espaço`    | Pausar / despausar simulação             |
| `Números`   | Alterar velocidade da simulação          |
| `R`         | Resetar câmera, zoom e FOV               |
| `F`         | Alternar foco no corpo selecionado       |
| `G`         | Alternar modo de grade                   |
| `E`         | Alternar modo de eixos                   |
| `H`         | Alternar modo de guias                   |
| `T`         | Mostrar / ocultar trajetórias            |
| `S`         | Alternar modo de tamanho                 |
| `N`         | Alternar modo de nomes                   |
| `Z`         | Alternar modo de vetores                 |
| `B`         | Mostrar / ocultar caixa delimitadora     |
| `D`         | Alternar cores de fundo e primeiro plano |
| `I`         | Mostrar / ocultar interface              |
| `Tab`       | Selecionar próximo corpo                 |
| `F1`        | Exibir esta ajuda no log do programa     |

## Configurações e constantes

É possível alterar o comportamento da simulação modificando certas constantes nos arquivos
`constantes.py` e `fisica.py`. As constantes de `constantes.py` em geral dizem respeito à
visualização da simulação, e não a simulação em si, enquanto as constantes de `fisica.py` são
relacionadas ao comportamento físico e matemático da simulação.

Algumas das constantes mais relevantes incluem:

`AJUSTAR_DT_INSTAVEIS: bool`: verdadeira por padrão. Se ativa, o passo de integração é reduzido para
que o corpo de menor período orbital (como Fobos ou Deimos) tenha ao menos `PASSOS_MIN_ORBITA`
passos por órbita. Se desativada, esses corpos são descartados e o passo padrão é mantido. Passos
menores deixam a simulação mais lenta em velocidades altas.

`PASSOS_POR_ANO: int`: passos de integração por ano simulado, escolhido em `PASSOS_POR_ANO_LISTA`
(por exemplo, `"6h"` = 1461). Define o passo padrão `DT = 1 / PASSOS_POR_ANO`. Passos menores são
mais precisos, mas mais caros.

`PASSOS_MIN_ORBITA: int`: mínimo de passos por órbita para um corpo ser simulado com precisão.
Abaixo disso a órbita fica instável (Deimos escapa de Marte com passos de 6 h). Com 100 e `dt` de 6
h, o menor período suportado é 25 dias.

`TRAJETORIA_MAX: int`: máximo de pontos guardados na trajetória de cada corpo. Os mais antigos são
descartados, então só o trecho recente é exibido.

`TRAJETORIA_MIN_DIST: float`: distância mínima (UA) entre pontos consecutivos da trajetória. Evita
pontos quase idênticos em velocidades baixas.

## Declaração de uso de LLM

Ferramentas utilizadas: **Claude (Anthropic)** e **ChatGPT (OpenAI)**.

Usos:
- Busca de bugs no código.
- Apoio na lógica de física orbital e de tempo (passo de integração `dt`, unidades astronômicas,
  conversões de unidade).
- Formatação dos dados do sistema solar coletados da internet.
- Verificação de que o comportamento da simulação está dentro do esperado fisicamente para o sistema
  solar.
- Escrita de mensagens de commit e de alguns comentários no código.

O restante do código foi escrito por mim.

## Adicionando corpos orbitais

Para extender o projeto com novos corpos orbitais, é necessário criar uma nova entrada no arquivo
`sistema_solar_jpl.py` em um de seus dicionários (`ESTRELAS`, `PLANETAS`, `PLANETAS_ANAOS`, `LUAS`,
`COMETAS` ou `SONDAS`):

```Python
...
    "Terra": {
        "massa": 5.97217,     # x10^24kg
        "densidade": 5.5134,  # g cm^3
        "raio": 6378.1366,    # km
        "periodo": 1.0000174, # anos
        "posição": (3.627354225881210e-01, 9.170542699925136e-01, -5.872375294198068e-05),    # UA
        "velocidade": (-1.627485433351427e-02, 6.268918085983133e-03, 3.259688997559935e-07), # UA/dia
    },
...
```

**Notas**: é importante atentar-se às unidades de medida corretas. As unidades utilizadas
internamente pelo projeto e as providenciadas pelas fontes on-line (JPL Horizons, Wikipedia, etc.)
não são necessariamente as mesmas.

| Medida     | Unidades do `sistema_solar_jpl.py` | Unidades de Projeto |
| ---------- | ---------------------------------- | ------------------- |
| Massa      | x10^24 kg                          | Massa Solar         |
| Densidade  | g*cm^3                             | kg*m^3              |
| Distância  | km                                 | Unidade Astronômica |
| Velocidade | UA/dia                             | UA/ano              |
| Período    | anos                               | anos                |

Na [interface Web do JPL Horizons](https://ssd.jpl.nasa.gov/horizons/app.html#/):

Para conseguir dados como massa, densidade, raio e período orbital:

1. **Ephemeris Type**: Observer Table
2. **Target Body**: o corpo orbital especificado
3. **Observer Location**: Sun (body center) [*utilize o atalho @10 para encontrar facilmente*]
4. **Time Specification**: 2026-12-01 00:00 UT [*mude 'Specify time span' para 'Specify list of
   times' e adicione a data `2026-12-01 00:00` à lista*]
5. **Table Settings**: defaults

Para encontrar os vetores de posição e velocidade, utilize as mesmas opções da Observer Table, exceto:
1. **Ephemeris Type**: Vector Table
5. **Table Settings**: mude a opção 'Output units' para 'au and days'
