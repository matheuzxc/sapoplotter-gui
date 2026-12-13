"""Motor do grafico de serie temporal (principal + controle + estimacao)."""
import matplotlib.pyplot as plt

from sapoplotter.core.anotacoes import adicionar_label_flutuante, desenhar_marcacao, kwargs_marcador, marcar_estabilizacao, valor_estabilizacao
from sapoplotter.core.config import CONFIG
from sapoplotter.core.formatacao import aplicar_separador_decimal, formatar_eixo, rotular_menores_log


def criar_plot_temporal(df1, df2, x1, y1, x2, y2, col_ref, labels, estilos, cores, pcts, offsets, ylim=None, ylim_ctrl=None, ylim_est=None, grid_on=True, estilo_legenda='flutuante', y1_ctrl=None, y2_ctrl=None, label_y_ctrl=None, y1_est=None, y2_est=None, label_y_est=None, num_cols='1', highlights=None, orientacao_legenda='vertical', pos_legendas=None, curvas_extras=None, fontes=None, xscale='linear', yscales=None, xlim=None, marcacoes=None):
    """Motor puro: monta e retorna a figura (sem plt.show()/input de export). Usado pela CLI e pela GUI.

    curvas_extras: {'principal'|'controle'|'estimacao': [curva, ...]} com N curvas adicionais por
    grafico. Cada curva e um dict: {'fonte': 1|2 (df1/df2), 'col', 'cor', 'estilo', 'n_marcadores',
    'lw', 'label', 'ms' (tam. marcador), 'vazado'}. Um grafico de controle/estimacao passa a existir tambem quando so tem extras.

    fontes: {id: (df, coluna_x)} com N arquivos; quando dado, 'fonte' de cada curva e um id desse dict
    (em vez de 1|2 -> df1|df2) e o intervalo do eixo X cobre todas as fontes.

    xscale / yscales ({'principal'|'controle'|'estimacao': 'linear'|'log'}): escala de cada eixo.
    xlim: (min, max) do eixo X (None num lado = automatico). marcacoes: [{'grafico', 'tipo', ...}].
    """
    curvas_extras = curvas_extras or {}

    tem_ctrl = bool(y1_ctrl) or bool(curvas_extras.get('controle'))
    tem_est = bool(y1_est) or bool(curvas_extras.get('estimacao'))
    num_axes = 1 + int(tem_ctrl) + int(tem_est)
    
    chave_cols = '2' if str(num_cols) == '2' else '1'
    razoes_padrao = {'1': {1: 0.55, 2: 1.15, 3: 1.15}, '2': {1: 0.55, 2: 0.8, 3: 0.85}}
    razoes = CONFIG.get("fh_ratios", razoes_padrao).get(chave_cols, razoes_padrao[chave_cols])
    razao = razoes.get(num_axes, razoes_padrao[chave_cols].get(num_axes, 0.55))
    if chave_cols == '2':
        fw = CONFIG["fig_width_2col_pt"] / 72.27
    else:
        fw = CONFIG["fig_width_pt"] / 72.27
    fh = fw * razao
    
    if num_axes == 3:
        fig, (ax1, ax2, ax3) = plt.subplots(3, 1, sharex=True, gridspec_kw={'height_ratios': [1.5, 1, 1]}, figsize=(fw, fh))
        ax_ctrl, ax_est = ax2, ax3
    elif num_axes == 2:
        fig, (ax1, ax_extra) = plt.subplots(2, 1, sharex=True, gridspec_kw={'height_ratios': [2.5, 1]}, figsize=(fw, fh))
        ax_ctrl = ax_extra if tem_ctrl else None
        ax_est = ax_extra if tem_est else None
    else:
        fig, ax1 = plt.subplots(figsize=(fw, fh))
        ax_ctrl = ax_est = None

    yscales = yscales or {}
    x_log = xscale == 'log'
    eixos_y = [(ax1, 'principal'), (ax_ctrl, 'controle'), (ax_est, 'estimacao')]
    eixos_y = [(ax, nome) for ax, nome in eixos_y if ax is not None]
    if x_log:
        ax1.set_xscale('log')  # sharex: vale para todos os subplots
    for ax, nome in eixos_y:
        if yscales.get(nome) == 'log':
            ax.set_yscale('log')

    def ncol_legenda(n):  # horizontal = todos os itens lado a lado numa unica linha
        return max(1, n) if orientacao_legenda == 'horizontal' else 1

    def legenda_caixa(ax, nome, *args, n):
        # ancora no canto inferior direito do eixo + deslocamento (dx, dy) em fracao do eixo
        dx, dy = (pos_legendas or {}).get(nome, (0.0, 0.0))
        leg = ax.legend(*args, loc='lower right', bbox_to_anchor=(1 + dx, dy), ncol=ncol_legenda(n),
                        frameon=True, fancybox=False, edgecolor='black')
        leg.set_gid(nome)
        return leg

    def plotar_extras(ax, nome):
        """Plota as N curvas adicionais do grafico `nome` (labels flutuantes espalhados ao longo de X)."""
        for i, c in enumerate(curvas_extras.get(nome) or []):
            if fontes is not None:
                dfe, xe = fontes.get(c.get('fonte'), (None, None))
            elif c.get('fonte') == 2:
                dfe, xe = df2, x2
            else:
                dfe, xe = df1, x1
            if dfe is None: continue
            col = c.get('col')
            if not col or col not in dfe.columns: continue
            n = int(c.get('n_marcadores') or 0)
            cor = c.get('cor') or None
            lbl = fr"${c['label']}$" if c.get('label') else None
            linha, = ax.plot(dfe[xe], dfe[col], c.get('estilo') or '-', color=cor,
                             linewidth=c.get('lw') or CONFIG.get("line_width1", 1.2),
                             markevery=max(1, len(dfe) // n) if n > 0 else None, zorder=2, label=lbl,
                             **kwargs_marcador(c))
            if c.get('estab'):
                v = valor_estabilizacao(dfe[col], c.get('estab_pct', 5.0))
                if v is not None:
                    marcar_estabilizacao(ax, v, linha.get_color())
            if estilo_legenda == 'flutuante' and lbl:
                pct = 0.2 + 0.6 * ((i * 0.37 + 0.15) % 1.0)
                adicionar_label_flutuante(ax, dfe[xe], dfe[col], lbl, linha.get_color(), pct,
                                          15, 12 if i % 2 == 0 else -12)

    c_ref = cores.get('c_ref', '#CB4154')
    c_u1 = cores.get('c_u1') or cores['c1']
    c_u2 = cores.get('c_u2') or (cores.get('c2') if cores.get('c2') else '#A70100')
    c_e1 = cores.get('c_e1') or cores['c1']
    c_e2 = cores.get('c_e2') or (cores.get('c2') if cores.get('c2') else '#A70100')

    # --- GRAFICO SUPERIOR ---
    if labels.get('titulo'):
        ax1.set_title(labels['titulo'], pad=15)

    tem_ref = bool(col_ref) and df1 is not None and col_ref in df1.columns
    if tem_ref:
        lbl_ref_fmt = fr"${labels.get('lbl_ref')}$" if labels.get('lbl_ref') else None
        ax1.plot(df1[x1], df1[col_ref], '--', color=c_ref, linewidth=1.0, zorder=1, label=lbl_ref_fmt)

    lbl_c1_fmt = fr"${labels['lbl_c1']}$" if labels.get('lbl_c1') else None
    if y1:
        mk1 = max(1, len(df1) // estilos['n_markers1']) if estilos['n_markers1'] > 0 else len(df1)
        ax1.plot(df1[x1], df1[y1], estilos['est1'], color=cores['c1'],
                 linewidth=CONFIG.get("line_width1", 1.2), markersize=4,
                 markevery=mk1 if estilos['n_markers1'] > 0 else None, zorder=2, label=lbl_c1_fmt)

    lbl_c2_fmt = None
    if df2 is not None and y2:
        lbl_c2_fmt = fr"${labels['lbl_c2']}$" if labels.get('lbl_c2') else None
        mk2 = max(1, len(df2) // estilos['n_markers2']) if estilos['n_markers2'] > 0 else len(df2)
        ax1.plot(df2[x2], df2[y2], estilos['est2'], color=cores['c2'], 
                 linewidth=CONFIG.get("line_width2", 1.2), markersize=4, 
                 markevery=mk2 if estilos['n_markers2'] > 0 else None, zorder=2, label=lbl_c2_fmt)

    plotar_extras(ax1, 'principal')

    if estilo_legenda == 'flutuante':
        if y1 and labels.get('lbl_c1'):
            adicionar_label_flutuante(ax1, df1[x1], df1[y1], lbl_c1_fmt, cores['c1'], pcts['p1'], offsets['ox1'], offsets['oy1'])
        if df2 is not None and y2 and labels.get('lbl_c2'):
            adicionar_label_flutuante(ax1, df2[x2], df2[y2], lbl_c2_fmt, cores['c2'], pcts['p2'], offsets['ox2'], offsets['oy2'])
        if tem_ref and labels.get('lbl_ref'):
            adicionar_label_flutuante(ax1, df1[x1], df1[col_ref], lbl_ref_fmt, c_ref, 0.15, 0, 15)
    else:
        handles, leg_labels = ax1.get_legend_handles_labels()
        if handles:
            legenda_caixa(ax1, 'principal', n=len(handles))

    ax1.set_ylabel(labels['ly'], labelpad=10)
    fmt_str = f'%.{CONFIG.get("n_decimais", 3)}f'
    if grid_on: ax1.grid(True, linestyle='--', linewidth=0.5, alpha=0.3)
    ax1.spines['top'].set_visible(False)
    ax1.spines['right'].set_visible(False)
    
    pares = list(fontes.values()) if fontes is not None else [(df1, x1), (df2, x2)]
    faixas = []
    for d, x in pares:
        if d is None or not x or d.empty: continue
        xs = d[x][d[x] > 0] if x_log else d[x]  # log: so valores positivos
        if not xs.empty: faixas.append((xs.min(), xs.max()))
    if faixas:
        ax1.set_xlim(left=min(f[0] for f in faixas), right=max(f[1] for f in faixas))
    if xlim and any(v is not None for v in xlim):
        ax1.set_xlim(*xlim)
    if ylim: ax1.set_ylim(ylim)

    # --- GRAFICO DO MEIO (CONTROLE) ---
    if tem_ctrl:
        lbl_u1, lbl_u2 = (labels.get('lbl_u1') or '').strip(), (labels.get('lbl_u2') or '').strip()
        if y1_ctrl:
            mk_u1 = max(1, len(df1) // estilos['n_markers_u1']) if estilos['n_markers_u1'] > 0 else len(df1)
            ax_ctrl.plot(df1[x1], df1[y1_ctrl], estilos['est_u1'], color=c_u1,
                     linewidth=CONFIG.get("line_width1", 1.2), markersize=4,
                     markevery=mk_u1 if estilos['n_markers_u1'] > 0 else None,
                     label=fr"${lbl_u1}$" if lbl_u1 else None)

        if df2 is not None and y2_ctrl:
            mk_u2 = max(1, len(df2) // estilos['n_markers_u2']) if estilos['n_markers_u2'] > 0 else len(df2)
            ax_ctrl.plot(df2[x2], df2[y2_ctrl], estilos['est_u2'], color=c_u2,
                     linewidth=CONFIG.get("line_width2", 1.2), markersize=4,
                     markevery=mk_u2 if estilos['n_markers_u2'] > 0 else None,
                     label=fr"${lbl_u2}$" if lbl_u2 else None)

        plotar_extras(ax_ctrl, 'controle')

        ax_ctrl.set_ylabel(label_y_ctrl, labelpad=10)
        if not tem_est:
            ax_ctrl.set_xlabel(labels['lx'], labelpad=8)

        if estilo_legenda == 'caixa':
            handles, _ = ax_ctrl.get_legend_handles_labels()
            if handles: legenda_caixa(ax_ctrl, 'controle', n=len(handles))
        elif estilo_legenda == 'flutuante':
            if y1_ctrl and lbl_u1: adicionar_label_flutuante(ax_ctrl, df1[x1], df1[y1_ctrl], fr"${lbl_u1}$", c_u1, 0.8, 15, 10)
            if df2 is not None and y2_ctrl and lbl_u2:
                adicionar_label_flutuante(ax_ctrl, df2[x2], df2[y2_ctrl], fr"${lbl_u2}$", c_u2, 0.5, 15, -15)

        if grid_on: ax_ctrl.grid(True, linestyle='--', linewidth=0.5, alpha=0.3)
        ax_ctrl.spines['top'].set_visible(False)
        ax_ctrl.spines['right'].set_visible(False)
        if ylim_ctrl: ax_ctrl.set_ylim(ylim_ctrl)

    # --- GRAFICO INFERIOR (ESTIMACAO) ---
    if tem_est:
        lbl_e1, lbl_e2 = (labels.get('lbl_e1') or '').strip(), (labels.get('lbl_e2') or '').strip()
        if y1_est:
            mk_e1 = max(1, len(df1) // estilos['n_markers_e1']) if estilos['n_markers_e1'] > 0 else len(df1)
            ax_est.plot(df1[x1], df1[y1_est], estilos['est_e1'], color=c_e1,
                     linewidth=CONFIG.get("line_width1", 1.2), markersize=4,
                     markevery=mk_e1 if estilos['n_markers_e1'] > 0 else None,
                     label=fr"${lbl_e1}$" if lbl_e1 else None)

        if df2 is not None and y2_est:
            mk_e2 = max(1, len(df2) // estilos['n_markers_e2']) if estilos['n_markers_e2'] > 0 else len(df2)
            ax_est.plot(df2[x2], df2[y2_est], estilos['est_e2'], color=c_e2,
                     linewidth=CONFIG.get("line_width2", 1.2), markersize=4,
                     markevery=mk_e2 if estilos['n_markers_e2'] > 0 else None,
                     label=fr"${lbl_e2}$" if lbl_e2 else None)

        plotar_extras(ax_est, 'estimacao')

        ax_est.set_ylabel(label_y_est, labelpad=10)
        ax_est.set_xlabel(labels['lx'], labelpad=8)

        if estilo_legenda == 'caixa':
            handles, _ = ax_est.get_legend_handles_labels()
            if handles: legenda_caixa(ax_est, 'estimacao', n=len(handles))
        elif estilo_legenda == 'flutuante':
            if y1_est and lbl_e1: adicionar_label_flutuante(ax_est, df1[x1], df1[y1_est], fr"${lbl_e1}$", c_e1, 0.8, 15, 10)
            if df2 is not None and y2_est and lbl_e2:
                adicionar_label_flutuante(ax_est, df2[x2], df2[y2_est], fr"${lbl_e2}$", c_e2, 0.5, 15, -15)

        if grid_on: ax_est.grid(True, linestyle='--', linewidth=0.5, alpha=0.3)
        ax_est.spines['top'].set_visible(False)
        ax_est.spines['right'].set_visible(False)
        if ylim_est: ax_est.set_ylim(ylim_est)

    axes_por_nome = {'principal': ax1, 'controle': ax_ctrl, 'estimacao': ax_est}
    for m in marcacoes or []:
        ax_m = axes_por_nome.get(m.get('grafico'))
        if ax_m is not None:
            desenhar_marcacao(ax_m, m)

    # formatacao dos ticks por escala (depois dos limites finais)
    for ax, nome in eixos_y:
        log = yscales.get(nome) == 'log'
        formatar_eixo(ax.yaxis, log, fmt_str)
        if log: rotular_menores_log(ax.yaxis, ax.get_ylim())
    if x_log:
        for ax, _ in eixos_y:
            formatar_eixo(ax.xaxis, True, None)
        rotular_menores_log(ax1.xaxis, ax1.get_xlim())

    if highlights:
        for (hl_start, hl_end, hl_color, hl_alpha) in highlights:
            ax1.axvspan(hl_start, hl_end, color=hl_color, alpha=hl_alpha, zorder=0)
            if tem_ctrl: ax_ctrl.axvspan(hl_start, hl_end, color=hl_color, alpha=hl_alpha, zorder=0)
            if tem_est: ax_est.axvspan(hl_start, hl_end, color=hl_color, alpha=hl_alpha, zorder=0)

    if not tem_ctrl and not tem_est:
        ax1.set_xlabel(labels['lx'], labelpad=8)

    aplicar_separador_decimal(fig)
    plt.tight_layout()
    return fig
