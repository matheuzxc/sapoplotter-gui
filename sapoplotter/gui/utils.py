"""Funcoes auxiliares da interface: leitura de campos, textos LaTeX e dialogos."""
from tkinter import filedialog

from sapoplotter.gui.constantes import RE_TEMPO, SENTINEL_NENHUM


def cor_contraste(hexv):
    try:
        h = hexv.lstrip('#')
        if len(h) != 6: return "#ffffff"
        r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
        luminancia = 0.299 * r + 0.587 * g + 0.114 * b
        return "#111111" if luminancia > 150 else "#f5f5f5"
    except Exception:
        return "#ffffff"


def envolver_math(txt):
    txt = (txt or "").strip()
    return f"${txt}$" if txt else ""


def texto_seguro_latex(txt):
    """Prepara um texto 'cru' (ex: nome de coluna) para ser usado dentro de $...$.

    Nomes de coluna costumam ter '_' (subscrito indesejado em modo matematico) e
    espacos (colapsados em modo matematico). Envolver em \\text{} com o '_' escapado
    preserva a aparencia de texto normal.
    """
    txt = str(txt).strip() if txt is not None else ""
    if not txt:
        return txt
    escapado = txt.replace('_', r'\_')
    return fr"\text{{{escapado}}}"


def parse_int(entry, padrao=0):
    v = entry.get().strip()
    try:
        return int(v) if v else padrao
    except ValueError:
        return padrao


def parse_float(entry, padrao):
    v = entry.get().strip()
    try:
        return float(v) if v else padrao
    except ValueError:
        return padrao


def parse_limites(e_min, e_max):
    """(min, max) dos campos; um lado vazio vira None (automatico). Ambos vazios -> None."""
    def num(e):
        txt = e.get().strip().replace(',', '.')
        try:
            return float(txt) if txt else None
        except ValueError:
            return None
    lim = (num(e_min), num(e_max))
    return None if lim == (None, None) else lim


def valor_opcional(combo):
    v = combo.get().strip()
    return v if v and v != SENTINEL_NENHUM else None


def escolher_arquivo(multiplos=False):
    filtros = [("Dados (CSV/TXT/DAT)", "*.csv *.txt *.dat"), ("Todos os arquivos", "*.*")]
    if multiplos:
        return filedialog.askopenfilenames(title="Selecionar arquivos", filetypes=filtros)
    return filedialog.askopenfilename(title="Selecionar arquivo", filetypes=filtros)


def parece_tempo(nome):
    """Pelo nome: 't', 'time', 'tempo', 't_ms', 'Tempo (s)', 'time [ms]'... (nao 'rho', 't_ac')."""
    return bool(RE_TEMPO.match(str(nome).strip()))
