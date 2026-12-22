# SAILSAFE — Design Review DR-001

**Autor da revisão:** SAILSAFE Chief Engineer (autoridade técnica consultiva)
**Responsável do projeto:** Gonçalo Martins da Silva — IST, LEEC
**Data:** 2026-07-21
**Baseline revista:** Architecture v1.11 (2026-07-18) · Blueprint madeira v6 (folhas 1–3) · Estudo de CG v1 (2026-07-18) · Engineering log até 2026-07-21 · BOM v1 (2026-07-06)

> **Nota de âmbito.** Esta revisão não altera nenhum ficheiro de referência. É um documento novo, de leitura, que consolida o estado atual e propõe ações. Todos os valores de massa, calado, trim, corrente e empuxo permanecem **ESTIMADOS ou CALCULADOS** — nenhum foi **MEDIDO** por pesagem ou ensaio. Ordem de autoridade documental aplicada: instrução do responsável → blueprint v6 → Architecture v1.11 → estudo de CG → versões anteriores.

---

## 1. Resumo da baseline

Plataforma autónoma de superfície em catamarã, ~800 mm × 350 mm, massa **estimada ≈ 6,2 kg** (orçamento de massa v1.8/v1.11; *Arch. §5.3, REQ-MEC-003; Blueprint v6 folha 2 "Balanço v6"*). Dois cascos independentes de núcleo XPS com **pele híbrida** — contraplacado de 3 mm nas zonas planas (X 200–800) e proa laminada em fibra de vidro + epóxi (X 0–200), sobre a qual contraplacado plano não assenta por ser cunha 3D (*Arch. §18.1; Blueprint v6 folha 2 peças 12–16*). União por **três travessas** maciças 45×40 mm em X = 222,5 / 485 / 663 (*Blueprint v6 folha 2 peça 1*).

Propulsão: **dois waterjets** com motores brushless **2440 KV4500**, 300 W nominais cada, e **dois ESCs de 40 A** (kit Thruster+ ZTW; *Arch. §5.3; BOM linha "Waterjet 2440 KV4500 + ESC 40A"*). Controlo diferencial.

Arquitetura de computação distribuída: **Raspberry Pi 4 (2 GB)** para navegação/sensores/logging/decisão de alto nível e **ESP32 DevKit** para geração de PWM, validação de comandos, watchdog e failsafe (*Arch. §4.1, Tabela 4*). Comunicação **Pi ↔ ESP32 por USB Serial** (`/dev/ttyUSB0`, ponte CH341), protocolo textual **`L:<%> R:<%>\n`** (*Arch. §7.1, OPEN-004/OPEN-009; log 2026-07-20*).

Sensores: **GPS NEO-8M** (UART), **BNO055** (I2C) e **ADS1015** (I2C, sense de tensão das baterias de propulsão) (*Arch. §6, Tabela 8*).

**Arquitetura elétrica v1.11 — três circuitos independentes, sem potência a atravessar a ponte** (*Arch. §20.2; log 2026-07-19*):
- Casco esq.: LiPo 3S 5000 → fusível 40 A → loop key XT90-S → ESC esq. → waterjet esq.
- Casco dir.: LiPo 3S 5000 → fusível 40 A → loop key XT90-S → ESC dir. → waterjet dir.
- Caixa IP66: LiPo 3S 2200 → fusível 10 A → DC-DC 5 V → RPi + ESP32 + sensores
- Ponte (só sinal): PWM_ESQ+GND_sig · PWM_DIR+GND_sig · sense V_bat esq./dir.

Centro de gravidade revisto (opção C do estudo de CG, adaptada pela verificação 3D): **z_G ≈ 107 mm**, **x_G ≈ 474 mm** contra **LCB ≈ 456 mm** (ligeiro caimento à popa, favorável à alimentação dos jatos); calado estático **≈ 39 mm** (*Arch. §20.1, Tabela 18; Blueprint v6 folha 2 "Balanço v6"*).

Estado de maturidade: **software e comunicação validados em bancada** (máquina de estados DISARMED/ARMED, heartbeat 5 Hz, failsafe do ESP32 medido ≈ 1,1 s, logging por sessão) com o ESP32 alimentado só por USB e **sem potência aos motores** (*log 2026-07-20 e 2026-07-21*). **Estrutura mecânica ainda não construída**; loop keys, 2.ª LiPo 5000, GPS, ELRS e multímetro **ainda não adquiridos** (*log 2026-07-17 e 2026-07-19*).

