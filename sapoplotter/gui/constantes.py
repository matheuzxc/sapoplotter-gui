"""Constantes da interface: estilos de linha, marcadores, graficos e destinos."""
import re


# Estilo de linha = tipo de linha + marcador (combinados no formato do matplotlib, ex: "o--").
# (rotulo exibido, codigo matplotlib)
TIPOS_LINHA = [
    ("━ Solida", "-"),
    ("╍ Tracejada", "--"),
    ("━· Traco-ponto", "-."),
    ("┈ Pontilhada", ":"),
    ("Sem linha", ""),
]


# (rotulo exibido, codigo matplotlib, vazado?)
MARCADORES = [
    ("Nenhum", "", False),
    ("● Bolinha", "o", False),
    ("○ Bolinha vazada", "o", True),
    ("■ Quadrado", "s", False),
    ("□ Quadrado vazado", "s", True),
    ("▲ Triangulo", "^", False),
    ("△ Triangulo vazado", "^", True),
    ("▼ Triangulo p/ baixo", "v", False),
    ("▽ Triang. baixo vazado", "v", True),
    ("◀ Triangulo esquerda", "<", False),
    ("▶ Triangulo direita", ">", False),
    ("◆ Losango", "D", False),
    ("◇ Losango vazado", "D", True),
    ("♦ Losango fino", "d", False),
    ("⬟ Pentagono", "p", False),
    ("⬠ Pentagono vazado", "p", True),
    ("⬢ Hexagono", "h", False),
    ("⬡ Hexagono vazado", "h", True),
    ("⯃ Octogono", "8", False),
    ("★ Estrela", "*", False),
    ("☆ Estrela vazada", "*", True),
    ("✚ Mais (cheio)", "P", False),
    ("+ Mais", "+", False),
    ("✖ X (cheio)", "X", False),
    ("× X", "x", False),
    ("• Ponto", ".", False),
    ("| Barra vertical", "|", False),
    ("― Barra horizontal", "_", False),
    ("Y Tri p/ baixo", "1", False),
    ("⅄ Tri p/ cima", "2", False),
]


MARCADOR_POR_ROTULO = {r: (c, v) for r, c, v in MARCADORES}


LINHA_POR_ROTULO = dict(TIPOS_LINHA)


SENTINEL_NENHUM = "— nenhum —"


METRICAS_COLUNAS_PADRAO = ['Arquivo', 'Alvo (m)', 'J_IAE', 'J_ISE', 'J_ITAE', 'J_Energia', 'J_TV']


# Deve espelhar as larguras (fig_width_pt) setadas em SapoPlotterApp.aplicar_destino — usado
# apenas para exibir o chip "Destino: X · Ypt" no topo de cada pagina antes de gerar.
LARGURAS_POR_DESTINO = {'tcc': 455.0, 'artigo': 252.0, 'github': 600.0}


# ordem de cores sugeridas para as curvas de um grafico (1a = azul, 2a = vermelho: cores padrao historicas)
ORDEM_CORES_CURVAS = ['11', '12', '5', '9', '6', '7', '10', '3', '4', '14', '8', '1', '13']


TIPOS_MARCACAO = [("Linha horizontal (Y)", "h"), ("Linha vertical (X)", "v"), ("Ponto (X, Y)", "p")]


GRAFICOS_TEMPORAL = [("principal", "Grafico Principal"), ("controle", "Grafico de Controle"),
                     ("estimacao", "Grafico de Estimacao")]


RE_TEMPO = re.compile(r'^(t|tt|tm|time|tempo|timestamp|instante)'
                       r'(\s*[\[(]\s*(s|ms|seg|sec|segundos?)\s*[\])]|[_ ](s|ms|seg|sec))?$', re.IGNORECASE)
