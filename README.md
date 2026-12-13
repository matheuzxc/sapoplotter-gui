# SAPOPLOTTER

Plotagem científica de ensaios: séries temporais (N arquivos, N curvas), animações GIF/MP4,
diagrama de Pareto e métricas por posição. Gráficos prontos para TCC (ABNT), artigo (IEEE) e GitHub.

## Instalação

```
pip install -r requirements.txt
```

Ou, como pacote (cria os comandos `sapoplotter` e `sapoplotter-cli`):

```
pip install -e .[dev]
```

MP4 requer o `ffmpeg` no PATH (ex.: `winget install ffmpeg`). GIF funciona direto.
LaTeX (padrão) requer uma distribuição TeX (TeX Live/MiKTeX); sem ela, use o **Modo rápido**.

## Uso

| O quê | Comando |
|---|---|
| Interface gráfica | `python main.py` ou `python -m sapoplotter` |
| Interface de terminal | `python -m sapoplotter.cli` |
| Em um script | `from sapoplotter import core` |

## Estrutura

```
sapoplotter/
├── core/                 MOTOR (sem interface): só pandas/numpy/matplotlib
│   ├── config.py         CONFIG global, presets de cores/legendas, estilo do matplotlib
│   ├── dados.py          leitura de CSV/TXT/DAT, conversão ms→s
│   ├── formatacao.py     separador decimal (ponto/vírgula), ticks em escala log
│   ├── anotacoes.py      labels flutuantes, estabilização, marcações, marcadores
│   ├── temporal.py       gráfico de série temporal (principal/controle/estimação)
│   ├── animacao.py       AnimadorTemporal (GIF/MP4)
│   ├── pareto.py         diagrama de Pareto
│   ├── metricas.py       métricas por posição + cálculo por degrau
│   ├── papel.py          página simulada da "Prévia no papel"
│   └── exportacao.py     PDF + SVG
├── gui/                  INTERFACE GRÁFICA (customtkinter)
│   ├── app.py            janela principal, barra lateral (destino, fonte, decimal)
│   ├── tema.py           cores da interface
│   ├── constantes.py     estilos de linha, marcadores, destinos, nomes dos gráficos
│   ├── utils.py          leitura de campos, textos LaTeX, diálogos
│   ├── widgets/          componentes reutilizáveis (curvas, arquivos, marcações, cor, label...)
│   └── paginas/          uma aba por arquivo (base, temporal, animacao, pareto, metricas, calculadora)
└── cli/                  INTERFACE DE TERMINAL (menus interativos)
tests/                    testes automatizados (pytest)
main.py                   atalho para abrir a interface
```

### Regras de dependência

```
gui ──► core ◄── cli
```

- `core` **nunca** importa `gui` nem `cli`: o motor funciona sozinho (scripts, testes, CLI).
- A interface acessa o motor por `from sapoplotter import core` e usa `core.<função>`.
  A API pública do motor está listada em `sapoplotter/core/__init__.py`.
- Configurações de estilo (largura do destino, fonte, casas decimais, separador) ficam em
  `core.CONFIG`. A barra lateral preenche esse dicionário em `SapoPlotterApp.aplicar_destino`.

## Manutenção: onde mexer

| Quero... | Arquivo |
|---|---|
| Mudar o visual de uma curva ou de um eixo do gráfico | `core/temporal.py` |
| Adicionar uma cor ou um label predefinido | `core/config.py` (`CORES_PRESET`, `LEGENDAS_PRESET`) |
| Adicionar um tipo de linha ou de marcador | `gui/constantes.py` (`TIPOS_LINHA`, `MARCADORES`) |
| Mudar o tamanho de um destino (tcc/artigo/github) | `gui/app.py` (`aplicar_destino`) e `gui/constantes.py` (`LARGURAS_POR_DESTINO`) |
| Mudar a página simulada da prévia no papel | `core/papel.py` |
| Mudar um campo do formulário da Série Temporal | `gui/paginas/temporal.py` |
| Mudar o editor de cada curva | `gui/widgets/curvas.py` |
| Criar uma aba nova | nova classe em `gui/paginas/` herdando de `PaginaBase` (implementa `gerar()` e devolve uma figura); registrar em `gui/app.py` |

Uma opção nova no gráfico costuma tocar três lugares: o **parâmetro** no motor (`core/`), o **campo**
na página (`gui/paginas/`) e a **passagem** do valor no `gerar()` da página.

## Testes

```
pip install -r requirements-dev.txt
python -m pytest
```

- `tests/test_core.py` testa o motor sem interface: N fontes, escalas log, marcações,
  separador decimal, estabilização, animação, Pareto e página do papel.
- `tests/test_gui.py` abre a janela de verdade (modo rápido) e percorre os fluxos principais:
  vários arquivos, eixo X, coluna que não é tempo, log, prévia no papel e animação.

Rode os testes antes e depois de cada mudança.