---

## 2. Decisões já fechadas

| ID / origem | Decisão | Suporte |
|---|---|---|
| OPEN-001 | ESC de 40 A, compatível com motor 2440 KV4500 | *Arch. Tabela 17* |
| OPEN-003 | 2× LiPo 5000 dedicadas à propulsão (uma por casco) + LiPo 2200 à eletrónica | *Arch. Tabela 17, §20.1* |
| OPEN-004 | Comunicação Pi ↔ ESP32 por USB Serial (CH341, `/dev/ttyUSB0`) | *Arch. Tabela 17; log 2026-07-20* |
| OPEN-006 | Estratégia RTH/recall definida (posição de casa ao armar; station-keeping à chegada) — implementação Fase 2 | *Arch. §20.3, Tabela 17* |
| OPEN-009 | Formato de comando `L:10 R:10\n` em percentagem, com keep-alive e failsafe por timeout | *Arch. §7.1, Tabela 17* |
| Mecânica | Opção C (baterias nos cascos, eliminação da caixa de baterias e placa base, IP66 ao nível do convés) | *Arch. §20.1; Estudo CG §9; log 2026-07-19* |
| Elétrica | Três circuitos independentes; bus bars e fusível principal de 100 A eliminados; referência por GND de sinal | *Arch. §20.2; log 2026-07-19* |
| Estrutura | Pele híbrida (contraplacado 3 mm + proa em fibra); longarinas de convés 20×10 como ponto de aparafusamento | *Arch. §18.1* |
| Segurança | Dois loop keys XT90-S (um por casco) como corte manual da Fase 1; TEST-011 nos dois ramos | *Arch. §20.3; log 2026-07-19* |
| Software | Máquina de estados DISARMED/ARMED; STOP prioritário; reconexão não arma; heartbeat 5 Hz | *log 2026-07-21* |

## 3. Decisões ainda abertas

| ID / tema | Estado | Suporte |
|---|---|---|
| OPEN-002 | **Modelo final dos waterjets** ainda "a definir" no Apêndice B, apesar de a BOM já listar o kit 2440 KV4500 — **inconsistência a resolver** (ver §4) | *Arch. Tabela 17 vs BOM* |
| OPEN-005 | Ligação final do GPS se a UART estiver ocupada | *Arch. Tabela 17* |
| OPEN-007 | Telemetria em tempo real (futura) | *Arch. Tabela 17* |
| OPEN-008 | **Kill-switch remoto independente** (ELRS 868 MHz planeado) — **obrigatório antes de operação sem corda** | *Arch. Tabela 17, §2.1* |
| §17.9 a | Modelo, impermeabilização e refrigeração dos ESCs | *Arch. §17.9* |
| §17.9 b | Geometria final dos cascos e detalhe das travessas (incl. aligeiramento 45×40→45×20) | *Arch. §17.9; Estudo CG §9* |
| §17.9 c | Tipo exato de epóxi, tecido e acabamento compatível com XPS | *Arch. §17.9, §18.1* |
| §17.9 d | Posição final das baterias após pesagem e ensaio de flutuação | *Arch. §17.9; Estudo CG §11* |
| §17.9 e | **Valor final dos fusíveis por ramo após medição de corrente** | *Arch. §17.9; log 2026-07-17* |
| Firmware | Valor final do timeout do failsafe (atual ≈ 1,1 s) a congelar após testes com ESCs | *Arch. REQ-SW-001; log 2026-07-21* |
| I/O | Regra udev para fixar a porta série do ESP32 (ainda em `/dev/ttyUSB0` fixo) | *log 2026-07-20/21* |

---

## 4. Contradições entre documentos

