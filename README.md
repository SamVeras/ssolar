# Simulação de Sistema Solar

Simulação aproximada do sistema solar incluindo os corpos orbitais mais relevantes (planetas, luas principais, alguns dos planetas-anões, além do Cometa Halley e a sonda Voyager 1).
É baseado em dados reais coletados pela interface web do [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/) da NASA, relativos à data 1/Dezembro/2026 às 00:00 UTC.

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

Botão esquerdo do mouse é utilizado para mover a câmera e selecionar corpos orbitais. O botão direito pode ser usado para criar 'réguas' para medir distâncias no plano XY. Utilize a roda do mouse para alterar o zoom da câmera, e Ctrl+Roda para alterar o campo de visão (FOV).

#### Teclas de atalho

| Tecla | Ação |
|:---|:---|
| `Esc` / `Q` | Sair da aplicação |
| `P` | Alternar projeção |
| `V` | Alternar modo de visualização |
| `Espaço` | Pausar / despausar simulação |
| `Números` | Alterar velocidade da simulação |
| `R` | Resetar câmera, zoom e FOV |
| `F` | Alternar foco no corpo selecionado |
| `G` | Alternar modo de grade |
| `E` | Alternar modo de eixos |
| `H` | Alternar modo de guias |
| `T` | Mostrar / ocultar trajetórias |
| `S` | Alternar modo de tamanho |
| `N` | Alternar modo de nomes |
| `Z` | Alternar modo de vetores |
| `B` | Mostrar / ocultar caixa delimitadora |
| `D` | Alternar cores de fundo e primeiro plano |
| `I` | Mostrar / ocultar interface |
| `Tab` | Selecionar próximo corpo |
| `F1` | Exibir esta ajuda no log do programa |

## Declaração de uso de LLM

Ferramentas utilizadas: **Claude (Anthropic)** e **ChatGPT (OpenAI)**.

Usos:
- Busca de bugs no código.
- Apoio na lógica de física orbital e de tempo (passo de integração `dt`, unidades astronômicas, conversões de unidade).
- Formatação dos dados do sistema solar coletados da internet.
- Verificação de que o comportamento da simulação está dentro do esperado fisicamente para o sistema solar.
- Escrita de mensagens de commit e de alguns comentários no código.

O restante do código foi escrito por mim.
