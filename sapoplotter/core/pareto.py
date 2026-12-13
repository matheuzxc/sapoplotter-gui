"""Motor do diagrama de Pareto (trade-off entre duas metricas)."""
import matplotlib.pyplot as plt
import numpy as np

from sapoplotter.core.config import CONFIG
from sapoplotter.core.formatacao import aplicar_separador_decimal


def criar_plot_pareto(df, cx, cy, clabel, obj_x, obj_y, cores, labels):
    """Motor puro: calcula a fronteira de Pareto e monta a figura. Retorna (fig, pareto_front_idx)."""
    X_val = df[cx].values * (1 if obj_x == 'min' else -1)
    Y_val = df[cy].values * (1 if obj_y == 'min' else -1)

    idx_sorted = np.lexsort((Y_val, X_val))
    pareto_front_idx = []
    min_y = float('inf')
    for i in idx_sorted:
        if Y_val[i] < min_y:
            pareto_front_idx.append(i)
            min_y = Y_val[i]

    fw = CONFIG["fig_width_pt"] / 72.27
    razao = CONFIG.get("fh_ratios", {}).get('1', {}).get(1, 0.55)
    fig, ax = plt.subplots(figsize=(fw, fw * razao))

    c_pontos = cores['c_pontos']
    c_pareto = cores['c_pareto']

    for i in range(len(df)):
        cor = c_pareto if i in pareto_front_idx else c_pontos
        s_tamanho = 70 if i in pareto_front_idx else 40
        ax.scatter(df.iloc[i][cx], df.iloc[i][cy], color=cor, zorder=3, s=s_tamanho, alpha=0.9)

        if clabel and clabel in df.columns:
            texto_orig = str(df.iloc[i][clabel]).lower()
            if 'pi' in texto_orig:
                texto = r"PI"
            elif 'com_d' in texto_orig:
                texto = r"MPC com D"
            elif 'sem_d' in texto_orig or 'mpc' in texto_orig:
                texto = r"MPC"
            else:
                texto = str(df.iloc[i][clabel]).replace('.csv', '').replace('dados_', '').replace('_', ' ')
            ax.annotate(texto, (df.iloc[i][cx], df.iloc[i][cy]), xytext=(5, 5), textcoords='offset points', fontsize=CONFIG['font_size']-2)

    pf_df = df.iloc[pareto_front_idx].sort_values(by=cx)

    step_dir = 'post'
    if obj_x == 'min' and obj_y == 'max': step_dir = 'pre'
    elif obj_x == 'max' and obj_y == 'min': step_dir = 'pre'
    elif obj_x == 'max' and obj_y == 'max': step_dir = 'post'

    ax.step(pf_df[cx], pf_df[cy], where=step_dir, color=c_pareto, linestyle='--', linewidth=CONFIG['line_width'], zorder=1)

    if labels.get('titulo'): ax.set_title(labels['titulo'], pad=15)
    ax.set_xlabel(labels['lx'], labelpad=8)
    ax.set_ylabel(labels['ly'], labelpad=8)

    ax.grid(True, linestyle='--', alpha=0.5)

    import matplotlib.lines as mlines
    l_pareto = mlines.Line2D([], [], color=c_pareto, marker='o', linestyle='--', markersize=7, label='Ótimo de Pareto')
    l_sub = mlines.Line2D([], [], color=c_pontos, marker='o', linestyle='None', markersize=6, label='Subótimo')
    ax.legend(handles=[l_pareto, l_sub], loc='best', frameon=True, edgecolor='black')

    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    aplicar_separador_decimal(fig)
    plt.tight_layout()
    return fig, pareto_front_idx
