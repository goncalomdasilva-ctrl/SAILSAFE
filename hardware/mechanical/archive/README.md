# Arquivo de modelos CAD

Versões que já não são fonte de nada nem entram em nenhuma cadeia de geração.
Ficam no repositório por historial: mostram como a implantação evoluiu, e
serviram de referência em decisões registadas no `Engineering_log.md`.

**Nada aqui deve ser usado como ponto de partida para trabalho novo.**
Os modelos correntes são `../SAILSAFE_madeira_v8.step` (madeira) e
`../eletronica_v1/SAILSAFE_eletronica_v1.step` (eletrónica).

| Ficheiro | Porque foi arquivado |
|---|---|
| `SAILSAFE_concept_v1.step` | primeiro esboço, geometria abandonada |
| `SAILSAFE_concept_v2.step` | idem, substituído pelas variantes v2_* |
| `SAILSAFE_concept_v2_fixed.step` | correção de topologia da v2 |
| `SAILSAFE_concept_v2_advbrep.step` | tentativa de exportação BREP avançada |
| `SAILSAFE_concept_v2_coloured_cut.step` | corte colorido, só para visualização |
| `SAILSAFE_concept_v2_wood.step` | variante em madeira da v2 |
| `SAILSAFE_concept_v3_wood.step` | variante em madeira da v3 |
| `SAILSAFE_concept_v4.step` | último bom antes da série v6 |
| `SAILSAFE_concept_v6_1.step` | esboço por caixas, pior que a v4 (ver log 07-23) |
| `SAILSAFE_v3_preview.svg` | pré-visualização da v3 |
| `madeira_3mm/`, `madeira_4mm_R1/`, `madeira_4mm_R7/`, `madeira_4mm_R8/` | listas de corte substituídas; a que vale é a R9 |
| `eletronica_v1_1/` | imagens da eletrónica antes de medida a caixa (26-12-2026) |

## O que NÃO está aqui, e porquê

Três ficheiros que pareciam versões velhas mas não são, e por isso ficaram
na pasta acima:

- **`SAILSAFE_concept_v6_2.step`** — é a **fonte** dos scripts de geração.
  Tanto `tools/build_concept_v6_3.py` como `tools/build_concept_v6_4.py`
  têm a v6_2 como `SRC` por omissão. Arquivá-la partia a reconstrução do
  modelo corrente.
- **`SAILSAFE_concept_v6_3.step`** — é a geometria de que foi feito o
  modelo 3D do site até 26-12-2026. O gerador desse modelo está em
  `archive/site_v6_3/`, na raiz do repositório.
- **`hull.step`** — casco base exportado do Fusion 360 (17 MB), origem de
  toda a série.
