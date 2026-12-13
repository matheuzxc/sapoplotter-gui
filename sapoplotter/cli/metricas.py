"""Fluxo de terminal: metricas por posicao."""
import matplotlib.pyplot as plt

from sapoplotter.cli.entrada import GoBackException, inp, sel_cor, sel_leg
from sapoplotter.core.config import CONFIG, CORES_PRESET, configurar_estilo
from sapoplotter.core.dados import carregar_dados
from sapoplotter.core.exportacao import exportar_figura
from sapoplotter.core.metricas import calcular_metricas_por_degrau, criar_plot_metricas_posicao


def sapoplotter_metricas_por_posicao():
    print("\n=== SAPOPLOTTER: METRICAS POR POSICAO (ALTURA) ===")
    print("Dica: Digite '<' ou 'c+o' para cancelar.")
    print("Plota uma ou mais metricas em funcao da posicao (altura) do degrau.")

    try:
        # Estilo (mesmo padrao dos outros modos)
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

        print("\nColunas disponiveis:", list(df.columns))

        filtro_col = inp("Filtrar por alguma coluna? (Ex: Arquivo) [Vazio para nao]")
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

        # --- ESCOLHA DE EIXOS ---
        cx = inp("\nColuna do Eixo X (posicao/altura)", "Alvo (m)")
        if cx not in df.columns: raise GoBackException()

        colunas_metricas = [c for c in df.columns if c != cx]
        print("\nMetricas disponiveis para o eixo Y:", colunas_metricas)
        entrada_y = inp("Metricas para plotar (separadas por virgula, ou 'todas')", "todas")
        if entrada_y.strip().lower() in ('todas', 'all', ''):
            colunas_y = colunas_metricas
        else:
            colunas_y = [c.strip() for c in entrada_y.split(',') if c.strip() in colunas_metricas]

        if not colunas_y:
            print("Nenhuma metrica valida selecionada.")
            return

        df = df.sort_values(by=cx)

        inverter = inp("Inverter eixos (posicao no eixo Y, metrica no eixo X)? (s/n)", "n").lower() == 's'

        # --- ESTILO POR METRICA (cor, tracado, marcadores, label -- mesmos helpers do plot padrao) ---
        print("\n[PASSO 2] VISUAL E ESTILOS POR METRICA")
        series = []
        for i, col in enumerate(colunas_y):
            print(f"\n--- Metrica: {col} ---")
            cor_padrao = CORES_PRESET[str((i % 14) + 1)][1]
            cor = sel_cor(f"Cor para {col}", cor_padrao)
            estilo = inp(f"Estilo de linha para {col} (ex: -, --, -., :, o-, s--)", "o-")
            n_marcadores = int(inp(f"Numero de marcadores para {col} (0 p/ todos os pontos)", "0") or 0)
            label = sel_leg(f"Label para {col}", col)
            series.append({'col': col, 'cor': cor, 'estilo': estilo, 'n_marcadores': n_marcadores, 'label': label})

        print("\n[PASSO 3] TEXTOS E NOMENCLATURAS")
        titulo = inp(r"Titulo do grafico [Vazio para ocultar]")
        label_posicao = sel_leg(r"Label da Posicao", cx, math=True)
        label_metrica = sel_leg(r"Label da Metrica", "", math=True)
        lx = label_metrica if inverter else label_posicao
        ly = label_posicao if inverter else label_metrica

        fig = criar_plot_metricas_posicao(df, cx, series, labels={'titulo': titulo, 'lx': lx, 'ly': ly},
                                           inverter_eixos=inverter)
        plt.show()

        nome_base = inp("\nNome do arquivo (sem extensao) [Enter para descartar]", "metricas_por_posicao")
        if exportar_figura(fig, nome_base):
            print(f"Sucesso! Salvo como {nome_base}.pdf e .svg")

    except GoBackException:
        print("\nCancelado.")
