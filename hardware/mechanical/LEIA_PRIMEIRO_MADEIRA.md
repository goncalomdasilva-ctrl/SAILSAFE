# SAILSAFE · Madeira

Para a oficina usar apenas **[madeira_corte_4mm](madeira_corte_4mm/00_LER_PRIMEIRO.txt)** (contraplacado okoumé marítimo de 4 mm, decisão de 11-12-2026).

Tudo o que era para 3 mm passou para `archive/madeira_3mm/`: a madeira_corte_R1, a lista_corte e o plano_corte de 8-12-2026 e o modelo SAILSAFE_madeira_v7. Não misturar com a lista de 4 mm: as medidas das peças que encaixam umas nas outras são diferentes.

O modelo montado atual é `SAILSAFE_madeira_v8.step`, gerado por `tools/build_madeira_v8.py` (requer `cadquery`). A lista de corte sai de `tools/lista_corte_4mm.py` (requer `reportlab`), e o modelo lê as aberturas da mesma tabela.

A primeira lista de 4 mm (11-12-2026) está em `archive/madeira_4mm_R1/` e não deve ir para a oficina: não tem as passagens dos cabos nem da refrigeração. A R7 (23-12-2026) e a R8 (25-12-2026) estão em `archive/madeira_4mm_R7/` e `archive/madeira_4mm_R8/` e também não devem ir para a oficina.

A lista em vigor é a **R9** (26-12-2026). Mudou duas coisas depois de medida a caixa estanque: uma TR4 leva 2 furos de 14 mm em vez de 3 de 20, e há mais 8 peças C1 iguais às outras (108 peças ao todo).
