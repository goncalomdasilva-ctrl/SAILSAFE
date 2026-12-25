# SAILSAFE · Lista de compras: câmara, rádio e corte

Preços vistos a 25-12-2026 nas páginas das lojas, com IVA e **sem portes**. Algumas páginas podem estar desatualizadas: confirmar preço e stock antes de pagar.

## 1. Comprar

| Peça | Qtd | Loja | Preço un. | Total |
| --- | --- | --- | --- | --- |
| [LilyGO LoRa32 V2.1_1.6.1, 868 MHz, antena incluída](https://www.botnroll.com/en/esp32/5058-lora32-v2-1-1-6-esp32-t3-s3-paxcounter-sx1276-version-866mhz-oled-0-96-sd-card-slot-lilygo-q168.html) | 2 | Botnroll | 28,20 € | 56,40 € |
| [Relé Rayex AM3-12CF, 12 V, 80 A](https://mauser.pt/catalog/product_info.php?products_id=083-0025) | 2 | Mauser | 5,56 € | 11,12 € |
| [Módulo MOSFET LR7843 com optoacoplador](https://www.botnroll.com/en/solid-state/3139-power-mosfet-module-lr7843-hexfet-30vdc-161a.html) | 2 | Botnroll | 1,95 € | 3,90 € |
| **Subtotal rádio e corte** | | | | **71,42 €** |
| Raspberry Pi Camera Module 3 Wide (SC0874) | 1 | ver abaixo | | |

### Onde comprar a câmara

| Loja | Preço | Nota |
| --- | --- | --- |
| [Mauser](https://mauser.pt/095-1332/raspberry-pi-camera-module-3-wide-sc0874-modulo-de-camara-v3-oficial-raspberry-pi-12mp-120) | 39,99 € | É a Wide confirmada, a mais barata |
| [Botnroll](https://www.botnroll.com/en/cams/4930-raspberry-pi-camera-module-v3-12mp-120.html) | 42,70 € | É a Wide confirmada; vem na mesma encomenda dos LoRa |
| [Fnac](https://www.fnac.pt/SearchResult/ResultList.aspx?Search=raspberry+pi+camera+module+3) | 51,08 €, portes grátis | Com o cartão de 50 € pagas 1,08 €. **O anúncio não diz se é a Wide** |

**Total:** 111,41 € com a câmara da Mauser, ou 72,50 € do teu bolso com o cartão Fnac.

## 2. Miudezas, sem preço confirmado

Estimativa minha: 15 a 25 € no total.

- 1 extensão SMA macho → SMA fêmea de painel, com O-ring, 15 a 20 cm
- 1 retalho de acrílico de 3 mm, 60 × 40 mm (loja de acrílicos ou reclamos; na Leroy Merlin não encontrei 3 mm em formato pequeno)
- Borracha EPDM de 1,5 mm, 60 × 40 mm
- 4 parafusos M3 × 20 inox, porcas e anilhas vedantes; 4 M2 × 6 e porcas
- 2 díodos 1N4007
- Terminais Faston de 9,5 mm e 6,3 mm, para o cabo que usares
- 1 interruptor para o corte em terra e 1 powerbank pequena
- PETG para o aro e o suporte; sílica gel

## 3. Comparação com o que já existe

| Peça | Nos registos do projeto | Falta |
| --- | --- | --- |
| Raspberry Pi 4, ESP32 DevKit, conversor 5 V | Em mãos | Nada. O DevKit continua só para os motores |
| 2 ESC ZTW Shark 40 A e 2 motores com jato | Em mãos | Nada |
| GPS NEO-8M, BNO055, ADS1015 | Em mãos e a responder | Nada |
| Caixa IP66 204 × 155 × 100 | Em mãos (306 g) | Medir a altura da tampa |
| LiPo 3S 2200 | Em mãos | Nada |
| LiPo 3S 5000 | O log de 25-09 diz que só há uma; hoje disseste que são duas | Confirmar |
| Loop key XT90-S e fusível de 30 A | Em mãos, sem quantidade registada | São precisos dois conjuntos |
| Relés, módulos de comando, rádio, câmara | Não existem | Secção 1 |
| Recetor RC, emissor e 2 módulos RC-switch (lista da v1.12) | Não existem | Deixam de ser precisos, se OPEN-020 for aceite |

## 4. Não comprar

- **Cabo RP-SMA** da Mauser (047-3555): parece igual, mas não é SMA.
- **Base de relé já cablada** para a potência: os fios são de 2,5 mm².
- **Módulos LoRa de 433 MHz**, como o Ra-02.
- **Placas LoRa diferentes** entre si. A LilyGO T3-S3 da Mauser custa 25,25 €, mas só havia uma.
- **AI HAT+ ou AI HAT+ 2**: não funcionam no Raspberry Pi 4.