**C-01 — Posição da caixa IP66 (estudo de CG vs blueprint v6). RESOLVIDA a favor do blueprint.**
O estudo de CG recomenda a IP66 **suspensa entre as travessas com fundo a z = 100 mm**, dando z_G ≈ 100 mm (*Estudo CG §9, Tabela 6.1 linha C*). A verificação geométrica 3D corrigiu isto: o **túnel entre cascos tem 118 mm** e a caixa tem **155 mm** de largura, pelo que **não pode descer abaixo do convés**; fica **pousada em 4 calços de 6 mm a z = 152 mm**, com z_G real **≈ 107 mm** (*Arch. §20.1; Blueprint v6 folha 1 e 2 "CORREÇÃO v6"; log 2026-07-19*). **Precedência: blueprint v6 + Arch. v1.11** (mais recentes e geometricamente verificados). O estudo de CG assume-o e declara que não teve acesso à arquitetura/log/STEP (*Estudo CG §1 nota*). *Correção documental mínima: anexar errata ao estudo de CG remetendo a posição da IP66 e o z_G para a v6.*

**C-02 — Posição da travessa T2 e posição ótima das baterias.**
Estudo de CG usa **T2 em x ≈ 403** e posição ótima das baterias **x ≈ 270 mm** (*Estudo CG §11, Tabela 0*). Blueprint v6 fixa **T2 em X = 485** e alojamentos em **X = 341** por restrição geométrica (*Blueprint v6 folha 2; log 2026-07-19 "erratas"*). **Precedência: blueprint v6.** O próprio log regista a errata (x≈270 não é construível).

**C-03 — Profundidade do alojamento das baterias.**
Estudo de CG indica **55 mm** de profundidade (*Estudo CG §13*); a errata do log corrige para **101 mm desde o convés** (fundo a z = 45) (*log 2026-07-19*). **Precedência: log/blueprint v6.**

**C-04 — BOM v1 (2026-07-06) globalmente desatualizada face à v1.11.** *(Confirmado pelo responsável.)*
A BOM ainda reflete a arquitetura **anterior** à v1.11:
- lista **fusível principal 100 A** e **bus bars positivo e negativo** — todos **eliminados** na v1.11 (*Arch. §20.2, Tabela 14*);
- lista **1× LiPo 5000** e **1× LiPo 2200** — a v1.11 exige **2× LiPo 5000** + 1× 2200 (*Arch. REQ-ELE-001*);
- lista **adaptador XT60→XT90** em vez de **2× loop key XT90-S**;
- **não inclui**: 2.ª LiPo 5000, loop keys XT90-S, divisores de tensão para o ADS1015, recetor ELRS 868 MHz, multímetro.

**Precedência: Arch. v1.11.** *Correção mínima: emitir BOM v2 alinhada com a Tabela 14 da v1.11 (bus bars/fusível 100 A removidos; +1 LiPo 5000; +2 loop keys; +2 divisores; +ELRS; +multímetro).*

**C-05 — Estado do fusível de ramo: "confirmado" vs princípio de proteção do cabo.**
A Tabela 7 da arquitetura marca os fusíveis de ramo de 35–40 A como **"Confirmado com especificação do motor/ESC"** (*Arch. Tabela 7*). Isto é uma confirmação por **DATASHEET**, não por **MEDIÇÃO**: o fusível protege o **cabo** e deve ser dimensionado com corrente medida, perfil temporal e temperatura, não só pela corrente nominal do ESC (princípio de engenharia; *Arch. §17.9 e; log 2026-07-17 baixou o principal para "estimativa"*). **Recomendação: reclassificar o estado para "estimado — a validar por medição" até TEST de corrente.**

---

## 5. Valores estimados que exigem medição

Todos os valores abaixo estão marcados **"E" (estimado)** ou derivam de datasheet; nenhum foi pesado/medido (*Estudo CG Tabela 5.1 e §15; Arch. §5.3 nota final*).

| Grandeza | Valor atual (origem) | Medição necessária |
|---|---|---|
| Massa de cada componente | waterjet+motor 560 g, ESC 160 g, IP66+eletrónica 320+280 g, LiPo 5000 420 g (E) | Pesagem individual |
| Massa total | ≈ 6,2 kg (calculado de densidades) | Pesagem do conjunto montado |
| z_G / x_G | 107 / 474 mm (calculado) | Recalcular com massas reais + ensaio de flutuação |
| Calado / trim / bordo livre | 39 / caimento leve / ~109 mm (calculado) | Ensaio de flutuação com massas equivalentes |
| Corrente dos motores (contínua, pico de arranque, 2 motores em simultâneo) | ~54 A combinada (datasheet) | Medição com pinça/shunt → dimensionar fusíveis (C-05) |
| Neutro, gama de comando e resposta do ESC | não medido | Bancada 1 ESC (TEST-003) |
| Empuxo estático | 2–3 kgf combinados (estimado) | Ensaio de empuxo (TEST-005) |
| Autonomia / queda de tensão | 30–60 min a 30 % (estimado) | Medição em ensaio |
| Timeout do failsafe | ≈ 1,1 s (medido em bancada, sem motores) | Confirmar com ESC ligado |

