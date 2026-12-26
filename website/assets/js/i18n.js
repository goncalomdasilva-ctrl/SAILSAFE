/* SAILSAFE — textos bilingues PT / EN */

export const T = {
  /* ---------- navegação ---------- */
  'nav.model':    ['Modelo 3D', '3D model'],
  'nav.arch':     ['Arquitetura', 'Architecture'],
  'nav.sub':      ['Subsistemas', 'Subsystems'],
  'nav.specs':    ['Especificações', 'Specifications'],
  'nav.safety':   ['Segurança', 'Safety'],
  'nav.software': ['Software', 'Software'],
  'nav.status':   ['Estado', 'Status'],

  /* ---------- hero ---------- */
  'hero.kicker':  ['Plataforma autónoma de superfície', 'Autonomous surface platform'],
  'hero.sub': [
    'Um catamarã elétrico de 800 mm, com propulsão diferencial por dois waterjets independentes e uma arquitetura de controlo distribuída em dois níveis. Projeto pessoal de engenharia — eletrónica de potência, sistemas embebidos, navegação autónoma e integração de sistemas.',
    'An 800 mm electric catamaran with differential thrust from two independent waterjets and a two-tier distributed control architecture. A personal engineering project spanning power electronics, embedded systems, autonomous navigation and systems integration.'
  ],
  'j.reset':      ['Repor vista', 'Reset view'],
  'j.drag':       ['Arrasta para olhar à volta · desliza para avançar', 'Drag to look around · scroll to move on'],
  'b4.k': ['04 — Interior', '04 — Inside'],
  'b4.t': ['Dentro da caixa', 'Inside the enclosure'],
  'b4.b': [
    'Computador, controlo dos motores, rádio, GPS e sensor de rumo num só tabuleiro impresso em 3D, que se ensaia em cima da mesa e entra na caixa de uma vez. Cada fio está desenhado de uma ponta à outra. Toca numa peça para veres a ficha.',
    'Computer, motor control, radio, GPS and heading sensor on a single 3D-printed tray that is tested on the bench and goes into the enclosure in one piece. Every wire is drawn end to end. Tap a part to see its data sheet.'
  ],

  /* ---------- momentos da cena de abertura ---------- */
  'b1.k': ['01 — Propulsão', '01 — Propulsion'],
  'b1.t': ['Dois jatos, sem leme', 'Two jets, no rudder'],
  'b1.b': [
    'Cada casco leva o seu motor, o seu controlador e o seu jato, 107 g por conjunto. O barco vira porque um lado empurra mais do que o outro, com 234 mm entre os dois jatos a dar o braço. Os bocais ficam fixos, a direito.',
    'Each hull carries its own motor, controller and jet, 107 g per unit. The boat turns because one side pushes harder than the other, with 234 mm between the two jets as the lever arm. The nozzles are fixed, pointing straight aft.'
  ],
  'b2.k': ['02 — Flutuação', '02 — Flotation'],
  'b2.t': ['30 a 39 mm de calado', '30 to 39 mm of draft'],
  'b2.b': [
    'Debaixo da primeira escotilha está a bateria; da segunda, o motor, o relé de corte e o controlador. Os componentes já foram pesados, 2,0 kg; a madeira ainda não. Pela conta, o barco fica entre 4,8 e 6,3 kg e afunda 30 a 39 mm. A bateria assenta a 80 mm, sempre acima da água.',
    'Under the first hatch sits the battery; under the second, the motor, the cut-off relay and the controller. The components have been weighed, 2.0 kg; the timber has not. By calculation the boat comes out between 4.8 and 6.3 kg and sinks 30 to 39 mm. The battery floor is at 80 mm, always above the water.'
  ],
  'b3.k': ['03 — Autonomia', '03 — Autonomy'],
  'b3.t': ['Decide e protege-se', 'It decides, and it protects itself'],
  'b3.b': [
    'Um Raspberry Pi calcula o rumo e os waypoints. Um ESP32 vigia-o: se deixar de receber comandos válidos durante 1,1 segundos, para os motores sozinho. À frente, a câmara grava; no convés, uma chave por casco corta a energia à mão.',
    'A Raspberry Pi computes heading and waypoints. An ESP32 watches over it: if valid commands stop arriving for 1.1 seconds, it stops the motors on its own. Up front the camera records; on deck, one loop key per hull cuts the power by hand.'
  ],


  /* ---------- visualizador ---------- */
  'v.title':      ['Modelo interativo', 'Interactive model'],
  'v.lead': [
    'Roda, aproxima e desliga subsistemas. Clica em qualquer peça para ver a ficha. A geometria sai do mesmo CAD que gera os ficheiros do carpinteiro e as peças para imprimir em 3D.',
    'Orbit, zoom and toggle subsystems. Click any part to see its data sheet. The geometry comes from the same CAD that produces the carpenter\'s files and the 3D-printed parts.'
  ],
  'v.loading':    ['A carregar o modelo…', 'Loading model…'],
  'v.subsystems': ['Subsistemas', 'Subsystems'],
  'v.views':      ['Vistas', 'Views'],
  'v.display':    ['Visualização', 'Display'],
  'v.iso':        ['Isométrica', 'Isometric'],
  'v.top':        ['Topo', 'Top'],
  'v.side':       ['Lateral', 'Side'],
  'v.bow':        ['Proa', 'Bow'],
  'v.stern':      ['Popa', 'Stern'],
  'v.xray':       ['Ver interior', 'See inside'],
  'v.waterline':  ['Linha de água (6,2 kg)', 'Waterline (6.2 kg)'],
  'v.section':    ['Corte longitudinal', 'Longitudinal section'],
  'v.explode':    ['Vista explodida', 'Exploded view'],
  'v.colormode':  ['Cor por subsistema', 'Colour by subsystem'],
  'v.autorotate': ['Rotação automática', 'Auto-rotate'],
  'v.reset':      ['Repor', 'Reset'],
  'v.hint':       ['Toca numa peça para veres a ficha', 'Tap a part to see its data sheet'],
  'v.hintbody': [
    'Arrasta para rodar, aproxima com a roda do rato ou com dois dedos, e toca numa peça para ver os detalhes. «Ver interior» mostra o que vai dentro dos cascos e da caixa.',
    'Drag to rotate, scroll or pinch to zoom, and click a part for details. “See inside” reveals what goes in the hulls and the enclosure.'
  ],

  /* ---------- estados ---------- */
  'st.validated': ['Validado', 'Validated'],
  'st.planned':   ['Projetado', 'Planned'],
  'st.estimated': ['Estimado', 'Estimated'],
  'st.derived':   ['Derivado', 'Derived'],
  'st.open':      ['Em aberto', 'Open'],
  'st.legend': [
    'Validado: medido ou confirmado em bancada. Projetado: desenhado e verificado no CAD, por comprar ou montar. Estimado: cálculo sobre datasheet, ainda sem medição. Derivado: calculado a partir da geometria do CAD. Em aberto: decisão por tomar.',
    'Validated: measured or confirmed on the bench. Planned: drawn and checked in CAD, not yet bought or built. Estimated: calculated from datasheets, not yet measured. Derived: computed from the CAD geometry. Open: decision still to be made.'
  ],

  /* ---------- arquitetura ---------- */
  'a.title':  ['Arquitetura do sistema', 'System architecture'],
  'a.lead': [
    'A arquitetura separa deliberadamente a lógica de alto nível do controlo de baixa latência. O Raspberry Pi decide para onde ir; o ESP32 garante que os motores param quando alguma coisa corre mal. Essa separação existe para que atrasos do sistema operativo nunca cheguem aos ESCs.',
    'The architecture deliberately separates high-level logic from low-latency control. The Raspberry Pi decides where to go; the ESP32 guarantees the motors stop when something goes wrong. That split exists so operating-system latency never reaches the ESCs.'
  ],
  'a.op':     ['Operador', 'Operator'],
  'a.oplink': ['Wi-Fi · SSH', 'Wi-Fi · SSH'],
  'a.pi':     ['Raspberry Pi 4', 'Raspberry Pi 4'],
  'a.pirole': ['Computador de bordo', 'On-board computer'],
  'a.pitasks':['Navegação · GPS · IMU · ADC · waypoints · logging', 'Navigation · GPS · IMU · ADC · waypoints · logging'],
  'a.link':   ['USB-C serial · heartbeat 5 Hz', 'USB-C serial · 5 Hz heartbeat'],
  'a.esp':    ['ESP32', 'ESP32'],
  'a.esprole':['Controlo de tempo real', 'Real-time control'],
  'a.esptasks':['Validação · PWM · failsafe por timeout · trava', 'Validation · PWM · timeout failsafe · latch'],
  'a.escL':   ['ESC esquerdo', 'Left ESC'],
  'a.escR':   ['ESC direito', 'Right ESC'],
  'a.wjL':    ['Waterjet esquerdo', 'Left waterjet'],
  'a.wjR':    ['Waterjet direito', 'Right waterjet'],
  'a.sensors':['Sensores', 'Sensors'],
  'a.sensorlink':['UART · I2C', 'UART · I2C'],
  'a.why':    ['Porquê dois controladores?', 'Why two controllers?'],
  'a.whybody': [
    'O Raspberry Pi corre Linux, e Linux não dá garantias de tempo real. Se o escalonador atrasar um ciclo, um sinal PWM gerado diretamente pelo Pi pode ficar num estado indefinido com os motores a rodar. O ESP32 resolve isto: recebe uma intenção em percentagem, valida-a, e se deixar de receber comandos válidos durante ≈1,1 s corta os motores sozinho, independentemente do que o Pi esteja a fazer.',
    'The Raspberry Pi runs Linux, and Linux makes no real-time guarantees. If the scheduler stalls for a cycle, a PWM signal generated directly by the Pi can be left in an undefined state with the motors spinning. The ESP32 solves this: it receives an intent as a percentage, validates it, and if valid commands stop arriving for ≈1.1 s it cuts the motors on its own, regardless of what the Pi is doing.'
  ],

  /* ---------- subsistemas ---------- */
  's.title': ['Subsistemas', 'Subsystems'],
  's.lead': [
    'Cinco blocos independentes. A modularidade é um objetivo declarado do projeto: navegação, controlo de motores, sensores, alimentação e segurança evoluem separadamente.',
    'Five independent blocks. Modularity is a declared project goal: navigation, motor control, sensing, power and safety each evolve on their own.'
  ],
  's.structure.t': ['Estrutura e flutuação', 'Structure and flotation'],
  's.structure.b': [
    'Dois cascos com núcleo de XPS de célula fechada e pele de contraplacado marítimo de 4 mm, com a proa em cunha de faces planas. As 108 peças saem de uma única placa. Três travessas unem os cascos e aparafusam a madeira, nunca a espuma; a do meio é oca e serve de calha aos cabos.',
    'Two hulls with a closed-cell XPS core and a 4 mm marine plywood skin, with a flat-faced wedge bow. All 108 parts come from a single sheet. Three crossbeams join the hulls and bolt into timber, never into foam; the middle one is hollow and doubles as the cable duct.'
  ],
  's.power.t': ['Energia e distribuição', 'Power and distribution'],
  's.power.b': [
    'Três circuitos completamente independentes. Cada casco tem a sua LiPo 3S de 5000 mAh abaixo do convés, o seu fusível, a sua chave de corte XT90-S e o seu relé de 80 A, e alimenta só o motor daquele lado. A eletrónica tem circuito próprio: LiPo 3S de 2200 mAh, fusível de 10 A, interruptor estanque e conversor de 5 V. Nenhum cabo de potência atravessa a ponte: só passam sinais. As massas encontram-se num único ponto, dentro da caixa, pelo fio preto da ficha de cada ESC.',
    'Three completely independent circuits. Each hull carries its own 5000 mAh 3S LiPo below deck, its own fuse, its own XT90-S loop key and its own 80 A relay, and feeds only that side\'s motor. The electronics run on their own circuit: a 2200 mAh 3S LiPo, a 10 A fuse, a sealed switch and a 5 V converter. No power cable crosses the bridge: only signals do. The grounds meet at a single point inside the enclosure, through the black wire of each ESC lead.'
  ],
  's.propulsion.t': ['Propulsão', 'Propulsion'],
  's.propulsion.b': [
    'Dois jatos de água independentes, cada um com o seu motor brushless de 300 W e o seu controlador de 40 A, arrefecidos pela água que o próprio jato empurra. O motor fica dentro do casco e o jato todo por fora, apertados um contra o outro através da popa. Não há leme: a manobra faz-se pela diferença de impulso entre os lados. O regime é de deslocamento; o planeio está excluído pela massa e pela forma dos cascos.',
    'Two independent waterjets, each with its own 300 W brushless motor and 40 A controller, cooled by the water the jet itself pushes. The motor sits inside the hull and the jet entirely outside, clamped against each other through the transom. There is no rudder: steering comes from the thrust difference between sides. The regime is displacement; planing is ruled out by mass and hull form.'
  ],
  's.compute.t': ['Computação', 'Compute'],
  's.compute.b': [
    'Um Raspberry Pi 4 como computador de bordo, um ESP32 a controlar os motores em tempo real e uma placa de rádio à parte, com poder próprio para cortar a energia. Vão os três no mesmo tabuleiro impresso, dentro de uma caixa IP66 presa por duas cintas. Sai um só cabo de seis fios para cada casco, por um bucim, para dentro da travessa do meio.',
    'A Raspberry Pi 4 as on-board computer, an ESP32 controlling the motors in real time and a separate radio board with its own authority to cut the power. All three share one printed tray inside an IP66 enclosure held down by two straps. A single six-core cable leaves for each hull, through a gland, into the middle crossbeam.'
  ],
  's.sensing.t': ['Perceção', 'Sensing'],
  's.sensing.b': [
    'GPS NEO-8M numa porta série própria, sensor de rumo BNO055 e conversor ADS1015 no barramento I2C. O GPS e o sensor de rumo vão numa ponte impressa no alto da caixa, por cima do computador e longe dos cabos de potência: a interferência é um risco identificado e a distância é a resposta. À frente há uma câmara, só para gravar.',
    'A NEO-8M GPS on its own serial port, a BNO055 heading sensor and an ADS1015 converter on the I2C bus. The GPS and heading sensor ride on a printed bridge high in the enclosure, above the computer and away from the power cables: interference is an identified risk and distance is the answer. Up front there is a camera, for recording only.'
  ],

  /* ---------- especificações ---------- */
  'sp.title': ['Especificações', 'Specifications'],
  'sp.lead': [
    'Cada valor está marcado com a sua origem. Os motores já rodaram em bancada a 30 %, mas ainda sem corrente nem impulso registados: nenhum número de desempenho é uma medição.',
    'Every value is tagged with its provenance. The motors have run on the bench at 30 %, but with no current or thrust logged yet: no performance figure here is a measurement.'
  ],

  /* ---------- segurança ---------- */
  'sf.title': ['Segurança e failsafe', 'Safety and failsafe'],
  'sf.lead': [
    'O sistema combina água, baterias LiPo, correntes elevadas, motores brushless e software autónomo. A filosofia é explícita: qualquer estado duvidoso reduz potência ou para os motores.',
    'The system combines water, LiPo batteries, high currents, brushless motors and autonomous software. The philosophy is explicit: any doubtful state reduces power or stops the motors.'
  ],
  'sf.1.t': ['Perda de comunicação', 'Loss of communication'],
  'sf.1.b': ['O ESP32 para os motores após timeout, medido em ≈1,1 s. O heartbeat a 5 Hz dá margem confortável.',
             'The ESP32 stops the motors after a timeout, measured at ≈1.1 s. The 5 Hz heartbeat leaves comfortable margin.'],
  'sf.2.t': ['Comando inválido', 'Invalid command'],
  'sf.2.b': ['Comandos fora do formato ou fora do limite seguro são rejeitados e provocam estado seguro.',
             'Commands outside the format or outside the safe limit are rejected and force a safe state.'],
  'sf.3.t': ['Corte manual', 'Manual cut-off'],
  'sf.3.b': [
    'Uma chave XT90-S em cada casco, à mão no convés, mais um interruptor estanque na eletrónica. Sem chave, aquele casco não tem energia, e a medida de tensão, tirada depois do relé, lê 0 V e dá o ramo como desligado.',
    'An XT90-S loop key in each hull, within reach on deck, plus a sealed switch for the electronics. Without the key that hull has no power, and the voltage sense, tapped after the relay, reads 0 V and reports the branch as off.'
  ],
  'sf.4.t': ['Sem posição, sem missão', 'No position, no mission'],
  'sf.4.b': ['Com GPS, o ARM é recusado enquanto o ponto de regresso não estiver gravado a partir de fixes validados. Perder a posição em NAV põe a propulsão a zero e, passados cerca de 3 s, aborta a missão. Recuperar o fix não a recomeça: é preciso armar outra vez, de propósito.',
             'With GPS, ARM is refused until the return point has been recorded from validated fixes. Losing position in NAV drops propulsion to zero and, after about 3 s, aborts the mission. Getting the fix back does not restart it: the boat has to be armed again, on purpose.'],
  'sf.5.t': ['Arranque em DISARMED', 'Boot in DISARMED'],
  'sf.5.b': ['O sistema arranca sempre desarmado. A perda e o regresso da ligação série nunca rearmam sozinhos.',
             'The system always boots disarmed. Losing and regaining the serial link never re-arms on its own.'],
  'sf.6.t': ['Ventilação das baterias', 'Battery venting'],
  'sf.6.b': ['O compartimento das LiPo não é hermético: em caso de falha de célula há libertação de gases, e dois entalhes de 2 mm funcionam como respiro.',
             'The LiPo compartment is deliberately not airtight: a cell failure releases gas, and two 2 mm notches act as a vent.'],
  'sf.7.t': ['STOP confirmado', 'Confirmed STOP'],
  'sf.7.b': ['O STOP é repetido até o ESP32 responder, com o buffer de entrada drenado primeiro — em ARMED há sempre respostas antigas por ler, e aceitar uma delas dava a garantia sem o facto. O orçamento inteiro (~0,24 s) cabe dentro do timeout de 1 s do failsafe, para as duas proteções se encadearem em vez de competirem. Um STOP não confirmado é ruidoso e fica registado, mas nunca é bloqueado: uma paragem que só vale se o outro lado responder não é uma paragem, é um pedido.',
             'STOP is retried until the ESP32 answers, with the input buffer drained first — in ARMED there are always stale replies waiting, and accepting one gave the guarantee without the fact. The whole budget (~0.24 s) fits inside the 1 s failsafe timeout, so the two protections chain instead of competing. An unconfirmed STOP is loud and logged, but never blocked: a stop that only counts if the other side answers is not a stop, it is a request.'],
  'sf.8.t': ['Trava de propulsão', 'Propulsion latch'],
  'sf.8.b': ['O failsafe não se limita a parar os motores: tranca a propulsão, e a tranca só abre com um L: 0 R: 0 explícito. O sistema arranca trancado, e nenhum caminho leva de «parado por falha» a «a andar» sem passar por zero — um Raspberry Pi que reinicie e volte a falar não põe nada a girar.',
             'The failsafe does not merely stop the motors: it locks propulsion, and the lock only opens on an explicit L: 0 R: 0. The system boots locked, and no path leads from “stopped by failure” back to “running” without passing through zero — a Raspberry Pi that reboots and starts talking again spins nothing.'],

  'sf.open.t': ['Corte à distância: decidido, por montar', 'Remote cut-off: decided, not yet built'],
  'sf.open.b': [
    'Um relé de 80 A na linha positiva de cada casco, normalmente aberto, comandado por uma placa de rádio própria, separada do Raspberry Pi e do ESP32 dos motores. Se deixar de ouvir a estação de terra durante 3 segundos, se ficar sem bateria ou se encravar, os dois relés abrem. Isto põe firmware do projeto no caminho de corte, que a versão anterior evitava; foi aceite com compensações: watchdog de hardware, um interruptor físico em terra e rearme só por ordem explícita, com o barco desarmado. As chaves XT90-S mantêm-se. Nada disto está montado ainda, e é obrigatório antes de qualquer ensaio sem corda.',
    'An 80 A relay in the positive line of each hull, normally open, driven by a dedicated radio board, separate from the Raspberry Pi and the motor ESP32. If it stops hearing the ground station for 3 seconds, runs out of battery or hangs, both relays open. This puts project firmware on the cut-off path, which the previous version avoided; it was accepted with safeguards: a hardware watchdog, a physical switch ashore and re-arming only on an explicit command, with the boat disarmed. The XT90-S keys remain. None of it is built yet, and it is mandatory before any untethered test.'
  ],

  /* ---------- software ---------- */
  'sw.title': ['Software', 'Software'],
  'sw.lead': [
    'Organizado em packages com um orquestrador. A malha de navegação está validada em simulação de ciclo fechado com comunicação real ao ESP32 — o modo NAV foi testado com o ESP32 a aceitar comandos, com a malha fechada pelo simulador e sem motores. A cadeia de paragem veio de uma revisão crítica do próprio código: quatro defeitos encontrados, quatro fechados.',
    'Organised in packages with an orchestrator. The navigation loop is validated in closed-loop simulation with real communication to the ESP32 — NAV mode was tested with the ESP32 accepting commands, the loop closed by the simulator and no motors connected. The stop chain came out of a critical review of the code itself: four defects found, four closed.'
  ],
  'sw.1.t': ['SerialLink', 'SerialLink'],
  'sw.1.b': ['Ligação série robusta: tolera ESP32 ausente, faz buffer de linhas completas, descarta o lixo de arranque e garante STOP no fecho.',
             'Robust serial link: tolerates a missing ESP32, buffers complete lines, discards boot garbage and guarantees STOP on close.'],
  'sw.2.t': ['Máquina de estados', 'State machine'],
  'sw.2.b': ['DISARMED ↔ ARMED / NAV. Arranque sempre em DISARMED, heartbeat 0/0 a 5 Hz quando armado, STOP com prioridade absoluta. ARM e NAV só avançam com confirmação do ESP32 de que a trava de propulsão abriu — sem ela o sistema fica DISARMED e o motivo é escrito.',
             'DISARMED ↔ ARMED / NAV. Always boots disarmed, 0/0 heartbeat at 5 Hz when armed, STOP with absolute priority. ARM and NAV only proceed once the ESP32 confirms the propulsion latch opened — without that the system stays DISARMED and the reason is written down.'],
  'sw.3.t': ['Heading hold', 'Heading hold'],
  'sw.3.b': ['Normalização do erro angular para (−180°, 180°] e controlador proporcional com saturação. Perto dos ±180° o sentido de rotação fica comprometido, para o leme não trocar de lado a cada leitura — defeito visto na bancada com o primeiro rumo real. O mixer converte throttle e steer em L/R com teto de 30 %.',
             'Angular error normalised to (−180°, 180°] and a proportional controller with saturation. Near ±180° the turn direction is held, so the helm does not flip sides on every reading — a defect seen on the bench with the first real heading. The mixer converts throttle and steer into L/R with a 30 % ceiling.'],
  'sw.4.t': ['Navegação por waypoints', 'Waypoint navigation'],
  'sw.4.b': ['Haversine, bearing e raio de chegada. Validada em ciclo fechado sintético no PC e no Raspberry Pi.',
             'Haversine, bearing and arrival radius. Validated in synthetic closed loop on both PC and Raspberry Pi.'],
  'sw.5.t': ['Telemetria', 'Telemetry'],
  'sw.5.b': ['Um CSV por sessão, timestamp ao milissegundo e flush imediato. Com GPS, a posição fica registada em todos os estados, com satélites, HDOP e idade do fix — uma sessão de bancada qualquer deixa dados de dispersão.',
             'One CSV per session, millisecond timestamps and immediate flush. With GPS, position is logged in every state, with satellites, HDOP and fix age — any ordinary bench session leaves dispersion data behind.'],
  'sw.6.t': ['Testes automáticos', 'Automated tests'],
  'sw.6.b': ['245 testes em Python e 182 verificações em C++, nenhum a precisar de hardware, para que a lógica possa evoluir sem o barco montado. Um ensaio de ponta a ponta corre o processo inteiro contra um GPS e um ESP32 falsos. O firmware é compilado pelo arduino-cli e, entre sessões de bancada, por um verificador contra cabeçalhos falsos do Arduino.',
             '245 Python tests and 182 C++ checks, none of which need hardware, so the logic can evolve without the boat assembled. An end-to-end rehearsal runs the whole process against a fake GPS and a fake ESP32. The firmware is compiled by arduino-cli and, between bench sessions, by a checker against stub Arduino headers.'],
  'sw.7.t': ['Sensores reais', 'Real sensors'],
  'sw.7.b': ['Leitores de IMU, GPS e ADC escritos com a mesma interface das fontes simuladas e a mesma regra: perante dúvida, não devolvem número. Sem calibração, sem fix ou com o canal em falta, levantam em vez de inventar. O GPS está validado em hardware e integrado no processo principal. O BNO055 deu o primeiro rumo real a 10 de novembro, ainda fora do processo principal. O ADS1015 responde no barramento; os divisores de tensão estão por montar.',
             'IMU, GPS and ADC readers written with the same interface as the simulated sources and the same rule: in doubt, return no number. Uncalibrated, without a fix or with the channel missing, they raise instead of inventing. The GPS is validated on hardware and integrated into the main process. The BNO055 gave its first real heading on 10 November, still outside the main process. The ADS1015 answers on the bus; the voltage dividers are not built yet.'],
  'sw.8.t': ['Comando sem terminal', 'Commanding without a terminal'],
  'sw.8.b': ['Teclado quando há tty, um FIFO de controlo e SIGUSR1. O canal com menos capacidade — um sinal, sem argumentos e sem resposta — é o que leva o STOP, porque é o único que não pode faltar. Sem tty e sem FIFO o barco não arma: fica inerte, que é o lado seguro de falhar.',
             'Keyboard when a tty exists, a control FIFO and SIGUSR1. The channel with the least capability — a signal, no arguments, no reply — is the one that carries STOP, because it is the only one that cannot be missing. Without a tty and without a FIFO the boat cannot arm: it stays inert, which is the safe direction to fail in.'],
  'sw.proto': ['Protocolo de comando', 'Command protocol'],
  'sw.proto.stop':  ['→ para, e é o único comando que abre a trava', '→ stop, and the only command that opens the latch'],
  'sw.proto.both':  ['→ ambos os lados a 10 %', '→ both sides at 10 %'],
  'sw.proto.diff':  ['→ mais impulso à esquerda: o barco vira a estibordo', '→ more thrust on the left: the boat turns to starboard'],
  'sw.proto.over':  ['→ recusado pelo firmware (teto de 30 %), motores parados', '→ refused by the firmware (30 % ceiling), motors stopped'],
  'sw.proto.steer': ['steer > 0 = estibordo', 'steer > 0 = starboard'],

  /* ---------- estado ---------- */
  'stt.title': ['Estado do projeto', 'Project status'],
  'stt.lead': [
    'O que já funciona, o que é estimativa e o que continua por decidir. Esta separação é mantida deliberadamente — é a diferença entre um projeto documentado e um projeto anunciado.',
    'What already works, what is an estimate and what is still undecided. This separation is kept deliberately — it is the difference between a documented project and an announced one.'
  ],
  'stt.done':   ['Validado em bancada', 'Validated on the bench'],
  'stt.wip':    ['Estimado, à espera de medição', 'Estimated, awaiting measurement'],
  'stt.open': ['Por fechar', 'Still open'],
  'stt.d1': ['Comunicação Raspberry Pi ↔ ESP32 por USB-C, com parser não bloqueante', 'Raspberry Pi ↔ ESP32 communication over USB-C, with a non-blocking parser'],
  'stt.d2': ['Failsafe por timeout, confirmado experimentalmente', 'Timeout failsafe, experimentally confirmed'],
  'stt.d3': ['Máquina de estados, heading hold e navegação por waypoints em simulação', 'State machine, heading hold and waypoint navigation in simulation'],
  'stt.d4': ['Logging CSV com eventos ao milissegundo', 'CSV logging with millisecond events'],
  'stt.d5': ['Raspberry Pi operacional headless, I2C e Serial ativos', 'Raspberry Pi running headless, I2C and Serial enabled'],
  'stt.d6': [
    'Barco inteiro desenhado em 3D: 108 peças de madeira, 6 peças para imprimir e 114 fios, conferidos por programa',
    'Whole boat drawn in 3D: 108 timber parts, 6 printed parts and 114 wires, checked by script'
  ],
  'stt.d7': ['Trava de propulsão no ESP32: a resposta que a destranca foi observada em bancada', 'Propulsion latch on the ESP32: the reply that unlocks it was observed on the bench'],
  'stt.d8': ['Firmware compilado pelo arduino-cli e gravado na placa', 'Firmware compiled by arduino-cli and flashed to the board'],
  'stt.d9': ['GPS NEO-8M validado em hardware: 2 600 tramas sem um checksum mau, fix com 8 satélites e HDOP 1,05', 'NEO-8M GPS validated on hardware: 2,600 frames without a single bad checksum, fix with 8 satellites and HDOP 1.05'],
  'stt.d10': ['Primeiro rumo real do BNO055 (10 nov.): calibração completa, estável a cerca de 1° em repouso', 'First real BNO055 heading (10 Nov): full calibration, steady to about 1° at rest'],
  'stt.d11': ['Componentes pesados: cerca de 2,0 kg sem a estrutura, contra 3,2 kg assumidos pelo CAD', 'Components weighed: about 2.0 kg without the structure, against 3.2 kg assumed by the CAD'],
  'stt.w1': ['Massa total entre 4,8 e 6,3 kg: os componentes estão pesados, a estrutura não', 'Total mass between 4.8 and 6.3 kg: the components are weighed, the structure is not'],
  'stt.w2': ['Impulso, corrente e autonomia, todos a partir de datasheet', 'Thrust, current and endurance, all from datasheets'],
  'stt.w3': ['Consumo real da eletrónica, ainda por medir — o limiar de regresso depende dele', 'Real electronics consumption, still unmeasured — the return threshold depends on it'],
  'stt.w4': [
    'Motores e ESCs já rodaram em bancada, a 30 %. Falta registar corrente e impulso, e a água de refrigeração não chegou a encher os tubos',
    'Motors and ESCs have run on the bench at 30 %. Current and thrust still to be logged, and the cooling water did not fill the lines'
  ],
  'stt.w5': ['Rumo calibrado com a placa na mão: por refazer no barco, com declinação e offset de montagem por medir', 'Heading calibrated with the board in hand: to be redone on the boat, with declination and mounting offset still unmeasured'],
  'stt.w6': ['Sense de tensão: código e testes prontos, divisores por montar e calibrar', 'Voltage sensing: code and tests ready, dividers still to be built and calibrated'],
  'stt.o1': [
    'Corte à distância por rádio: aceite, por montar e ensaiar. Obrigatório antes de largar a corda',
    'Remote cut-off over radio: accepted, still to be built and tested. Mandatory before letting go of the rope'
  ],
  'stt.o2': ['Posição dos alojamentos das baterias: depende da pesagem da estrutura, porque o caimento pode trocar de sinal', 'Battery bay position: depends on weighing the structure, because the trim may change sign'],
  'stt.o3': ['Trajeto de Return-To-Home — o gatilho já está decidido, o caminho não', 'Return-to-home path — the trigger is decided, the route is not'],
  'stt.o4': ['Página de comando no telemóvel e programa das duas placas de rádio', 'Phone control page and firmware for the two radio boards'],
  'stt.o5': ['Watchdog de hardware no ESP32: hoje, um loop() encravado deixaria o último PWM a sair. A fechar antes de qualquer ensaio na água', 'Hardware watchdog on the ESP32: today a hung loop() would leave the last PWM running. To be closed before any test on water'],
  'stt.o6': ['Amarrar a calibração do magnetómetro à montagem: offsets de outra montagem dariam um rumo plausível e errado', 'Tying the magnetometer calibration to the mounting: offsets from another mounting would give a plausible, wrong heading'],
  'stt.updated': ['Atualizado a 26 de dezembro de 2026', 'Updated 26 December 2026'],

  'stt.scope.t': ['Fora de âmbito, por decisão', 'Out of scope, by decision'],
  'stt.scope.b': [
    'Deteção de obstáculos, redundância de hardware, telemetria 4G/LTE e algoritmos de IA ficaram deliberadamente fora desta fase. Estão registados para que a omissão não seja lida como lacuna: o objetivo imediato é validar a arquitetura base, não acrescentar complexidade que atrasaria um veículo funcional.',
    'Obstacle detection, hardware redundancy, 4G/LTE telemetry and AI algorithms were deliberately left out of this phase. They are recorded so the omission is not read as an oversight: the immediate goal is to validate the base architecture, not to add complexity that would delay a working vehicle.'
  ],

  /* ---------- rodapé ---------- */
  'f.project':  ['Projeto pessoal de engenharia', 'Personal engineering project'],
  'f.author':   ['Gonçalo Martins da Silva', 'Gonçalo Martins da Silva'],
  'f.school':   ['Engenharia Eletrotécnica e de Computadores · Instituto Superior Técnico', 'Electrical and Computer Engineering · Instituto Superior Técnico'],
  'f.docs': [
    'Arquitetura v1.13 · esquema elétrico v1.11 · madeira v8, lista de corte R9',
    'Architecture v1.13 · electrical schematic v1.11 · timber v8, cutting list R9'
  ],
  'f.authorship': [
    'Desenho de sistema, hardware e ensaios de bancada do autor; código desenvolvido com assistência de IA e validado por testes automáticos e por medição em bancada. O log de engenharia e as mensagens de commit são também redigidos com assistência de IA, a partir das decisões e medições do autor. O log regista essas decisões e o seu porquê — incluindo as vezes em que uma ferramenta gerada estava errada e foi a bancada a prová-lo.',
    'System design, hardware and bench work by the author; code developed with AI assistance and validated by automated tests and bench measurement. The engineering log and the commit messages are also written with AI assistance, from decisions and measurements made by the author. The log records those decisions and their reasoning — including the times a generated tool was wrong and the bench proved it.'
  ],
  'f.note': [
    'Os valores apresentados mantêm o estatuto que têm na documentação técnica do projeto. Nenhum número de desempenho é ainda uma medição em água.',
    'The figures shown keep the status they hold in the project technical documentation. No performance figure here is yet a measurement on water.'
  ]
};

export function t(key, lang) {
  const e = T[key];
  if (!e) return key;
  return lang === 'en' ? e[1] : e[0];
}
