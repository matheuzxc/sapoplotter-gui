"""Configuracao global do motor (CONFIG), presets de cores/legendas e estilo do matplotlib."""
import matplotlib.pyplot as plt


CORES_PRESET = {
    '1': ('Vermelho Tijolo', '#CB4154'),
    '2': ('Vermelho Escuro', '#8B0000'),
    '3': ('Carmesim', '#DC143C'),
    '4': ('Azul Meia-Noite', '#191970'),
    '5': ('Azul Aço', '#4682B4'),
    '6': ('Verde Floresta', '#228B22'),
    '7': ('Índigo', '#4B0082'),
    '8': ('Cinza Escuro', '#696969'),
    '9': ('Laranja Queimado', '#CC5500'),
    '10': ('Dourado', '#DAA520'),
    '11': ('Azul Claro', '#027EBE'),
    '12': ('Vermelho Padrao', '#A70100'),
    '13': ('Preto Matte', '#121212'),
    '14': ('Laranja Neon', '#F75900')
}


LEGENDAS_PRESET = {
    '1': r'\mathrm{MPC}',
    '2': r'\mathrm{PI}',
    '3': r'r',
    '4': r'\hat{v}_b',
    '5': r'\hat{v}_w',
    '6': r'\tilde{h}',
    '7': r'\hat{h}',
    '8': r'v \,/\, \text{m} \cdot \text{s}^{-1}',
    '9': r't \,/\, \text{s}',
    '10': r'h \,/\, \text{m}',
    '11': r'u \,/\, \text{V}',
    '12': r'\mathrm{MPC}_{\hat{d}}',
    '13': r'\mathrm{MPC}_{\hat{d}=0}',
    '14': r'J_{\mathrm{IAE}} \,/\, \text{m} \cdot \text{s}',
    '15': r'J_{\mathrm{ISE}} \,/\, \text{m}^2 \cdot \text{s}',
    '16': r'J_{\mathrm{ITAE}} \,/\, \text{m} \cdot \text{s}^2',
    '17': r'J_{\mathrm{Energia}} \,/\, \text{V}^2 \cdot \text{s}',
    '18': r'J_{\mathrm{TV}} \,/\, \text{V}',
}


CONFIG = {
    "fig_width_pt": 252.0,
    "fig_width_2col_pt": 516.0,
    "font_size": 10,
    "line_width": 1.2,
    # Proporcao altura/largura (fh = fw * razao) conforme o numero de graficos
    # empilhados (1/2/3 = principal [+ controle] [+ estimacao]) e o numero de
    # colunas do documento. Sobrescrevivel (ex: pela GUI, por destino).
    "fh_ratios": {
        '1': {1: 0.55, 2: 1.15, 3: 1.15},
        '2': {1: 0.55, 2: 0.8, 3: 0.85},
    },
}


def configurar_estilo(fonte="serif", preamble=r"\usepackage{amsmath}"):
    plt.rcParams.update({
        "text.usetex": True,
        "font.family": fonte,
        "font.size": CONFIG["font_size"],
        "axes.labelsize": CONFIG["font_size"],
        "legend.fontsize": CONFIG["font_size"],
        "xtick.labelsize": CONFIG["font_size"],
        "ytick.labelsize": CONFIG["font_size"],
        "axes.titlesize": CONFIG["font_size"],
        "text.latex.preamble": preamble
    })