---

## 6. Interfaces mecânicas críticas

1. **Waterjet ↔ popa (transom).** Fixação a **transom insert de contraplacado 9–10 mm** laminado à estrutura; **parafusos nunca diretos no XPS**; furos selados com epóxi antes da montagem (*Arch. §17.3; Blueprint v6 folha 2 peça 10*). Geometria da tomada de água, altura do jato e acesso aos parafusos **a confirmar com o componente real** antes de cortar a popa.
2. **Travessa ↔ casco.** Ligação às **longarinas de convés 20×10 mm** embutidas no XPS, não à espuma nem à pele fina (*Arch. §18.1; Blueprint v6 folha 2 peça 2a/2b*).
3. **Retenção da caixa IP66.** 4 calços de 6 mm + **ripas aparafusadas às faces de T1/T2** em zona reforçada com anilhas largas (*Blueprint v6 folha 2 peças 21–22*).
4. **Alojamento das baterias no XPS.** Forro de contraplacado 3 mm selado a epóxi; paredes de XPS remanescentes **30 mm (interior) / 18 mm (exterior) / 39 mm por baixo** — margens finas, a verificar na construção (*Blueprint v6 folha 2 notas*).
5. **Folgas do vão T1–T2.** Escotilha a 3,5 mm de T1; caixa IP66 com **3 mm em planta** para as escotilhas e **6,5 mm por topo** — **exigem disposição à escala real antes de cortar** (*Blueprint v6 folhas 1 e 3; log 2026-07-19 próximo passo*).

## 7. Interfaces elétricas críticas

1. **Referência de GND entre potência e eletrónica** feita **exclusivamente** pelos fios de GND de sinal dos ESCs até ao ESP32, num único ponto na IP66 (correntes de mA). Deixou de existir barramento negativo comum; a ligação em estrela de §17.6 fica sem efeito (*Arch. §20.2; log 2026-07-19*). **Modo de falha a vigiar:** se esse fio fino for o único retorno e abrir, perde-se a referência do sinal.
2. **Sense de tensão das baterias pelo ADS1015** por divisores resistivos a jusante do loop key. **Garantir que nenhuma entrada excede o limite do ADS1015 e que os divisores não criam caminho de corrente entre circuitos independentes** (*Arch. §20.2; princípio ADS1015*). Dimensionar divisor (≈10 kΩ na origem indicado no log 2026-07-19).
3. **Isolamento das saídas BEC dos ESCs** enquanto a eletrónica for alimentada pelo DC-DC dedicado (*Arch. §17.6, §20.2*).
4. **Fusível 40 A por ramo junto à bateria** + 10 A na eletrónica; valores **a validar por medição** (C-05).
5. **Alimentação do RPi pelos pinos GPIO** (2/4 a 5 V; 6/14 GND) com condensador 470–1000 µF; **proibida alimentação simultânea USB-C + GPIO** (*Arch. §19.1*). Risco já materializado: **corrupção do microSD por corte de energia** (*Arch. §19.3*).
6. **Loop key XT90-S em série no positivo**, um por casco; sequência: eletrónica primeiro (ESP32 em neutro) → inserir chaves; desarme pela ordem inversa (*log 2026-07-19*).

## 8. Interfaces de software críticas

1. **Protocolo Pi ↔ ESP32** `L:<%> R:<%>\n`, USB Serial, newline como delimitador; parser não bloqueante (*Arch. §7.1; log 2026-07-20*). **Aberto:** parser lê ocasionalmente meia linha e há `COMANDO INVALIDO` inicial por lixo no buffer — inofensivos mas por limpar (*log 2026-07-21*).
2. **Heartbeat 5 Hz (200 ms)** no estado ARMED vs **timeout do failsafe ≈ 1,1 s** — margem confortável, a congelar com ESCs (*Arch. REQ-SW-001; log 2026-07-21*).
3. **Máquina de estados** com arranque em DISARMED, STOP prioritário, reconexão que **não arma sozinha** (*log 2026-07-17, 2026-07-21*).
4. **Barramento I2C partilhado** BNO055 + ADS1015 por endereço; **detetar desconexão e estado inválido** (*Arch. §6.1; princípio sensores*).
5. **Estado armado/desarmado por casco lido pelo sense de tensão**; o modo autónomo deve **recusar arming com um casco desarmado** e sem fix GPS válido (SAFE-003) (*log 2026-07-19*).
6. **Fonte de verdade única em Git** com fluxo editar-no-PC → push → pull no Pi (*log 2026-07-21*).

