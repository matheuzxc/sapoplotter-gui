"""Fluxo de terminal: diagrama de Pareto."""
import matplotlib.pyplot as plt

from sapoplotter.cli.entrada import GoBackException, inp, sel_cor, sel_leg
from sapoplotter.core.config import CONFIG, configurar_estilo
from sapoplotter.core.dados import carregar_dados
from sapoplotter.core.exportacao import exportar_figura
from sapoplotter.core.metricas import calcular_metricas_por_degrau
from sapoplotter.core.pareto import criar_plot_pareto


def sapoplotter_pareto():
    print("\n=== SAPOPLOTTER: DIAGRAMA DE PARETO (TRADE-OFF) ===")
    print("Dica: Digite '<' ou 'c+o' para cancelar.")
    print("Ideal para comparar a performance de controladores (ex: J_IAE vs J_TV).")
    
    try:
        # Estilo
        destino = inp("O grafico eh para [artigo], [tcc], [slides] ou [github]?", "tcc").lower()
        if destino == 'tcc':
            CONFIG["fig_width_pt"] = 455.0
            CONFIG["font_size"] = 12
            configurar_estilo("serif", r"\usepackage{amsmath}\usepackage{mathptmx}")
        elif destino == 'slides':
            CONFIG["fig_width_pt"] = 700.0
            CONFIG["font_size"] = 16
            configurar_estilo("sans-serif", r"\usepackage{amsmath}\usepackage{mathptmx}")
        elif destino == 'github':
            CONFIG["fig_width_pt"] = 600.0
            CONFIG["font_size"] = 14
            configurar_estilo("sans-serif", r"\usepackage{amsmath}\usepackage{mathptmx}")
        else:
            CONFIG["fig_width_pt"] = 252.0
            CONFIG["font_size"] = 10
            configurar_estilo("serif", r"\usepackage{amsmath}")

        origem = inp("\nDados de Origem:\n[1] Arquivo CSV com metricas ja calculadas\n[2] Arquivos brutos dos ensaios (calcular on-the-fly)\nEscolha", "2")

        if origem == '1':
            arq = inp("\nArquivo de metricas CSV", "metricas_por_degrau.csv")
            df = carregar_dados(arq)
        else:
            print("\nDica: Voce pode arrastar os arquivos dos ensaios direto para o terminal!")
            entrada_usuario = input("Caminhos dos arquivos separados por virgula:\n> ")
            arquivos_para_analisar = [arq for arq in entrada_usuario.split(',') if arq.strip()]
            if not arquivos_para_analisar: raise GoBackException()
            print("\nCalculando metricas internamente...")
            df = calcular_metricas_por_degrau(arquivos_para_analisar)
            if df is None or df.empty:
                print("Erro ao calcular metricas ou arquivos invalidos.")
                return
                
        print("\nColunas de metricas disponiveis:", list(df.columns))
        
        cx = inp("\nColuna Eixo X (Custo 1) [Ex: J_IAE]", "J_IAE")
        if cx not in df.columns: raise GoBackException()
        cy = inp("Coluna Eixo Y (Custo 2) [Ex: J_TV]", "J_TV")
        if cy not in df.columns: raise GoBackException()
        clabel = inp("Coluna de Labels (Ex: Arquivo) [Vazio para nenhuma]", "Arquivo")
        
        filtro_col = inp("Filtrar por alguma coluna? (Ex: Alvo (m)) [Vazio para nao]")
        if filtro_col in df.columns:
            valores = df[filtro_col].unique()
            print(f"Valores disponiveis em {filtro_col}: {valores}")
            val = inp("Qual valor filtrar?")
            try: 
                val = float(val) if df[filtro_col].dtype != object else val
                df = df[df[filtro_col] == val]
            except: pass
            
        if df.empty:
            print("Nenhum dado encontrado com os filtros!")
            return

        print("\n[Otimizacao]")
        obj_x = inp("Deseja [min]imizar ou [max]imizar o Eixo X?", "min")
        obj_y = inp("Deseja [min]imizar ou [max]imizar o Eixo Y?", "min")

        c_pontos = sel_cor("Cor dos subotimos", '#027EBE')
        c_pareto = sel_cor("Cor da fronteira Pareto", '#CB4154')

        print("\n[Textos]")
        titulo = inp("Titulo do Grafico [Vazio p/ ocultar]", "Trade-off: Controle vs. Esforco")
        lx = sel_leg("Label do Eixo X", cx)
        ly = sel_leg("Label do Eixo Y", cy)

        fig, pareto_front_idx = criar_plot_pareto(
            df, cx, cy, clabel, obj_x, obj_y,
            cores={'c_pontos': c_pontos, 'c_pareto': c_pareto},
            labels={'titulo': titulo, 'lx': lx, 'ly': ly}
        )
        plt.show()

        nome_base = inp("\nNome do arquivo (sem extensao) [Enter para descartar]", "pareto_tradeoff")
        if exportar_figura(fig, nome_base):
            print(f"Sucesso! Salvo como {nome_base}.pdf e .svg")

    except GoBackException:
        print("\nCancelado.")
