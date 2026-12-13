"""Fluxo de terminal: serie temporal (grafico multiplo)."""
import matplotlib.pyplot as plt

from sapoplotter.cli.entrada import GoBackException, inp, sel_cor, sel_leg
from sapoplotter.core.config import CONFIG, configurar_estilo
from sapoplotter.core.dados import carregar_dados, normalizar_tempo
from sapoplotter.core.exportacao import exportar_figura
from sapoplotter.core.temporal import criar_plot_temporal


def criar_plot_multiplo(*args, **kwargs):
    """Wrapper interativo (CLI): monta a figura, exibe e pergunta se deve exportar."""
    fig = criar_plot_temporal(*args, **kwargs)
    plt.show()

    print("\n[PASSO 5] EXPORTAR GRAFICO")
    nome_base = inp("Nome do arquivo (sem extensao) [Enter para descartar]", "")
    if exportar_figura(fig, nome_base):
        print(f"Sucesso! {nome_base}.pdf e {nome_base}.svg salvos.")
    return fig


def sapoplotter_duplo():
    print("\n=== SAPOPLOTTER: GERADOR DE GRAFICOS PADRAO ===")
    print("Dica: Digite '<' ou 'c+o' e de Enter em qualquer pergunta para voltar.")
    
    # variaveis de estado
    destino = 'tcc'
    num_cols = '1'
    arq1, arq2 = "", ""
    df1, df2 = None, None
    x1, y1 = "", ""
    x2, y2 = "", ""
    col_ref = ""
    quer_ctrl, y1_ctrl, y2_ctrl, label_y_ctrl = 'n', None, None, None
    quer_est, y1_est, y2_est, label_y_est = 'n', None, None, None
    df1_base, df2_base = None, None
    offset_str = ""
    quer_recortar = "n"
    quer_zerar = "s"
    xmin, xmax = "", ""
    ylim, ylim_ctrl, ylim_est = None, None, None
    lw_str = "1.2"
    est1, est2 = "-", "--"
    n_m1, n_m2 = 0, 0
    est_u1, est_u2, n_mu1, n_mu2 = "-", "--", 0, 0
    est_e1, est_e2, n_me1, n_me2 = "-", "--", 0, 0
    c1, c2, c_ref = '#027EBE', '#A70100', '#666666'
    c_u1, c_u2 = "", ""
    c_e1, c_e2 = "", ""
    titulo, lx, ly, lc1, lc2, l_ref = "", "", "", "", "", ""
    lbl_u1, lbl_u2 = "", ""
    lbl_e1, lbl_e2 = "", ""
    tipo_legenda = 'f'
    hl_list = []
    
    pc = 0
    history = []
    
    while True:
        try:
            if pc == 0:
                print("\n[PASSO 0] DESTINO DO GRAFICO")
                destino = inp("O grafico eh para [artigo], [tcc], [slides] ou [github]?", "tcc").lower()
                if destino == 'tcc':
                    CONFIG["fig_width_pt"] = 455.0
                    CONFIG["fig_width_2col_pt"] = 455.0
                    CONFIG["font_size"] = 12
                    configurar_estilo("serif", r"\usepackage{amsmath}\usepackage{mathptmx}")
                elif destino == 'slides':
                    CONFIG["fig_width_pt"] = 700.0
                    CONFIG["fig_width_2col_pt"] = 700.0
                    CONFIG["font_size"] = 16
                    configurar_estilo("sans-serif", r"\usepackage{amsmath}\usepackage{mathptmx}")
                elif destino == 'github':
                    CONFIG["fig_width_pt"] = 600.0
                    CONFIG["fig_width_2col_pt"] = 800.0
                    CONFIG["font_size"] = 14
                    configurar_estilo("sans-serif", r"\usepackage{amsmath}\usepackage{mathptmx}")
                else:
                    CONFIG["fig_width_pt"] = 252.0
                    CONFIG["fig_width_2col_pt"] = 516.0
                    CONFIG["font_size"] = 10
                    configurar_estilo("serif", r"\usepackage{amsmath}")
            
            elif pc == 1:
                num_cols = inp("O grafico vai ocupar [1] ou [2] colunas?", "1")
            
            elif pc == 2:
                arq1 = inp("Arquivo 1")
                df1 = carregar_dados(arq1)
                x1 = df1.columns[0]
            
            elif pc == 3:
                arq2 = inp("Arquivo 2 [Vazio para apenas um]")
                df2 = carregar_dados(arq2) if arq2 else None
            
            elif pc == 4:
                y1 = inp(f"Y (Arq 1) {list(df1.columns)}")
            
            elif pc == 5:
                if df2 is not None:
                    x2 = df2.columns[0]
                    y2 = inp(f"Y (Arq 2) {list(df2.columns)}")
            
            elif pc == 6:
                col_ref = inp("Referencia (Arq 1) [Enter pular]")
                if col_ref and col_ref not in df1.columns: col_ref = ""
            
            elif pc == 7:
                print("\n[PASSO 1.1] SINAL DE CONTROLE (OPCIONAL)")
                quer_ctrl = inp("Plotar sinal de controle (eixo do meio)? (s/n)", "n").lower()
            
            elif pc == 8:
                if quer_ctrl == 's':
                    y1_ctrl = inp(f"Coluna Controle (Arq 1)")
            
            elif pc == 9:
                if quer_ctrl == 's' and df2 is not None:
                    y2_ctrl = inp(f"Coluna Controle (Arq 2)")
            
            elif pc == 10:
                if quer_ctrl == 's':
                    label_y_ctrl = sel_leg(r"Eixo Y Controle", r"$u \,/\, \text{V}$", math=True)
            
            elif pc == 11:
                print("\n[PASSO 1.2] SINAL DE ESTIMACAO (OPCIONAL)")
                quer_est = inp("Plotar terceiro sinal inferior (ex: velocidade)? (s/n)", "n").lower()
            
            elif pc == 12:
                if quer_est == 's':
                    y1_est = inp(f"Coluna Estimacao (Arq 1)")
            
            elif pc == 13:
                if quer_est == 's' and df2 is not None:
                    y2_est = inp(f"Coluna Estimacao (Arq 2)")
            
            elif pc == 14:
                if quer_est == 's':
                    label_y_est = sel_leg(r"Eixo Y Estimacao", r"$v \,/\, \text{m} \cdot \text{s}^{-1}$", math=True)
            
            elif pc == 15:
                quer_zerar = inp("Zerar o tempo inicial para iniciar em t=0? (s/n)", "s").lower()
                df1_base = normalizar_tempo(df1.copy(), x1)
                if df2 is not None: df2_base = normalizar_tempo(df2.copy(), x2)
                else: df2_base = None
                
                if inp("\n[?] Passo 1 Correto? (Enter avancar, 'r' refazer)") == 'r':
                    raise GoBackException()
            
            elif pc == 16:
                print("\n[PASSO 1.5] SINCRONIA, LIMITES E RECORTES")
                if df2 is not None:
                    offset_str = inp("Atraso (Offset) alinhar Curva 2 em s", "0.0")
            
            elif pc == 17:
                quer_recortar = inp("Recortar o eixo X (Tempo)? (s/n)", "n").lower()
                
            elif pc == 18:
                if quer_recortar == 's':
                    xmin = inp("Tempo inicial (s)", "0.0")
                    xmax = inp("Tempo final (s)", "Fim")
            
            elif pc == 19:
                ylim = None
                if inp("Travar limites do eixo Y principal? (s/n)", "n").lower() == 's':
                    try: ylim = (float(inp("Y minimo")), float(inp("Y maximo")))
                    except ValueError: pass
            
            elif pc == 20:
                ylim_ctrl = None
                if quer_ctrl == 's':
                    if inp("Travar limites do eixo Y de Controle? (s/n)", "n").lower() == 's':
                        try: ylim_ctrl = (float(inp("Y Controle minimo")), float(inp("Y Controle maximo")))
                        except ValueError: pass
            
            elif pc == 21:
                ylim_est = None
                if quer_est == 's':
                    if inp("Travar limites do eixo Y de Estimacao? (s/n)", "n").lower() == 's':
                        try: ylim_est = (float(inp("Y Estimacao minimo")), float(inp("Y Estimacao maximo")))
                        except ValueError: pass
            
            elif pc == 22:
                if inp("\n[?] Recortes e limites corretos? (Enter avancar, 'r' refazer)") == 'r':
                    raise GoBackException()
                
                # Applica filtros
                df1 = df1_base.copy()
                if df2_base is not None: df2 = df2_base.copy()

                # 1. Zerar tempo primeiro (para que o usuario recorte com base no tempo zero)
                if quer_zerar == 's' and not df1.empty:
                    t0 = df1[x1].iloc[0]
                    df1[x1] = df1[x1] - t0
                    if df2 is not None and not df2.empty: 
                        df2[x2] = df2[x2] - t0

                # 2. Aplicar offset no tempo do df2
                if df2 is not None and offset_str:
                    try: df2[x2] = df2[x2] + float(offset_str)
                    except ValueError: pass

                # 3. Recortar (agora os recortes operam sobre o tempo final)
                if quer_recortar == 's':
                    try:
                        if xmin:
                            df1 = df1[df1[x1] >= float(xmin)]
                            if df2 is not None: df2 = df2[df2[x2] >= float(xmin)]
                        if xmax and xmax.lower() != "fim":
                            df1 = df1[df1[x1] <= float(xmax)]
                            if df2 is not None: df2 = df2[df2[x2] <= float(xmax)]
                    except ValueError: pass

            elif pc == 23:
                print("\n[PASSO 2] VISUAL E ESTILOS")
                lw_str1 = inp("Espessura da linha (Arquivo 1)", "1.2")
                CONFIG["line_width1"] = float(lw_str1) if lw_str1 else 1.2
                if df2 is not None:
                    lw_str2 = inp("Espessura da linha (Arquivo 2)", "1.2")
                    CONFIG["line_width2"] = float(lw_str2) if lw_str2 else 1.2
                else:
                    CONFIG["line_width2"] = CONFIG["line_width1"]
                CONFIG["line_width"] = CONFIG["line_width1"]
                
                n_dec_str = inp("Numero de casas decimais do eixo Y", "3")
                CONFIG["n_decimais"] = int(n_dec_str) if n_dec_str.isdigit() else 3
            
            elif pc == 24:
                print("\n--- Grafico Superior ---")
                est1 = inp("Estilo Superior 1", "-")
                if df2 is not None: est2 = inp("Estilo Superior 2", "--")
            
            elif pc == 25:
                n_m1 = int(inp("Marcadores Superior 1 (0 p/ ocultar)", "0") or 0)
                if df2 is not None: n_m2 = int(inp("Marcadores Superior 2 (0 p/ ocultar)", "0") or 0)
            
            elif pc == 26:
                est_u1, est_u2, n_mu1, n_mu2 = est1, est2, n_m1, n_m2
                if quer_ctrl == 's':
                    print("\n--- Grafico Meio (Controle) ---")
                    est_u1 = inp(f"Estilo Controle 1", est1)
                    if df2 is not None: est_u2 = inp(f"Estilo Controle 2", est2)
            
            elif pc == 27:
                if quer_ctrl == 's':
                    n_mu1 = int(inp(f"Marcadores Controle 1", str(n_m1)) or n_m1)
                    if df2 is not None: n_mu2 = int(inp(f"Marcadores Controle 2", str(n_m2)) or n_m2)
            
            elif pc == 28:
                est_e1, est_e2, n_me1, n_me2 = est1, est2, n_m1, n_m2
                if quer_est == 's':
                    print("\n--- Grafico Inferior (Estimacao) ---")
                    est_e1 = inp(f"Estilo Estimacao 1", est1)
                    if df2 is not None: est_e2 = inp(f"Estilo Estimacao 2", est2)
            
            elif pc == 29:
                if quer_est == 's':
                    n_me1 = int(inp(f"Marcadores Estimacao 1", str(n_m1)) or n_m1)
                    if df2 is not None: n_me2 = int(inp(f"Marcadores Estimacao 2", str(n_m2)) or n_m2)
            
            elif pc == 30:
                print("\n[PASSO 2.1] CORES DAS LINHAS")
                c1 = sel_cor("Cor Superior 1", '#027EBE')
            
            elif pc == 31:
                if df2 is not None:
                    c2 = sel_cor("Cor Superior 2", '#A70100')
                else: c2 = None
            
            elif pc == 32:
                c_ref = sel_cor("Cor Referencia", '#666666')
            
            elif pc == 33:
                if quer_ctrl == 's':
                    c_u1 = sel_cor("Cor Controle 1", c1)
                    if df2 is not None: c_u2 = sel_cor("Cor Controle 2", c2 if c2 else '#A70100')
            
            elif pc == 34:
                if quer_est == 's':
                    c_e1 = sel_cor("Cor Estimacao 1", c1)
                    if df2 is not None: c_e2 = sel_cor("Cor Estimacao 2", c2 if c2 else '#A70100')
            
            elif pc == 35:
                if inp("\n[?] Cores e estilos corretos? (Enter avancar, 'r' refazer)") == 'r':
                    raise GoBackException()

            elif pc == 36:
                print("\n[PASSO 3] TEXTOS E NOMENCLATURAS")
                titulo = inp(r"Titulo do grafico [Vazio para ocultar]")
            
            elif pc == 37:
                lx = sel_leg(r"Eixo X", r"$t \,/\, \text{s}$", math=True)
            
            elif pc == 38:
                ly = sel_leg(r"Eixo Y", r"$h \,/\, \text{m}$", math=True)
            
            elif pc == 39:
                lc1 = sel_leg(r"Label 1", "")
            
            elif pc == 40:
                if df2 is not None: lc2 = sel_leg(r"Label 2", "")
                else: lc2 = None
            
            elif pc == 41:
                if col_ref: l_ref = sel_leg(r"Label Ref", "")
            
            elif pc == 42:
                if quer_ctrl == 's':
                    print("\nDica: Deixe vazio para ocultar a legenda no grafico de controle.")
                    lbl_u1 = sel_leg(r"Label Controle 1", "")
            
            elif pc == 43:
                if quer_ctrl == 's' and df2 is not None:
                    lbl_u2 = sel_leg(r"Label Controle 2", "")
            
            elif pc == 44:
                if quer_est == 's':
                    print("\nDica: Deixe vazio para ocultar a legenda no grafico de estimacao.")
                    lbl_e1 = sel_leg(r"Label Estimacao 1", "")
            
            elif pc == 45:
                if quer_est == 's' and df2 is not None:
                    lbl_e2 = sel_leg(r"Label Estimacao 2", "")
            
            elif pc == 46:
                tipo_legenda = inp("\nEstilo da legenda: [F]lutuante ou [C]aixa?", "f").lower()
            
            elif pc == 47:
                if inp("\n[?] Textos corretos? (Enter avancar, 'r' refazer)") == 'r':
                    raise GoBackException()

            elif pc == 48:
                print("\n[PASSO 4] DESTAQUES (HIGHLIGHTS)")
                quer_hl = inp("Adicionar caixas de destaque de tempo (highlights)? (s/n)", "n").lower()
                hl_list = []
            
            elif pc == 49:
                if quer_hl == 's':
                    while True:
                        print(f"\nDestaque {len(hl_list)+1} (deixe vazio para terminar)")
                        hl_s = inp("Tempo inicial (s)")
                        if not hl_s: break
                        hl_e = inp("Tempo final (s)")
                        if not hl_e: break
                        hl_c = sel_cor("Cor do destaque (ex: red, #A70100)", "#E0E0E0")
                        hl_alpha = inp("Transparencia (0.0 a 1.0)", "0.3")
                        try:
                            hl_list.append((float(hl_s), float(hl_e), hl_c, float(hl_alpha)))
                        except ValueError:
                            print("Valores invalidos, ignorando...")
            
            elif pc == 50:
                acao_final = inp("\n=== TUDO PRONTO ===\n[Enter] Gerar Grafico\n[R] Reiniciar script do zero\nEscolha").lower()
                if acao_final == 'r':
                    pc = 0
                    history = []
                    continue
                else:
                    break
            
            history.append(pc)
            pc += 1

        except GoBackException:
            if history:
                pc = history.pop()
            else:
                pc = 0

    labels = {'titulo': titulo, 'lx': lx, 'ly': ly, 'lbl_c1': lc1, 'lbl_c2': lc2}
    if col_ref: labels['lbl_ref'] = l_ref
    if quer_ctrl == 's':
        labels['lbl_u1'] = lbl_u1
        if df2 is not None: labels['lbl_u2'] = lbl_u2
    if quer_est == 's':
        labels['lbl_e1'] = lbl_e1
        if df2 is not None: labels['lbl_e2'] = lbl_e2
        
    estilo_legenda = 'caixa' if tipo_legenda == 'c' else 'flutuante'
    pcts = {'p1': 0.7, 'p2': 0.8}
    offsets = {'ox1': 20, 'oy1': -15, 'ox2': 20, 'oy2': 15}
    estilos = {
        'est1': est1, 'est2': est2, 'n_markers1': n_m1, 'n_markers2': n_m2,
        'est_u1': est_u1, 'est_u2': est_u2, 'n_markers_u1': n_mu1, 'n_markers_u2': n_mu2,
        'est_e1': est_e1, 'est_e2': est_e2, 'n_markers_e1': n_me1, 'n_markers_e2': n_me2
    }
    cores = {'c1': c1, 'c2': c2, 'c_ref': c_ref, 'c_u1': c_u1, 'c_u2': c_u2, 'c_e1': c_e1, 'c_e2': c_e2}

    criar_plot_multiplo(df1, df2, x1, y1, x2, y2, col_ref, labels, estilos, cores, pcts, offsets, ylim=ylim, ylim_ctrl=ylim_ctrl, ylim_est=ylim_est, grid_on=True, estilo_legenda=estilo_legenda, y1_ctrl=y1_ctrl, y2_ctrl=y2_ctrl, label_y_ctrl=label_y_ctrl, y1_est=y1_est, y2_est=y2_est, label_y_est=label_y_est, num_cols=num_cols, highlights=hl_list)
