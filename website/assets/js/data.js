/* SAILSAFE — base de dados de componentes e subsistemas
   Geometria: o CAD atual (hardware/mechanical/tools), o mesmo que gera os
   ficheiros do carpinteiro. Dados técnicos: SAILSAFE_Architecture_v1_13.docx,
   corrigidos pelo Engineering_log.md até 2026-12-26. Onde o log e a
   arquitetura discordam, vale o log.
   status: 'validated' | 'planned' | 'estimated' | 'derived' | 'open'        */

export const SUBSYSTEMS = {
  structure:  { color: '#C99A5B', pt: 'Estrutura',   en: 'Structure' },
  power:      { color: '#E0483C', pt: 'Energia',     en: 'Power' },
  propulsion: { color: '#38BDF8', pt: 'Propulsão',   en: 'Propulsion' },
  compute:    { color: '#22C55E', pt: 'Computação',  en: 'Compute' },
  sensing:    { color: '#A855F7', pt: 'Perceção',    en: 'Sensing' }
};

const P = (pt, en) => ({ pt, en });

/* Uma ficha por peça do modelo. As que existem nos dois cascos (peça_dir e
   peça_esq) partilham a ficha: ver parte(). */
const PARTS = {
  /* ---------------- ESTRUTURA ---------------- */
  casco: {
    sub: 'structure', qty: 2, name: P('Casco', 'Hull'),
    desc: P('Contraplacado marítimo de okoumé de 4 mm à volta de um núcleo de XPS de célula fechada. A proa é uma cunha de faces planas, para sair direta da placa sem dobrar madeira.',
            '4 mm okoume marine plywood around a closed-cell XPS core. The bow is a flat-faced wedge, so it is cut straight from the sheet with no bent timber.'),
    specs: [P('804 × 116 × 146 mm', '804 × 116 × 146 mm'), P('Semiângulo de entrada: 15,5°', 'Entry half-angle: 15.5°'),
            P('As 108 peças do barco saem de uma placa de 2500 × 1250', 'All 108 parts of the boat come from one 2500 × 1250 sheet')],
    status: 'planned'
  },
  conves: {
    sub: 'structure', qty: 2, name: P('Convés', 'Deck'),
    desc: P('Fecha o casco por cima, com duas aberturas de serviço e um rasgo para a chave de corte. Só se cola depois de a espuma estar cortada e os cabos passados.',
            'Closes the hull from above, with two service openings and a slot for the loop key. It is only glued down once the foam is cut and the cables are run.'),
    specs: [P('Aberturas úteis de 155 × 55 mm', '155 × 55 mm clear openings'), P('4 mm', '4 mm')], status: 'planned'
  },
  espuma: {
    sub: 'structure', qty: 2, name: P('Núcleo de XPS', 'XPS core'),
    desc: P('Espuma de célula fechada: se a pele abrir uma fenda, o casco continua a flutuar. É cortada à mão, com rebaixos para a bateria, o painel do motor e os cabos.',
            'Closed-cell foam: if the skin cracks, the hull still floats. It is cut by hand, with pockets for the battery, the motor panel and the cables.'),
    specs: [P('592 × 108 × 138 mm por casco, mais a proa', '592 × 108 × 138 mm per hull, plus the bow')], status: 'planned'
  },
  alojamento: {
    sub: 'structure', qty: 2, name: P('Alojamento da bateria', 'Battery bay'),
    desc: P('Caixa de contraplacado selada a epóxi dentro da espuma, para a LiPo nunca tocar no XPS. O fundo fica a 80 mm da quilha, acima da linha de água.',
            'Epoxy-sealed plywood box inside the foam, so the LiPo never touches the XPS. Its floor sits 80 mm above the keel, higher than the waterline.'),
    specs: [P('Por dentro: 166 × 62 × 62 mm', 'Inside: 166 × 62 × 62 mm'), P('Fundo a z = 80 mm', 'Floor at z = 80 mm')], status: 'planned'
  },
  escotilha_bateria: {
    sub: 'structure', qty: 2, name: P('Escotilha da bateria', 'Battery hatch'),
    desc: P('Tampa aparafusada sobre uma junta de neopreno. Não é hermética de propósito: dois entalhes no aro deixam sair gases se uma célula falhar.',
            'Screwed lid over a neoprene gasket. Deliberately not airtight: two notches in the rim let gas out if a cell fails.'),
    specs: [P('186 × 86 mm', '186 × 86 mm'), P('Junta de neopreno de 3 mm', '3 mm neoprene gasket')], status: 'planned'
  },
  escotilha_motor: {
    sub: 'structure', qty: 2, name: P('Escotilha do motor', 'Motor hatch'),
    desc: P('Acesso ao painel do motor, que sai inteiro por aqui: relé, módulo de comando e ESC vêm agarrados à mesma placa.',
            'Access to the motor panel, which lifts out in one piece: relay, driver module and ESC are all fixed to the same board.'),
    specs: [P('185 × 86 mm', '185 × 86 mm')], status: 'planned'
  },
  longarinas: {
    sub: 'structure', qty: 4, name: P('Longarinas do convés', 'Deck stringers'),
    desc: P('Reforços de 8 mm por baixo do convés, onde aparafusam as travessas. Os parafusos agarram madeira, nunca espuma.',
            '8 mm reinforcements under the deck where the crossbeams bolt on. The screws bite into timber, never into foam.'),
    specs: [P('170 e 45 mm de comprimento, 28 × 8 mm', '170 and 45 mm long, 28 × 8 mm')], status: 'planned'
  },
  reforco_popa: {
    sub: 'structure', qty: 2, name: P('Reforço da popa', 'Transom reinforcement'),
    desc: P('Duas camadas de 4 mm coladas por dentro da popa. É onde o motor encosta por dentro e o jato aperta por fora, através de um furo de 24 mm.',
            'Two 4 mm layers bonded inside the transom. The motor seats against it from the inside and the jet clamps from the outside, through a 24 mm hole.'),
    specs: [P('108 × 138 × 8 mm', '108 × 138 × 8 mm')], status: 'planned'
  },
  travessa: {
    sub: 'structure', qty: 3, name: P('Travessa', 'Crossbeam'),
    desc: P('Três travessas em caixão unem os cascos. A do meio é oca: os cabos saem da caixa para dentro dela e descem daí para cada casco, sem nunca andarem à vista.',
            'Three box-section crossbeams join the hulls. The middle one is hollow: cables leave the enclosure straight into it and drop into each hull, never exposed.'),
    specs: [P('350 × 45 × 40 mm', '350 × 45 × 40 mm'), P('Centros em X = 222,5 / 485 / 567,5 mm', 'Centres at X = 222.5 / 485 / 567.5 mm')], status: 'planned'
  },
  tampa_jato: {
    sub: 'structure', qty: 2, name: P('Tampa do jato', 'Jet cover'),
    desc: P('Protege a união entre o motor e o jato, do lado de fora da popa. É a última peça a montar.',
            'Shields the joint between motor and jet, outside the transom. It is the last part to go on.'),
    specs: [P('66 × 40 × 48 mm', '66 × 40 × 48 mm')], status: 'planned'
  },
  apoios_caixa: {
    sub: 'structure', qty: 1, name: P('Calços e encostos da caixa', 'Enclosure shims and stops'),
    desc: P('Quatro calços levantam a caixa do convés e oito encostos, com uma tira de neopreno, prendem-na entre as duas travessas.',
            'Four shims lift the enclosure off the deck and eight stops, lined with neoprene, hold it between the two crossbeams.'),
    specs: [P('45 × 20 × 4 mm cada', '45 × 20 × 4 mm each')], status: 'planned'
  },
  cintas_caixa: {
    sub: 'structure', qty: 2, name: P('Cintas da caixa', 'Enclosure straps'),
    desc: P('Duas cintas com fivela seguram a caixa por cima da tampa. Assim não se fura a caixa para a prender, e abre-se sem ferramentas.',
            'Two buckled straps hold the enclosure down over its lid. No extra holes in the box, and it opens without tools.'),
    specs: [P('20 mm de largura, aparafusadas às travessas', '20 mm wide, screwed to the crossbeams')], status: 'planned'
  },

  /* ---------------- COMPUTAÇÃO ---------------- */
  caixa_IP66: {
    sub: 'compute', qty: 1, name: P('Caixa estanque IP66', 'IP66 enclosure'),
    desc: P('Modelada a partir da caixa real, medida em fotografias com régua: paredes inclinadas, aba, fechos e os pinos do fundo, onde assenta o tabuleiro. Cada furo leva um vedante próprio.',
            'Modelled from the real box, measured from photographs with a ruler: tapered walls, flange, latches and the floor posts the tray sits on. Every hole gets its own seal.'),
    specs: [P('200 × 156 × 100 mm', '200 × 156 × 100 mm'), P('Fundo a z = 150 mm, ao nível do convés', 'Floor at z = 150 mm, at deck level'), P('306 g, vazia', '306 g, empty')],
    status: 'validated'
  },
  caixa_tampa: {
    sub: 'compute', qty: 1, name: P('Tampa da caixa', 'Enclosure lid'),
    desc: P('Abre para bombordo, com borracha a toda a volta. É de plástico, por isso a antena do GPS pode ficar por baixo dela, sem furos.',
            'Opens to port, with a rubber seal all round. It is plastic, so the GPS antenna can sit underneath it with no hole.'),
    specs: [P('Dois fechos a estibordo', 'Two latches on the starboard side')], status: 'validated'
  },
  bucins: {
    sub: 'compute', qty: 2, name: P('Bucins', 'Cable glands'),
    desc: P('Um por casco, na face de trás. Apertam à volta da manga redonda do cabo: é por isso que cada casco leva um só cabo de seis fios, e não fios soltos.',
            'One per hull, on the rear face. They seal around the cable\'s round jacket, which is why each hull gets a single six-core cable instead of loose wires.'),
    specs: [P('PG7, furo de 12,7 mm', 'PG7, 12.7 mm hole')], status: 'planned'
  },
  tabuleiro: {
    sub: 'compute', qty: 1, name: P('Tabuleiro da eletrónica', 'Electronics tray'),
    desc: P('Impresso em 3D. Toda a eletrónica fica agarrada a ele: monta-se e ensaia-se em cima da mesa e entra na caixa de uma só vez.',
            '3D printed. All the electronics are fixed to it: they are assembled and tested on the bench, then go into the enclosure in one piece.'),
    specs: [P('174 × 122 × 28 mm · PETG', '174 × 122 × 28 mm · PETG'), P('Assenta nos pinos do fundo da caixa', 'Sits on the enclosure floor posts')], status: 'planned'
  },
  raspberry_pi_4: {
    sub: 'compute', qty: 1, name: P('Raspberry Pi 4 (2 GB)', 'Raspberry Pi 4 (2 GB)'),
    desc: P('Computador de bordo: navegação, GPS, rumo, waypoints e registo de dados. Recebe os 5 V pelos pinos do GPIO, com um condensador à entrada.',
            'On-board computer: navigation, GPS, heading, waypoints and data logging. It takes 5 V through the GPIO pins, with a capacitor at the input.'),
    specs: [P('5 V nos pinos 2 e 4, GND no 6', '5 V on pins 2 and 4, GND on 6'), P('Sem ecrã, acesso por SSH', 'Headless, accessed over SSH')], status: 'validated'
  },
  esp32_devkit: {
    sub: 'compute', qty: 1, name: P('ESP32 dos motores', 'Motor ESP32'),
    desc: P('Gera o sinal dos dois ESCs e desconfia do Raspberry Pi: valida cada comando, para os motores se eles deixarem de chegar e tranca a propulsão até alguém pedir zero.',
            'Generates the signal for both ESCs and distrusts the Raspberry Pi: it validates every command, stops the motors if they stop coming and locks propulsion until someone asks for zero.'),
    specs: [P('Failsafe medido: ≈1,1 s', 'Measured failsafe: ≈1.1 s'), P('Teto de 30 % em ensaio', '30 % ceiling in testing'), P('Reinício automático por fechar', 'Automatic restart still to be closed')],
    status: 'validated'
  },
  placa_ligacoes: {
    sub: 'compute', qty: 1, name: P('Placa de ligações', 'Wiring board'),
    desc: P('Um só sítio para soldar e medir: ESP32 em suportes, bornes dos dois cascos, divisores de tensão e as fichas dos sensores e da rádio.',
            'One place to solder and probe everything: socketed ESP32, terminals for both hulls, voltage dividers and the sensor and radio connectors.'),
    specs: [P('90 × 70 mm, placa perfurada', '90 × 70 mm perfboard'), P('Divisores de 10 kΩ / 2 kΩ', '10 kΩ / 2 kΩ dividers')], status: 'planned'
  },
  radio_lora: {
    sub: 'compute', qty: 1, name: P('Placa de rádio LoRa', 'LoRa radio board'),
    desc: P('Recebe coordenadas e o batimento da estação de terra. É uma placa à parte e tem outra função: se deixar de ouvir a terra, abre os relés dos dois cascos sem perguntar a ninguém.',
            'Receives coordinates and the ground station heartbeat. It is a separate board with a second job: if it stops hearing the ground, it opens the relays in both hulls without asking anyone.'),
    specs: [P('868 MHz · corte após 3 s sem sinal', '868 MHz · cuts after 3 s without signal'), P('Independente do Pi e do ESP32 dos motores', 'Independent of the Pi and the motor ESP32')], status: 'planned'
  },
  antena_lora: {
    sub: 'compute', qty: 1, name: P('Antena de rádio', 'Radio antenna'),
    desc: P('Na vertical, na face de trás da caixa, com uma passagem estanque própria. Fica longe da antena do GPS.',
            'Vertical, on the rear face of the enclosure, through its own sealed feed-through. Kept away from the GPS antenna.'),
    specs: [P('868 MHz · passagem SMA', '868 MHz · SMA feed-through')], status: 'planned'
  },
  cabos_caixa: {
    sub: 'compute', qty: 1, name: P('Cablagem da caixa', 'Enclosure wiring'),
    desc: P('Cada fio está desenhado de uma ponta à outra. Um programa confirma que todos tocam nas duas pontas, que nenhum atravessa uma peça e que nenhuma curva é apertada de mais.',
            'Every wire is drawn end to end. A script checks that each one lands at both ends, that none passes through a part and that no bend is too tight.'),
    specs: [P('114 fios no barco inteiro, 0 erros', '114 wires in the whole boat, 0 errors')], status: 'planned'
  },

  /* ---------------- PERCEÇÃO ---------------- */
  gps_modulo: {
    sub: 'sensing', qty: 1, name: P('GPS NEO-8M', 'NEO-8M GPS'),
    desc: P('Módulo e antena cerâmica num suporte impresso, encostados à tampa por dentro, a olhar para o céu. Sem posição válida, o barco recusa armar.',
            'Module and ceramic antenna on a printed support, just under the lid, looking at the sky. Without a valid position the boat refuses to arm.'),
    specs: [P('UART · 9600 baud', 'UART · 9600 baud'), P('Em bancada: 8 satélites, HDOP 1,05', 'On the bench: 8 satellites, HDOP 1.05')], status: 'validated'
  },
  bno055_imu: {
    sub: 'sensing', qty: 1, name: P('BNO055 (rumo)', 'BNO055 (heading)'),
    desc: P('Dá o rumo ao controlador. Tem bússola, por isso está na ponte impressa, longe dos cabos de potência, e com espaçadores de latão, que não são magnéticos.',
            'Feeds heading to the controller. It carries a compass, so it sits on the printed bridge, away from power cables, on brass spacers, which are not magnetic.'),
    specs: [P('I2C 0x28', 'I2C 0x28'), P('≈1° em repouso, na bancada', '≈1° at rest on the bench'), P('Por calibrar no barco', 'Not yet calibrated on the boat')], status: 'validated'
  },
  ponte_sensores: {
    sub: 'sensing', qty: 1, name: P('Ponte dos sensores', 'Sensor bridge'),
    desc: P('Impressa em 3D, por cima do Raspberry Pi. Segura o sensor de rumo e o GPS sempre na mesma posição: se mudassem de sítio, a calibração deixava de valer.',
            '3D printed, above the Raspberry Pi. It keeps the heading sensor and the GPS in one fixed position: if they moved, the calibration would no longer hold.'),
    specs: [P('79 × 62 × 9 mm · PETG', '79 × 62 × 9 mm · PETG'), P('Espaçadores de latão M2,5 × 20', 'M2.5 × 20 brass spacers')], status: 'planned'
  },
  ads1015: {
    sub: 'sensing', qty: 1, name: P('ADS1015', 'ADS1015'),
    desc: P('Lê a tensão das três baterias. Nos cascos a medida é tirada depois do relé: 0 V quer dizer casco desligado, e serve de prova de que o corte funcionou.',
            'Reads the voltage of all three batteries. In the hulls it is tapped after the relay: 0 V means the hull is off, which proves the cut-off worked.'),
    specs: [P('12 bits · I2C 0x48', '12-bit · I2C 0x48'), P('Divisores por montar', 'Dividers not built yet')], status: 'validated'
  },
  camara: {
    sub: 'sensing', qty: 1, name: P('Câmara', 'Camera'),
    desc: P('Grande angular, atrás da janela da frente. Grava a bordo e analisa-se em terra: não entra no controlo do barco.',
            'Wide-angle, behind the front window. It records on board for analysis ashore and takes no part in controlling the boat.'),
    specs: [P('Raspberry Pi Camera Module 3 Wide', 'Raspberry Pi Camera Module 3 Wide')], status: 'planned'
  },
  janela_camara: {
    sub: 'sensing', qty: 1, name: P('Janela da câmara', 'Camera window'),
    desc: P('Aro impresso, acrílico e borracha por fora; suporte da câmara por dentro. Quatro parafusos apertam o conjunto contra a parede da caixa.',
            'Printed bezel, acrylic and rubber outside; camera bracket inside. Four screws clamp the stack against the enclosure wall.'),
    specs: [P('64 × 32,5 mm', '64 × 32.5 mm'), P('Furo de 20 mm para a lente', '20 mm hole for the lens')], status: 'planned'
  },

  /* ---------------- ENERGIA ---------------- */
  bateria_5000: {
    sub: 'power', qty: 2, name: P('Bateria do motor', 'Motor battery'),
    desc: P('Uma LiPo por casco, em circuitos que nunca se juntam. Vai abaixo do convés para baixar o centro de gravidade, e carrega-se sempre fora do barco.',
            'One LiPo per hull, on circuits that never meet. It sits below deck to lower the centre of gravity and is always charged outside the boat.'),
    specs: [P('LiPo 3S 5000 mAh · 11,1 V', '3S 5000 mAh LiPo · 11.1 V'), P('328 g (pesada)', '328 g (weighed)')], status: 'validated'
  },
  fusivel: {
    sub: 'power', qty: 2, name: P('Fusível do motor', 'Motor fuse'),
    desc: P('A primeira peça a seguir à bateria. Protege o cabo, não o motor: a ordem é fusível, relé, cabo, cada um mais forte do que o anterior.',
            'The first part after the battery. It protects the cable, not the motor: fuse, relay, cable, each stronger than the one before.'),
    specs: [P('30 A em bancada; valor final por decidir', '30 A on the bench; final value open')], status: 'open'
  },
  chave_corte: {
    sub: 'power', qty: 2, name: P('Chave de corte', 'Loop key'),
    desc: P('Uma por casco, à mão no convés. Puxa-se a argola e aquele casco fica sem energia. A base impressa passa a força do puxão para a madeira.',
            'One per hull, within reach on deck. Pull the loop and that hull is dead. The printed base passes the pulling force into the timber.'),
    specs: [P('XT90-S, contacto anti-faísca', 'XT90-S, anti-spark contact')], status: 'planned'
  },
  rele: {
    sub: 'power', qty: 2, name: P('Relé de corte', 'Cut-off relay'),
    desc: P('O corte à distância. Está aberto sem corrente: se faltar a rádio, a placa ou a bateria da eletrónica, o motor fica sem energia.',
            'The remote cut-off. It is open when unpowered: lose the radio, the board or the electronics battery, and the motor loses power.'),
    specs: [P('80 A, bobina de 12 V', '80 A, 12 V coil'), P('Comandado por MOSFET isolado', 'Driven by an isolated MOSFET')], status: 'planned'
  },
  cabos_casco: {
    sub: 'power', qty: 2, name: P('Cabos de potência', 'Power cables'),
    desc: P('Da bateria ao ESC, sempre dentro do mesmo casco. Nenhum cabo de potência atravessa a ponte.',
            'From battery to ESC, always inside the same hull. No power cable ever crosses the bridge.'),
    specs: [P('12 AWG, silicone', '12 AWG, silicone')], status: 'planned'
  },
  cabo_6_fios: {
    sub: 'power', qty: 2, name: P('Cabo de sinais', 'Signal cable'),
    desc: P('O único cabo entre a caixa e cada casco: sinal do motor, ordem de corte e medida da tensão. O fio preto é também o ponto único onde as massas se juntam.',
            'The only cable between the enclosure and each hull: motor signal, cut-off command and voltage sense. Its black wire is also the single point where the grounds meet.'),
    specs: [P('6 × 0,22 mm² · Ø4,5 mm', '6 × 0.22 mm² · Ø4.5 mm')], status: 'planned'
  },
  bateria_eletronica: {
    sub: 'power', qty: 1, name: P('Bateria da eletrónica', 'Electronics battery'),
    desc: P('Separada das do motor, para um pico de corrente nos jatos nunca reiniciar o computador. É a tensão dela que manda o barco voltar.',
            'Separate from the motor batteries, so a current spike in the jets can never reset the computer. Its voltage is what sends the boat home.'),
    specs: [P('LiPo 3S 2200 mAh · 11,1 V', '3S 2200 mAh LiPo · 11.1 V'), P('Fusível de 10 A', '10 A fuse')], status: 'validated'
  },
  interruptor: {
    sub: 'power', qty: 1, name: P('Interruptor da eletrónica', 'Electronics switch'),
    desc: P('Estanque, na face de trás da caixa, por cima da travessa: liga-se o computador sem abrir a tampa.',
            'Sealed, on the rear face above the crossbeam: the computer is switched on without opening the lid.'),
    specs: [P('Furo de 12,2 mm', '12.2 mm hole')], status: 'planned'
  },
  conversor_5V: {
    sub: 'power', qty: 1, name: P('Conversor de 5 V', '5 V converter'),
    desc: P('Baixa os 11,1 V da bateria para os 5 V do Raspberry Pi, que depois alimenta o resto por USB.',
            'Steps the 11.1 V battery down to 5 V for the Raspberry Pi, which then feeds everything else over USB.'),
    specs: [P('5 V · 5 A', '5 V · 5 A')], status: 'validated'
  },

  /* ---------------- PROPULSÃO ---------------- */
  motor: {
    sub: 'propulsion', qty: 2, name: P('Motor brushless', 'Brushless motor'),
    desc: P('Fica dentro do casco, encostado à popa, e o jato aperta-se por fora. Já rodou em bancada a 30 %.',
            'Sits inside the hull against the transom, with the jet clamped from the outside. It has run on the bench at 30 %.'),
    specs: [P('2440 · KV4500 · 300 W', '2440 · KV4500 · 300 W'), P('107 g com o jato (pesado)', '107 g with the jet (weighed)')], status: 'validated'
  },
  camisa: {
    sub: 'propulsion', qty: 2, name: P('Camisa de água', 'Water jacket'),
    desc: P('Anel de alumínio à volta do motor, por onde passa a água que o jato empurra. Num casco fechado, é a única maneira de tirar o calor cá para fora.',
            'Aluminium ring around the motor, fed by water pushed by the jet. Inside a closed hull it is the only way to get the heat out.'),
    specs: [P('Ø32 mm', 'Ø32 mm')], status: 'validated'
  },
  waterjet: {
    sub: 'propulsion', qty: 2, name: P('Jato de água', 'Waterjet'),
    desc: P('Um por casco, todo do lado de fora da popa. Sem leme e com os bocais fixos: o barco vira porque um lado empurra mais do que o outro.',
            'One per hull, entirely outside the transom. No rudder and fixed nozzles: the boat turns because one side pushes harder than the other.'),
    specs: [P('143 mm com o motor', '143 mm with the motor'), P('234 mm entre os dois', '234 mm between the two'), P('Impulso por medir', 'Thrust not yet measured')], status: 'validated'
  },
  esc: {
    sub: 'propulsion', qty: 2, name: P('Controlador do motor (ESC)', 'Motor controller (ESC)'),
    desc: P('Arrefecido a água, no painel ao lado do motor para os três cabos de fase ficarem curtos.',
            'Water-cooled, on the panel next to the motor so the three phase leads stay short.'),
    specs: [P('ZTW Shark G2 · 40 A', 'ZTW Shark G2 · 40 A'), P('45 g (pesado)', '45 g (weighed)')], status: 'validated'
  },
  tubos_agua: {
    sub: 'propulsion', qty: 2, name: P('Circuito de refrigeração', 'Cooling circuit'),
    desc: P('A pressão do jato empurra água pelo ESC e pela camisa do motor e devolve-a ao mar. A 30 % a água ainda não encheu os tubos: é o próximo ensaio.',
            'Jet pressure pushes water through the ESC and the motor jacket and back out to sea. At 30 % the water has not filled the lines yet: that is the next test.'),
    specs: [P('Silicone, 5 mm por fora', 'Silicone, 5 mm outside')], status: 'open'
  }
};