---

## 9. Análise preliminar de riscos

Riscos herdados (*Arch. Tabela 13*) mais os novos modos introduzidos pela v1.11:

| ID | Perigo | Causa | Consequência | Prob. | Sev. | Mitigação / deteção | Estado |
|---|---|---|---|---|---|---|---|
| R-01 | Motores ativos inesperadamente | Comando errado, bug de estado, reconexão | Lesão / perda de controlo | Média | Alto | Máquina de estados, STOP prioritário, failsafe, loop keys, **bancada contida** | Parcial (loop key em falta) |
| R-02 | Sobrecorrente / fusível mal dimensionado | Fusível por datasheet, não medido (C-05) | Cabo queimado, incêndio | Média | Alto | **Medir corrente antes de congelar fusível**; cabo 6 mm² | Aberto |
| R-03 | Entrada de água na IP66 modificada | Furos/bucins mal executados | Perda de eletrónica | Média | Alto | Bucins PG7/PG9, laços de gotejamento, teste de vedação | A construir |
| R-04 | LiPo nos alojamentos do XPS | Contacto com XPS, sem respiro, curto | Fogo | Baixa/Média | Alto | Forro selado, respiro, fusível junto à bateria, **carregar fora do barco** | Regra definida |
| R-05 | Corte de energia sob carga (ESC) | Remoção do loop key com motores a rodar | Comportamento imprevisível do ESC | Média | Alto | Potência limitada, testes progressivos, TEST-011 | Aberto (RISK-009) |
| R-06 | Descarga assimétrica das 2 baterias de propulsão | Topologia de 3 circuitos | Deriva / trim | Média | Médio | Sair com cargas iguais, sense por ADS1015, compensação por software | Novo (v1.11) |
| R-07 | Corrupção do microSD | Corte de alimentação durante escrita | Perda do sistema | Média | Médio/Alto | `sudo poweroff`, backups em Git, shutdown controlado (futuro) | Materializado (§19.3) |
| R-08 | Ingestão de cabos pelos waterjets | Cabos soltos no convés | Perda de propulsão / dano | Baixa/Média | Alto | Conduíte fixo, sem cabos soltos, afastados da admissão | Regra definida |
| R-09 | Perda de comunicação / falha do RPi | Wi-Fi, SO, USB | Barco sem comando | Média | Alto | Failsafe por timeout do ESP32, futura ELRS/recall | Parcial |
| R-10 | Ausência de kill-switch remoto | ELRS ainda não adquirido | Sem corte à distância | Alta (atual) | Alto | **Só operar preso por corda, perto da margem** até ELRS | Aberto (OPEN-008) |
| R-11 | Perda do barco / GPS inválido | Sem fix, deriva | Perda do protótipo | Média | Alto | Não armar sem fix (SAFE-003), corda de recuperação, recall | Parcial |
| R-12 | Interferência magnética no BNO055 | Proximidade de motores/cabos | Heading errado | Média | Médio | Afastar de motores/cabos, validar coerência heading↔movimento | A validar |

## 10. Testes obrigatórios **antes de integrar os ESCs** (energizar potência)

Pré-condição transversal: **bancada mecanicamente contida, potência limitada, meio imediato de desarme, operador presente** (*Arch. §10.1, "Regras de Operação"*).

