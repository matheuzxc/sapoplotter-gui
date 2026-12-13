"""Metricas de desempenho: grafico por posicao (altura) e calculo por degrau."""
import os

import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np
import pandas as pd

from sapoplotter.core.anotacoes import kwargs_marcador
from sapoplotter.core.config import CONFIG
from sapoplotter.core.formatacao import aplicar_separador_decimal


def criar_plot_metricas_posicao(df, cx, series, labels, df2=None, cx2=None, series2=None, inverter_eixos=False):
    """Motor puro: plota N metricas (cada uma com seu estilo) em funcao de uma coluna de posicao. Retorna fig.

    series: lista de dicts {'col', 'cor', 'estilo', 'n_marcadores', 'label'} (label ja "cru", sem $...$).
    labels: dict com 'titulo', 'lx', 'ly' (lx/ly ja formatados, ex: vindos de sel_leg com math=True).
    df2/cx2/series2: fonte de comparacao opcional (ex: outro controlador), plotada por cima com seu
    proprio conjunto de estilos (series2 no mesmo formato de series).
    inverter_eixos: se True, a posicao (cx) vai no eixo Y e o valor da metrica vai no eixo X
    (a ordenacao/tracado da linha continua seguindo a posicao, so a orientacao dos eixos muda).
    """
    df = df.sort_values(by=cx)
    if df2 is not None:
        cx2 = cx2 or cx
        df2 = df2.sort_values(by=cx2)

    fw = CONFIG["fig_width_pt"] / 72.27
    razao = CONFIG.get("fh_ratios", {}).get('1', {}).get(1, 0.55)
    fig, ax = plt.subplots(figsize=(fw, fw * razao))

    def _plotar(dframe, coluna_x, lista_series):
        for s in lista_series:
            n = s['n_marcadores']
            mk = max(1, len(dframe) // n) if n > 0 else None
            lbl_fmt = fr"${s['label']}$" if s['label'] else None
            dados_posicao, dados_metrica = dframe[coluna_x], dframe[s['col']]
            eixo_x, eixo_y = (dados_metrica, dados_posicao) if inverter_eixos else (dados_posicao, dados_metrica)
            ax.plot(eixo_x, eixo_y, s['estilo'], color=s['cor'],
                     linewidth=s.get('lw') or CONFIG.get("line_width", 1.2),
                     markevery=mk, label=lbl_fmt, zorder=2, **kwargs_marcador(s))

    _plotar(df, cx, series)
    if df2 is not None and series2:
        _plotar(df2, cx2, series2)

    if labels.get('titulo'): ax.set_title(labels['titulo'], pad=15)
    ax.set_xlabel(labels['lx'], labelpad=8)
    if labels.get('ly'): ax.set_ylabel(labels['ly'], labelpad=10)

    fmt_str = f'%.{CONFIG.get("n_decimais", 3)}f'
    eixo_metrica = ax.xaxis if inverter_eixos else ax.yaxis
    eixo_metrica.set_major_formatter(ticker.FormatStrFormatter(fmt_str))
    ax.grid(True, linestyle='--', linewidth=0.5, alpha=0.3)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

    handles, leg_labels = ax.get_legend_handles_labels()
    if handles:
        ax.legend(loc='best', frameon=True, fancybox=False, edgecolor='black')

    aplicar_separador_decimal(fig)
    plt.tight_layout()
    return fig


def calcular_metricas_por_degrau(lista_arquivos):
    todas_metricas = []

    for arquivo in lista_arquivos:
        # Limpa espacos e aspas (comuns ao copiar caminhos no Windows)
        caminho_limpo = arquivo.strip(' "\'').replace('\\', '/')
        caminho_absoluto = os.path.abspath(caminho_limpo)
        nome_curto = os.path.basename(caminho_absoluto)
        
        try:
            # Carrega o log
            df = pd.read_csv(caminho_absoluto)

            # Conversao do tempo de milissegundos para segundos
            df['t_sec'] = df['ms'] / 1000.0
            
            # Identifica todos os degraus unicos aplicados no ensaio
            degraus = df['alvo'].unique()
            
            for alvo in degraus:
                # Vamos ignorar o ponto de repouso inicial se for 0.1, 
                # mantendo apenas a faixa de testes valida da sua metodologia
                if alvo < 0.1:
                    continue
                    
                # Filtra o dataframe apenas para a janela de tempo deste degrau
                df_degrau = df[df['alvo'] == alvo].copy()
                
                # Extrai os vetores
                t = df_degrau['t_sec'].values
                y = df_degrau['z_ekf'].values
                r = df_degrau['alvo'].values
                u = df_degrau['u_v'].values
                
                e = y - r
                
                # Tempo de amostragem
                Ts = np.mean(np.diff(t)) if len(t) > 1 else 0.05
                
                # Para o ITAE, o tempo deve ser relativo ao inicio do degrau
                t_relativo = t - t[0]
                
                # Calculo das metricas integrais da fatia
                J_IAE = np.sum(np.abs(e)) * Ts
                J_ISE = np.sum(e**2) * Ts
                J_ITAE = np.sum(t_relativo * np.abs(e)) * Ts
                J_Energia = np.sum(u**2) * Ts
                J_TV = np.sum(np.abs(np.diff(u)))
                
                # Armazena os resultados
                todas_metricas.append({
                    'Arquivo': nome_curto,
                    'Alvo (m)': alvo,
                    'J_IAE': round(J_IAE, 4),
                    'J_ISE': round(J_ISE, 4),
                    'J_ITAE': round(J_ITAE, 4),
                    'J_Energia': round(J_Energia, 4),
                    'J_TV': round(J_TV, 4)
                })
                
        except Exception as exc:
            print(f"Erro ao processar: {caminho_absoluto}")
            print(f"Detalhe do erro: {exc}\n")

    if todas_metricas:
        # Cria um DataFrame final com todas as linhas
        df_final = pd.DataFrame(todas_metricas)
        
        # Ordenar para comparar os controladores em cada alvo
        df_final = df_final.sort_values(by=['Alvo (m)', 'Arquivo'])
        return df_final
    else:
        return None
