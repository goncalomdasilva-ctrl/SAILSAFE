# Ferramentas do modelo de conceito (STEP)

Scripts que geram e verificam o modelo de implantação. O corrente é
`SAILSAFE_concept_v6_4.step`; o `v6_3` mantém-se porque é a geometria de que foi
feito o `sailsafe.glb` do site até 26-12-2026. O site novo sai da madeira e da eletrónica de baixo
(`website/build_model.py`).
O modelo **de referência** continua a ser o Fusion 360 (`.f3d`); isto é um modelo de
**layout**, para decidir onde vai cada componente, verificar folgas e estimar o CG.

As versões anteriores à v6_2 estão em `../archive/` (ver o README de lá). **O
`SAILSAFE_concept_v6_2.step` não é uma versão velha**: é o `SRC` por omissão dos
dois scripts de build e não pode ser arquivado nem apagado.

Sistema de coordenadas (mm): X proa→popa, Y bombordo(−)/estibordo(+), Z quilha→cima.
Casco 800 × 350, convés a z = 146. A caixa IP66 assenta a z = 150; as suas medidas reais estão
em `caixa_ip66.py` (o modelo de conceito ainda usa X 254,5..453,5 · Y ±75 · Z 154,5..252).

## Scripts

| ficheiro | o que faz | dependências |
|---|---|---|
| `build_concept_v6_3.py` | lê o v6_2 e escreve o v6_3 com os componentes internos | nenhuma (Python 3) |
| `build_concept_v6_4.py` | lê o v6_2 e escreve o v6_4 (componentes detalhados, jatos vetorizados) | nenhuma (Python 3) |
| `verify_concept.py` | integridade referencial, bounding boxes, colisões, folgas, CG | nenhuma |

O `verify_concept.py` raciocina por **módulo**, não por sólido: desde o v6_4 o Raspberry
Pi são 13 sólidos `rpi4_*`, o ESP32 são 8 `esp32_*`, e o mesmo para BNO055, GPS e
waterjets. A tabela `MODULES` mapeia módulo → sólidos → massa; a bounding box do módulo é
a união das sub-peças e a massa aplica-se no centroide dessa união. Antes de calcular
folgas ou CG, o script imprime uma verificação de integridade dessa tabela — sólidos sem
módulo (**órfãos**, que entrariam no CG com massa 0), módulos cujos sólidos não existem no
STEP (**ausentes**) e sólidos em mais de um módulo (**duplos**). Ao acrescentar peças ao
modelo, é esse bloco que denuncia o que ficou por declarar; correr o script em STEPs
antigos (v6_2, v6_3) dá ausentes e órfãos em vez de rebentar.
| `validate_occ.py` | valida cada sólido com `BRepCheck_Analyzer` e dá volumes | `cadquery-ocp` |
| `make_layout_svg.py` | desenho de implantação (vista de cima + lateral) em SVG | `cadquery-ocp` |

Madeira de 4 mm (a geometria que está a ser construída):

| ficheiro | o que faz | dependências |
|---|---|---|
| `lista_corte_4mm.py` | tabela única das peças; escreve o PDF do carpinteiro e o CSV | `reportlab` |
| `build_madeira_v8.py` | modelo montado (STEP e GLB); lê as aberturas dessa tabela | `cadquery` |
| `caixa_ip66.py` | medidas e forma da caixa estanque real, e a posição de todos os furos | `cadquery` |
| `pecas_impressas.py` | peças para imprimir em 3D e o lugar de cada coisa dentro da caixa | `cadquery` |
| `build_eletronica_v1.py` | componentes e cabos da eletrónica, nas coordenadas do barco; escreve STEP, GLB, `Lista_de_fios.csv` e as peças a imprimir | `cadquery` |
| `pecas_eletronica.py` | biblioteca usada pelo anterior: desenho de cada componente, com portas onde os fios ligam, e dos cabos | `cadquery` |
| `gabarito_furacao.py` | gabarito em tamanho real para furar a caixa, com os mesmos furos do modelo | `cadquery`, `reportlab` |
| `confere_eletronica.py` | cada fio toca numa peça em cada ponta, nenhum atravessa outro, a madeira ou a espuma, nenhuma curva é apertada de mais | `cadquery` |
| `ver_3d.py` + `ver_3d.html` | página 3D leve, num só ficheiro, a partir dos dois modelos | `cadquery` |

Depois de mexer na madeira ou na eletrónica, correr por esta ordem (cerca de dois minutos ao todo):

```bash
cd hardware/mechanical
python3 tools/build_madeira_v8.py        # só se a madeira mudou
cp SAILSAFE_madeira_v8.step madeira_corte_4mm/02_Modelo_montado_v8.step
python3 tools/build_eletronica_v1.py     # escreve também as peças para imprimir
python3 tools/gabarito_furacao.py        # só se mudou algum furo da caixa
python3 tools/lista_corte_4mm.py         # só se a madeira mudou: PDF e CSV do carpinteiro
python3 tools/confere_eletronica.py      # tem de acabar em "0 erros"
python3 tools/ver_3d.py                  # escreve madeira_corte_4mm/05_Barco_em_3D.html
```

Modelo de conceito, anterior à madeira de 4 mm:

```bash
cd hardware/mechanical
python3 tools/build_concept_v6_4.py SAILSAFE_concept_v6_2.step SAILSAFE_concept_v6_4.step
python3 tools/verify_concept.py SAILSAFE_concept_v6_4.step
python3 tools/validate_occ.py SAILSAFE_concept_v6_4.step          # opcional
python3 tools/make_layout_svg.py SAILSAFE_concept_v6_4.step SAILSAFE_layout_v6_4.svg
```

## Como o build funciona

Não há kernel CAD garantido no ambiente, por isso o script **não gera B-rep de raiz**.
Clona a topologia de dois sólidos já válidos do próprio ficheiro — `calco_IP66_1`
(caixa: 6 faces planas) e `waterjet_dir` (cilindro: 2 tampas + lateral) — e aplica-lhes
uma transformação afim por eixo (translação + escala), incluindo o reescalonamento
correto das *pcurves* e dos raios. Como toda a geometria dos moldes está alinhada aos
eixos, a transformação preserva a validade do sólido. Depois acrescenta os cabeçalhos
de produto, as relações de montagem e as cores.

Consequência prática: só se conseguem criar **caixas alinhadas aos eixos** e **cilindros
de eixo X**. Chega para um modelo de implantação; qualquer geometria a sério faz-se no
Fusion.

## Aviso

Os componentes são **envelopes**, não modelos de fabricante: dimensões típicas com folga,
sem conectores, sem furação, sem cablagem. Servem para decidir arranjo e verificar que
tudo cabe — não para desenhar suportes definitivos.