1. **TEST-001 — ESP32 isolado:** comandos válidos aceites, inválidos → STOP. *Validado em bancada* (*Arch. Tabela 12; log 2026-07-20*).
2. **TEST-002 — Failsafe por timeout:** motores em STOP após timeout. *Validado ≈ 1,1 s sem motores* (*log 2026-07-21*) — reconfirmar com ESC.
3. **TEST-007 — Pi + ESP32 ponta a ponta** com máquina de estados e logging. *Validado sem potência* (*log 2026-07-21*).
4. **Loop key + cadeia de potência protegida por fusível montada e verificada** (continuidade, polaridade) — **bloqueado: loop keys e multímetro por adquirir** (*log 2026-07-19*).
5. **Medição de corrente do ESC** (neutro, arranque, contínua) para **congelar o fusível de ramo** (C-05, R-02) — **TEST-003 sem carga perigosa**.
6. **TEST-011 — Corte manual (remoção do loop key) nos dois ramos**, com verificação de ausência de movimento durante o arming.
7. **Calibração e verificação de sentido de rotação de cada ESC**, um de cada vez (não assumir dois ESCs idênticos — princípio 14).

## 11. Testes obrigatórios **antes de colocar o barco na água**

1. **Teste de estanquidade dos cascos** sem eletrónica (*Arch. §17.7 passo 6*).
2. **Teste de vedação da caixa IP66 já perfurada** (bucins + laços de gotejamento) — IP66 não é garantido após furar (R-03).
3. **Ensaio de flutuação com massas equivalentes**: medir **calado, trim e bordo livre reais** e recalcular z_G/x_G (*Arch. §17.7 passo 7; Estudo CG §15*).
4. **Disposição à escala real do vão T1–T2** para confirmar folgas de 3 / 3,5 / 6,5 mm (*log 2026-07-19*).
5. **TEST-004 (2 ESCs)** e **TEST-005 (waterjets em água, potência baixa, pulsos curtos)** em ambiente controlado.
6. **TEST-008/009 — GPS (fix válido) e BNO055 (heading coerente)**, com verificação de interferência magnética (R-12).
7. **Meio de recuperação por corda** e **kill remoto** compatíveis com o risco antes de qualquer teste sem corda (OPEN-008, R-10).
8. **TEST-006 — barco preso por corda:** responde e **para imediatamente** quando comandado.

---

## 12. Documentação em falta

Documentos derivados recomendados e ainda **não emitidos** como peças autónomas (*Arch. §15, Tabela 15*), mais os exigidos pela função de Engenheiro-Chefe:

- **BOM v2** (alinhada com v1.11 — ver C-04). *Prioridade alta.*
- **Electrical Architecture** (esquema KiCad dos 3 circuitos, fusíveis, divisores, GND de sinal). *Alta — próximo passo do log 2026-07-19.*
- **Test Plan** autónomo com procedimento, critérios de aceitação e aborto por teste. *Alta.*
- **Software Architecture** (módulos comms/control/logging, máquina de estados, protocolo). *Alta.*
- **Risk Register** vivo (formalizar §9). *Média/Alta.*
- **Mass Budget** vivo (folha editável para recálculo pós-pesagem). *Alta.*
- **Power Budget** (corrente/autonomia por circuito). *Média.*
- **Interface Control Document** (mecânicas, elétricas, software). *Média.*
- **Mechanical Architecture** consolidada. *Média.*
- **Assembly Procedure, Pre-Launch Checklist, Post-Test Inspection Checklist.** *Média.*
- **Decision Log / Change Requests / Open Issues** (hoje dispersos no Apêndice B e no log). *Média.*
- **Errata ao estudo de CG** (C-01/C-02/C-03). *Baixa/Média.*

---

## 13. Dez próximas ações, por prioridade

1. **Adquirir** loop keys XT90-S (×2 + sobresselente), 2.ª LiPo 5000, divisores de tensão, recetor ELRS 868 MHz e **multímetro fiável** (*log 2026-07-19*). — *bloqueia toda a integração de potência.*
2. **Pesar todos os componentes reais** e recalcular z_G/x_G com as fórmulas do estudo de CG **antes de qualquer corte** (*Estudo CG §15; log 2026-07-19*).
3. **Disposição à escala real do vão T1–T2** (escotilhas + IP66) para confirmar folgas de 3 / 3,5 / 6,5 mm.
4. **Emitir BOM v2** alinhada com a v1.11 (remover bus bars e fusível 100 A; +1 LiPo, +2 loop keys, +2 divisores, +ELRS, +multímetro).
5. **Anexar errata ao estudo de CG** (posição da IP66, T2 e profundidade do alojamento — C-01/02/03).
6. **Formalizar Test Plan e Risk Register** autónomos (§9, §10, §11) com critérios de aceitação/aborto observáveis.
7. **Desenhar o esquema elétrico KiCad** dos três circuitos, incluindo dimensionamento do divisor do ADS1015 e ponto único de GND de sinal.
8. **Continuar o software** (heading hold com fontes simuladas, limpeza do parser, filtro do `COMANDO INVALIDO`, regra udev) — não depende de hardware novo (*log 2026-07-21*).
9. **Preparar bancada de caracterização de 1 ESC** (contenção mecânica, potência limitada, medição de corrente) — a executar **só após** chegarem loop key e multímetro.
10. **Construir amostras de laminação XPS + epóxi** e validar compatibilidade epóxi/primer/tinta antes de cortar os cascos (*Arch. §17.7 passos 4–5*).

