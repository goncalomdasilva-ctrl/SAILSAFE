# SAILSAFE · Lista de compras: câmara, rádio e corte

Atualizada a 26-12-2026, depois de medida a caixa. Preços vistos a 25-12 nas páginas das lojas, com IVA e **sem portes**. Algumas páginas podem estar desatualizadas: confirmar preço e stock antes de pagar. O que comprar primeiro está em `Tarefas_2026-12-26.md`.

## 1. Comprar

| Peça | Qtd | Loja | Preço un. | Total |
| --- | --- | --- | --- | --- |
| [LilyGO LoRa32 V2.1_1.6.1, 868 MHz, antena incluída](https://www.botnroll.com/en/esp32/5058-lora32-v2-1-1-6-esp32-t3-s3-paxcounter-sx1276-version-866mhz-oled-0-96-sd-card-slot-lilygo-q168.html) | 2 | Botnroll | 28,20 € | 56,40 € |
| [Relé Rayex AM3-12CF, 12 V, 80 A](https://mauser.pt/catalog/product_info.php?products_id=083-0025) | 2 | Mauser | 5,56 € | 11,12 € |
| [Módulo MOSFET LR7843 com optoacoplador](https://www.botnroll.com/en/solid-state/3139-power-mosfet-module-lr7843-hexfet-30vdc-161a.html) | 2 | ~~Botnroll~~ feito por nós, secção 5 | 1,95 € | 3,90 € |
| [Cabo de 6 fios de 0,22 mm², Ø4,5 mm, ao metro](https://mixtronica.com/cabos-em-rolo-audio-video-informatica/22290-cabo-6-condutores-0-22mm-metro.html) | 2 m | Mixtrónica | 0,49 € | 0,98 € |
| **Subtotal rádio, corte e cabo** | | | | **72,40 €** |

**Bucins: não comprar.** Os dois PG7 que já tens servem para o cabo de 4,5 mm, e a caixa e a madeira foram desenhadas para eles.

O cabo da Mixtrónica é de alumínio cobreado (CCA), que parte com mais facilidade do que o cobre. Se encontrares igual em cobre, é melhor. Qualquer cabo de alarme de 6 × 0,22 com 4 a 6 mm de diâmetro serve.

### Onde comprar a câmara (Raspberry Pi Camera Module 3 Wide, SC0874)

| Loja | Preço | Nota |
| --- | --- | --- |
| [Mauser](https://mauser.pt/095-1332/raspberry-pi-camera-module-3-wide-sc0874-modulo-de-camara-v3-oficial-raspberry-pi-12mp-120) | 39,99 € | É a Wide confirmada, a mais barata |
| [Botnroll](https://www.botnroll.com/en/cams/4930-raspberry-pi-camera-module-v3-12mp-120.html) | 42,70 € | É a Wide confirmada; vem na mesma encomenda dos LoRa |
| [Fnac](https://www.fnac.pt/SearchResult/ResultList.aspx?Search=raspberry+pi+camera+module+3) | 51,08 €, portes grátis | Com o cartão de 50 € pagas 1,08 €. **O anúncio não diz se é a Wide** |

**Total:** 112,39 € com a câmara da Mauser, ou 73,48 € do teu bolso com o cartão Fnac.

## 2. Miudezas, sem preço confirmado

Estimativa minha: 15 a 25 € no total.

- 1 extensão SMA macho → SMA fêmea de painel, com O-ring, 15 a 20 cm
- 1 retalho de acrílico de 3 mm, 64 × 32,5 mm (loja de acrílicos ou reclamos; na Leroy Merlin não encontrei 3 mm em formato pequeno). O desenho está em `janela_acrilico_3mm.dxf`
- Borracha EPDM de 1,5 mm, 64 × 32,5 mm
- 4 parafusos M3 × 20 inox, porcas e anilhas vedantes
- 4 parafusos M2 × 8 de cabeça de embeber e porcas M2, para a câmara
- Pinos macho de 2,54 mm (2 por ESC), para encaixar na ficha do ESC
- 3 resistências de 10 kΩ e 3 de 2 kΩ, se ainda não estiverem separadas
- 2 díodos 1N4007
- Terminais Faston de 9,5 mm e 6,3 mm, para o cabo que usares
- 1 interruptor para o corte em terra e 1 powerbank pequena
- PETG para as 7 peças impressas: cerca de 90 g; sílica gel

### Para prender tudo (acrescentado a 26-12)

Também sem preço procurado.

| Peça | Quantidade | Para quê |
| --- | --- | --- |
| Espaçadores M2,5 × 20 macho-fêmea, **em latão** | 4 | Apertam o Raspberry Pi e seguram a ponte. O ferro baralha a bússola |
| Parafusos M2,5 × 6, de latão | 4 | Ponte aos espaçadores |
| Parafusos autorroscantes 4,2 × 9,5, de cabeça de embeber | 6 | Tabuleiro aos pinos da caixa |
| Parafusos M2 × 6, de latão ou inox | 8 | Placa de rádio e BNO055 à ponte. Fazem rosca no plástico |
| Parafusos M3 × 20, de latão ou inox | 4 | Mesa da antena e placa do GPS à ponte. Idem |
| Parafusos M3 × 8 | 4 | Placa de ligações ao tabuleiro. Idem |
| Parafusos de madeira 3 × 10, inox | 4 | Bases das chaves de corte ao convés |
| Fita de velcro de 20 mm | 0,5 m | Bateria de 2200 ao tabuleiro |
| Cintas de 20 mm **com fivela** | 2, de 0,5 m ou mais | Seguram a caixa ao barco |
| Fita da câmara, 15 vias, 30 cm | 1 | A de 20 cm que vem com a câmara chega à justa |

### Para arrumar os fios (acrescentado a 26-12)

Corresponde à arrumação da secção 11 de `Camara_radio_corte_v1.md`. **Sem preço procurado**; ver primeiro o que já há em casa. Os comprimentos já trazem 10 % a mais.

| Peça | Quantidade |
| --- | --- |
| Placa perfurada de 70 × 90 mm | 1 |
| Barras de pinos fêmea de 2,54 mm, para encaixar o ESP32 | 2 |
| Bornes de aparafusar de 3 vias, passo **5,0 mm**, dois encostados por casco (o de 3,5 mm não acerta nos furos da placa) | 4 |
| Fichas pequenas de 3 e de 4 vias (rádio e sensores) | 1 de cada |
| Condensadores de 1 µF | 3 |
| Interruptor estanque de 12 mm, para 5 A ou mais a 12 V | 1 |
| Cabos USB curtos **com dados**: USB-A para USB-C (ESP32 dos motores) e USB-A para **micro-USB** (placa de rádio) | 1 de cada |
| Fio de silicone 12 AWG, vermelho e preto | 1,5 m e 1,2 m |
| Fio de 1,5 mm², vermelho e preto | 0,5 m e 0,3 m |
| Fio de 0,75 mm², vermelho, preto e azul | 0,6 m, 0,5 m e 0,3 m |
| Fio de 0,22 mm², várias cores | cerca de 0,5 m de cada |
| Fichas XT90, um par por bateria de motor, e XT60, um par para a de 2200 | conforme o que as baterias trazem |
| Tubo de silicone de 5 mm por fora | 1 m |
| Manga termorretrátil e abraçadeiras | sortido |

Os dois painéis do motor, de 150 × 80 × 4 mm, saem da sobra do contraplacado.

## 3. Comparação com o que já existe

| Peça | Nos registos do projeto | Falta |
| --- | --- | --- |
| Raspberry Pi 4, ESP32 DevKit, conversor 5 V | Em mãos | Nada. O DevKit continua só para os motores |
| 2 ESC ZTW Shark 40 A e 2 motores com jato | Em mãos | Nada |
| GPS NEO-8M, BNO055, ADS1015 | Em mãos e a responder | Nada |
| Caixa IP66, 200 × 156 × 100 na aba | Em mãos (306 g) e medida a 26-12 | Nada |
| 2 bucins PG7, ligadores WAGO e cabo solar para as chaves | Em mãos | Nada |
| LiPo 3S 2200 e fusível em linha | Em mãos (fusível confirmado a 25-12) | Nada |
| LiPo 3S 5000 | O log de 25-09 diz que só há uma; hoje disseste que são duas | Confirmar |
| Loop key XT90-S e fusível de 30 A | Em mãos, sem quantidade registada | São precisos dois conjuntos |
| Relés, módulos de comando, rádio, câmara | Não existem | Secção 1 |
| Recetor RC, emissor e 2 módulos RC-switch (lista da v1.12) | Não existem | Já não são precisos (OPEN-020 aceite a 26-12) |

## 4. Não comprar

- **Cabo RP-SMA** da Mauser (047-3555): parece igual, mas não é SMA.
- **Base de relé já cablada** para a potência: os fios são de 2,5 mm².
- **Módulos LoRa de 433 MHz**, como o Ra-02.
- **Placas LoRa diferentes** entre si. A LilyGO T3-S3 da Mauser custa 25,25 €, mas só havia uma.
- **AI HAT+ ou AI HAT+ 2**: não funcionam no Raspberry Pi 4.

## 5. Tudo na Mauser (visto a 26-12)

Levantar numa loja Mauser é grátis; envio grátis a partir de cerca de 50 €. Preços e stock lidos pela pesquisa, não na página: confirmar no carrinho. Substitui a Botnroll para as placas de rádio.

| Peça | Ref. Mauser | Qtd | Preço un. |
| --- | --- | --- | --- |
| LilyGO T3 LoRa32 868 MHz V1.6.1 | 095-2527 | 2 | 23,20 € |
| Relé Rayex AM3-12CF | 083-0025 | 2 | 5,56 € |
| Placa perfurada 71 × 94 mm, furos isolados | 096-1322 | 1 | ver |
| Borne de 3 vias, 5,0 mm | 011-0910 | 4 | 0,33 € |
| Cabo USB-A para USB-C, 0,5 m | 047-2228 | 1 | 3,39 € |
| Cabo USB-A para micro-USB, 0,5 m (um no barco, outro para a placa de terra e a powerbank) | 047-2624 | 2 | 2,53 € |
| Terminal Faston 9,5 mm, 4 a 6 mm² (relé, 30 e 87) | 011-0614 | 6 | ver |
| Terminal Faston 6,3 mm, 1,5 a 2,5 mm² (relé, 85 e 86) | 011-0387 | 6 | ver |

**Peças para os dois interruptores do relé** (desenho em `Interruptor_do_rele.png`):

| Peça | Ref. Mauser | Qtd | Preço un. |
| --- | --- | --- | --- |
| Optoacoplador PC817, DIP-4 | 001-0558 | 3 (1 de reserva) | 0,21 € |
| MOSFET IRFZ44N, TO-220 | 002-0738 | 3 (1 de reserva) | 1,19 € |
| Díodo 1N4007 (vende-se em múltiplos de 10) | 007-0209 | 10 | 0,098 € |
| Resistências de ¼ W: 330 Ω, 1 kΩ e 10 kΩ | ver | 2 de cada | ver |

**Câmara: compra-se na Fnac**, com o cartão de 50 € (decidido pelo Gonçalo a 26-12). Antes de pagar, confirmar que é a Module 3 **Wide** (SC0874, 120°): o anúncio não o diz.

Não encontrado na Mauser:

- **Módulo MOSFET com optoacoplador.** Já não se compra: faz-se com peças soltas da Mauser (abaixo), para não pagar portes de outra loja.
- **Cabo de 6 × 0,22 ao metro**: só rolos de 100 m. Alternativa por aprovar: cabo de rede redondo, flexível e de cobre, com 4 a 6 mm de diâmetro. Tem 8 fios, usam-se 6.
- **Interruptor estanque para 5 A.** O de 12 mm IP65 só aguenta 2 A. Em bancada basta ligar e desligar a ficha XT60.

## 6. Encomenda final (26-12, à noite) — usar esta

Substitui as secções 1 e 5 no que for diferente. Preços e stock lidos pela pesquisa; confirmar no carrinho.

### Mauser, levantar na loja de Lisboa

Rua Engenheiro Manuel Rocha 33, Alvalade. Segunda a sexta, 9h–13h e 14h–18h. 218 435 990. Fechada a 26-12 e a 2-1.

| Peça | Ref. | Qtd | Total |
| --- | --- | --- | --- |
| LilyGO T3 LoRa32 868 MHz V1.6.1 | 095-2527 | 2 | 46,40 € |
| Relé Rayex AM3-12CF | 083-0025 | 2 | 11,12 € |
| Cabo USB-A para USB-C, 0,5 m | 047-2228 | 1 | 3,39 € |
| Cabo USB-A para micro-USB, 0,5 m | 047-2624 | 2 | 5,06 € |
| Cabo de rede CAT6a U/UTP 3 m, **de cobre** (cortar as fichas: faz de cabo de 6 fios) | 015-0564 | 1 | 5,03 € |
| PC817 | 001-0558 | 3 | 0,63 € |
| IRFZ44N | 002-0738 | 3 | 3,57 € |
| 1N4007 | 007-0209 | 10 | 0,98 € |
| Resistência 330 Ω ¼ W | 104-7570 | 2 | 0,20 € |
| Resistência 1 kΩ ¼ W (duas em série fazem os 2 kΩ dos divisores) | 104-6018 | 10 | 0,98 € |
| Resistência 10 kΩ | 104-7048 | 6 | 0,66 € |
| Condensador 1 µF 50 V | 004-0446 | 5 | 0,70 € |
| Borne de 3 vias, 5,0 mm | 011-0910 | 4 | 1,32 € |
| Barra de 20 pinos fêmea 2,54 mm | 012-0086 | 2 | 0,68 € |
| Barra de 20 pinos macho 2,54 mm | 012-0065 | 1 | 0,23 € |
| Fita da câmara, 15 vias, 30 cm | 016-0370 | 1 | 2,45 € |
| **Soma do que tem preço** | | | **83,40 €** |
| Placa perfurada | 096-1322 | 2 | ver |
| Espaçador M2,5 × 10 fêmea/macho, latão | 096-4841 | 8 | ver |
| Terminal Faston 9,5 mm / 6,3 mm | 011-0614 / 011-0387 | 6 + 6 | ver |
| Manga termorretrátil, vários diâmetros | ver na loja | — | ver |

O cabo CAT6a tem 8 fios de 26 AWG (cerca de 0,14 mm²), mais finos do que os 0,22 mm² previstos. Chega para sinais.
O fio de 12 AWG já não se compra: há cabo de 6 mm².

### Outros sítios

| O quê | Onde |
| --- | --- |
| Câmara Module 3 normal (EAN 5056561803241) | Fnac, com o cartão |
| Parafusos inox, anilhas, cintas, velcro, fio 2 × 1,5 mm² (3 m), tubo de silicone, borracha de 1,5 mm | Loja de ferragens |
| Acrílico 3 mm, 64 × 32,5 mm | Loja de acrílicos |

### Sem solução na Mauser, e sem pressa

- Extensão SMA de painel (15 a 20 cm): só para fechar a caixa. Perguntar ao balcão.
- Interruptor estanque de 5 A que caiba no furo de 12 mm: até lá, liga-se e desliga-se a XT60.

## 7. Encomendado na Mauser (27-12), a levantar na loja de Lisboa

Pago pelo Gonçalo: 15 referências da secção 6, carrinho de 89,15 €. Diferenças para a secção 6:

- **Não vieram:** cabos micro-USB, resistências de 10 kΩ (já há), espaçadores (imprimem-se em 3D), pinos macho
  (esgotados: usar fios jumper) e manga termorretrátil (pedir ao balcão).
- **R1 do interruptor do relé passa a 220 Ω**, que já há, em vez de 330 Ω. São 9,5 mA no LED do PC817, dentro do que a
  placa de rádio e o PC817 aguentam.
- Quantidades por múltiplos: 10 Faston de 6,3 mm e 5 bornes.
- O relé está anunciado como 80/60 A. Com fusível de 30 A por casco, qualquer dos valores chega.
- Já há em casa: fio de 1,5 mm² e de 6 mm², acrílico para a janela (confirmar 3 mm) e um kit Arduino.

Falta comprar: câmara (Fnac), parafusos, cintas, velcro, tubo e borracha (ferragens), extensão SMA.