/* ficha de uma peça do modelo: casco_dir e casco_esq são a mesma, e as três
   travessas também */
export const parte = n => n ? PARTS[n] || PARTS[n.replace(/_(dir|esq|T\d)$/, '')] : undefined;

/* ---------------- Especificações da plataforma ---------------- */
export const SPECS = [
  { g:'dim', k:P('Comprimento do casco','Hull length'), v:'804 mm', s:'derived' },
  { g:'dim', k:P('Comprimento máximo, com os jatos por fora','Overall length, with the jets outside'), v:'≈908 mm', s:'derived' },
  { g:'dim', k:P('Boca total','Overall beam'), v:'350 mm', s:'derived' },
  { g:'dim', k:P('Altura total, sem a antena','Overall height, without the antenna'), v:'250 mm', s:'derived' },
  { g:'dim', k:P('Altura de casco','Hull depth'), v:'146 mm', s:'derived' },
  { g:'dim', k:P('Boca de cada casco','Beam per hull'), v:'116 mm', s:'derived' },
  { g:'dim', k:P('Túnel entre cascos','Tunnel between hulls'), v:'118 mm', s:'derived' },
  { g:'dim', k:P('Distância entre eixos de propulsão','Propulsion axis spacing'), v:'234 mm', s:'derived' },
  { g:'dim', k:P('Peças de madeira','Timber parts'), v:P('108, de uma só placa de 4 mm','108, from a single 4 mm sheet'), s:'derived' },
  { g:'dim', k:P('Relação L/B por casco','Hull L/B ratio'), v:P('6,9','6.9'), s:'derived' },

  { g:'mass', k:P('Componentes, sem a estrutura','Components, without the structure'), v:P('≈2,0 kg (pesados)','≈2.0 kg (weighed)'), s:'validated' },
  { g:'mass', k:P('Estrutura','Structure'), v:P('2,8–4,3 kg, por pesar','2.8–4.3 kg, not yet weighed'), s:'estimated' },
  { g:'mass', k:P('Massa total','Total mass'), v:P('4,8–6,3 kg','4.8–6.3 kg'), s:'estimated' },
  { g:'mass', k:P('Área de flutuação','Waterplane area'), v:P('0,1624 m²','0.1624 m²'), s:'derived' },
  { g:'mass', k:P('Calado médio','Mean draft'), v:'30–39 mm', s:'derived' },
  { g:'mass', k:P('Bordo livre','Freeboard'), v:'107–116 mm', s:'derived' },
  { g:'mass', k:P('Fundo dos alojamentos das baterias','Battery bay floor'), v:P('z = 80 mm (na madeira v8)','z = 80 mm (in the v8 timber)'), s:'derived' },
  { g:'mass', k:P('Centro de gravidade','Centre of gravity'), v:P('A recalcular com as massas medidas','To be recomputed from measured masses'), s:'open' },

  { g:'prop', k:P('Configuração','Configuration'), v:'2 × waterjet', s:'validated' },
  { g:'prop', k:P('Motores','Motors'), v:'2 × 2440 KV4500 · 300 W', s:'validated' },
  { g:'prop', k:P('ESCs','ESCs'), v:'2 × 40 A', s:'validated' },
  { g:'prop', k:P('Manobra','Steering'), v:P('Só diferencial, bocais fixos','Differential only, fixed nozzles'), s:'validated' },
  { g:'prop', k:P('Potência combinada','Combined power'), v:'600 W', s:'validated' },
  { g:'prop', k:P('Conjunto motor + waterjet','Motor + waterjet unit'), v:P('107 g cada (pesado)','107 g each (weighed)'), s:'validated' },
  { g:'prop', k:P('Rácio potência/peso','Power-to-weight'), v:'≈58–113 W/kg', s:'estimated' },
  { g:'prop', k:P('Impulso estático estimado','Estimated static thrust'), v:'2–3 kgf', s:'estimated' },
  { g:'prop', k:P('Velocidade estimada a fundo','Estimated top speed'), v:P('1,5–2 m/s','1.5–2 m/s'), s:'estimated' },
  { g:'prop', k:P('Velocidade ao teto de 30 %','Speed at the 30 % ceiling'), v:P('≈0,5 m/s','≈0.5 m/s'), s:'estimated' },
  { g:'prop', k:P('Regime de navegação','Operating regime'), v:P('Deslocamento','Displacement'), s:'validated' },

  { g:'elec', k:P('Baterias de propulsão','Propulsion batteries'), v:'2 × LiPo 3S 5000 mAh', s:'validated' },
  { g:'elec', k:P('Bateria de eletrónica','Electronics battery'), v:'1 × LiPo 3S 2200 mAh', s:'validated' },
  { g:'elec', k:P('Arquitetura elétrica','Electrical architecture'), v:P('3 circuitos independentes','3 independent circuits'), s:'validated' },
  { g:'elec', k:P('Tensão de propulsão','Propulsion voltage'), v:P('11,1 V (3S)','11.1 V (3S)'), s:'validated' },
  { g:'elec', k:P('Tensão da eletrónica','Electronics voltage'), v:P('11,1 V (3S)','11.1 V (3S)'), s:'validated' },
  { g:'elec', k:P('Fusível por casco','Fuse per hull'), v:P('30 A em bancada · valor final por decidir','30 A on the bench · final value open'), s:'open' },
  { g:'elec', k:P('Fusível da eletrónica','Electronics fuse'), v:'10 A', s:'validated' },
  { g:'elec', k:P('Corte de emergência','Emergency cut-off'), v:P('Chave XT90-S por casco','XT90-S loop key per hull'), s:'validated' },
  { g:'elec', k:P('Corte à distância','Remote cut-off'), v:P('Relé de 80 A por casco, por rádio','80 A relay per hull, over radio'), s:'planned' },
  { g:'elec', k:P('Potência a atravessar a ponte','Power crossing the bridge'), v:P('Nenhuma — só sinais','None — signals only'), s:'validated' },
  { g:'elec', k:P('Sense de bordo','On-board sensing'), v:P('3 tensões + 1 corrente (ADS1015)','3 voltages + 1 current (ADS1015)'), s:'estimated' },
  { g:'elec', k:P('Gatilho de regresso','Return trigger'), v:P('Tensão da bateria da eletrónica','Electronics battery voltage'), s:'estimated' },
  { g:'elec', k:P('Corrente máxima estimada','Estimated peak current'), v:'≈54 A', s:'estimated' },
  { g:'elec', k:P('Autonomia em cruzeiro (30 %)','Cruise endurance (30 %)'), v:'30–60 min', s:'estimated' },

  { g:'ctrl', k:P('Computador de bordo','On-board computer'), v:'Raspberry Pi 4 (2 GB)', s:'validated' },
  { g:'ctrl', k:P('Controlador de tempo real','Real-time controller'), v:'ESP32 DevKit', s:'validated' },
  { g:'ctrl', k:P('Ligação Pi ↔ ESP32','Pi ↔ ESP32 link'), v:'USB-C serial', s:'validated' },
  { g:'ctrl', k:P('Saídas do ESP32','ESP32 outputs'), v:P('2 × PWM (um por ESC)','2 × PWM (one per ESC)'), s:'validated' },
  { g:'ctrl', k:P('Protocolo de comando','Command protocol'), v:'L:&lt;%&gt; R:&lt;%&gt;', s:'validated' },
  { g:'ctrl', k:P('Heartbeat','Heartbeat'), v:'5 Hz (200 ms)', s:'validated' },
  { g:'ctrl', k:P('Timeout de failsafe','Failsafe timeout'), v:P('≈1,1 s','≈1.1 s'), s:'validated' },
  { g:'ctrl', k:P('Teto de potência em ensaio','Test power ceiling'), v:'30 %', s:'validated' },
  { g:'ctrl', k:P('Trava de propulsão','Propulsion latch'), v:P('Abre só com L: 0 R: 0','Opens only on L: 0 R: 0'), s:'validated' },
  { g:'ctrl', k:P('GPS','GPS'), v:'NEO-8M', s:'validated' },
  { g:'ctrl', k:P('Ligação do GPS','GPS wiring'), v:P('UART do GPIO · 9600 baud','GPIO UART · 9600 baud'), s:'validated' },
  { g:'ctrl', k:P('Dispersão do GPS (parapeito, meio céu tapado)','GPS scatter (window sill, half the sky blocked)'), v:P('≈30 cm em 10 s · 31 × 4 m em 10 min','≈30 cm over 10 s · 31 × 4 m over 10 min'), s:'validated' },
  { g:'ctrl', k:P('Raio de chegada ao waypoint','Waypoint arrival radius'), v:P('4 m, a rever em água aberta','4 m, to be revisited on open water'), s:'estimated' },
  { g:'ctrl', k:P('IMU','IMU'), v:'BNO055', s:'validated' },
  { g:'ctrl', k:P('Rumo em repouso (bancada)','Heading at rest (bench)'), v:'≈1°', s:'validated' },
  { g:'ctrl', k:P('Rádio','Radio'), v:'LoRa 868 MHz', s:'planned' },
  { g:'ctrl', k:P('Câmara','Camera'), v:'Camera Module 3 Wide', s:'planned' },
  { g:'ctrl', k:P('ADC','ADC'), v:P('ADS1015 (12-bit) · FSR ±4,096 V','ADS1015 (12-bit) · ±4.096 V FSR'), s:'validated' }
];

export const SPEC_GROUPS = {
  dim:  P('Dimensões e geometria','Dimensions and geometry'),
  mass: P('Massa e hidrostática','Mass and hydrostatics'),
  prop: P('Propulsão','Propulsion'),
  elec: P('Energia e distribuição','Power and distribution'),
  ctrl: P('Controlo e perceção','Control and sensing')
};