---

## Síntese executiva

### Cinco riscos mais importantes
1. **R-10 — ausência de kill-switch remoto** (OPEN-008): limita qualquer operação a "preso por corda, perto da margem".
2. **R-02 / C-05 — fusível de ramo por datasheet, não medido:** protege o equipamento mas talvez não o cabo.
3. **R-05 — corte de energia sob carga (ESC):** comportamento imprevisível ao remover o loop key com motores a rodar.
4. **R-03 — estanquidade da IP66 após furação:** IP66 não é garantido depois de abrir furos para bucins.
5. **R-06 — descarga assimétrica das duas baterias de propulsão:** modo de falha novo da topologia de três circuitos.

### Cinco medições mais urgentes
1. **Pesagem individual** de todos os componentes (substituir os "E" da Tabela 5.1).
2. **Corrente do ESC** — neutro, arranque e dois motores em simultâneo — para congelar o fusível de ramo.
3. **Calado e trim reais** em ensaio de flutuação com massas equivalentes.
4. **Neutro e gama de comando de cada ESC**, um de cada vez.
5. **Tensão e continuidade** da cadeia de potência com multímetro antes de energizar.

### Cinco decisões a congelar
1. **Valor do fusível de ramo** (após medição de corrente).
2. **Timeout final do failsafe** (após teste com ESC ligado).
3. **Posição longitudinal final das baterias** (após pesagem e flutuação — alvo x_G 0–20 mm à ré do LCB).
4. **Modelo/impermeabilização/refrigeração dos ESCs** (§17.9 a) e fecho formal de OPEN-002.
5. **Ligação final do GPS** (OPEN-005) e regra udev da porta do ESP32.

### Recomendação do Engenheiro-Chefe

**Para continuar o trabalho de software e a preparação mecânica: GO WITH CONDITIONS.**
**Para energizar os ESCs / integrar potência: NO-GO até às condições abaixo.**

Justificação: as duas camadas de segurança de software (heartbeat + failsafe do ESP32) estão validadas em bancada e a arquitetura v1.11 está coerente entre a arquitetura, o blueprint v6 e o STEP. Mas **falta o corte físico (loop key), falta instrumentação (multímetro) e nenhuma massa/corrente foi medida** — três pré-condições inegociáveis para tocar em potência. A BOM está desatualizada e o dimensionamento do fusível é por datasheet, não por medição.

### Condições objetivas para passar a **GO** (integração de potência)
1. Loop keys XT90-S e multímetro **em mãos**; cadeia de potência por casco montada e **verificada em continuidade e polaridade**.
2. **Corrente do ESC medida** e **fusível de ramo dimensionado** em função do cabo e do perfil temporal (fecha C-05/R-02).
3. **TEST-011 aprovado** nos dois ramos (remoção do loop key sem comportamento errático) e **caracterização de 1 ESC** concluída (neutro, gama, sentido).
4. **Bancada mecanicamente contida**, potência limitada e operador presente (*Arch. §10.1*).
5. **Failsafe reconfirmado com ESC ligado** e timeout congelado.

### Condições adicionais para **GO de teste em água**
6. Estanquidade dos cascos e da IP66 furada aprovada; ensaio de flutuação com calado/trim medidos.
7. **Corda de recuperação** e, para operação sem corda, **kill remoto ELRS** operacional (fecha OPEN-008/R-10).

> Regra de reversão: qualquer condição que falhe volta o estado a **NO-GO de potência**. Nenhuma decisão desta revisão fecha um OPEN sem a evidência correspondente.
