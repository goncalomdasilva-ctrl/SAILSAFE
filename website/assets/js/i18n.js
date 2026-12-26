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
  'hero.title':   ['SAILSAFE', 'SAILSAFE'],
  'hero.sub': [
    'Um catamarã elétrico de 800 mm, com propulsão diferencial por dois waterjets independentes e uma arquitetura de controlo distribuída em dois níveis. Projeto pessoal de engenharia — eletrónica de potência, sistemas embebidos, navegação autónoma e integração de sistemas.',
    'An 800 mm electric catamaran with differential thrust from two independent waterjets and a two-tier distributed control architecture. A personal engineering project spanning power electronics, embedded systems, autonomous navigation and systems integration.'
  ],
  'hero.scroll':  ['Explorar', 'Explore'],
  'j.reset':      ['Repor vista', 'Reset view'],
  'j.drag':       ['Arrasta para olhar à volta · desliza para avançar', 'Drag to look around · scroll to move on'],
  'b4.k': ['04 — Interior', '04 — Inside'],
  'b4.t': ['Dentro da caixa', 'Inside the enclosure'],
  'b4.b': [
    'Raspberry Pi e ESP32 lado a lado dentro de uma caixa IP66 ao nível do convés, com o GPS no topo do mastro e a IMU elevada e centrada. Toca em qualquer peça para veres a ficha.',
    'Raspberry Pi and ESP32 side by side inside an IP66 enclosure at deck level, the GPS at the top of the mast and the IMU raised and centred. Tap any part to see its data sheet.'
  ],
  'hero.photo':   ['Praia da Marinha, Algarve', 'Praia da Marinha, Algarve'],

  /* ---------- momentos da cena de abertura ---------- */
  'b1.k': ['01 — Propulsão', '01 — Propulsion'],
  'b1.t': ['Dois jatos, sem leme', 'Two jets, no rudder'],
  'b1.b': [
    'Cada casco leva o seu ESC e o seu conjunto motor-waterjet, uma só peça de 107 g. A viragem faz-se pela diferença de potência entre os dois lados, com o braço de 234 mm entre eixos a dar a autoridade de guinada. Os bocais ficam fixos, a direito.',
    'Each hull carries its own ESC and its own motor-waterjet unit, a single 107 g part. Turning comes from the power difference between the two sides, with the 234 mm arm between axes providing yaw authority. The nozzles are fixed, pointing straight aft.'
  ],
  'b2.k': ['02 — Flutuação', '02 — Flotation'],
  'b2.t': ['30 a 39 mm de calado', '30 to 39 mm of draft'],
  'b2.b': [
    'Os componentes já foram pesados: 2,0 kg, contra 3,2 kg no CAD. A estrutura ainda não: pela conta feita sobre a madeira de 4 mm, a massa total deve ficar entre 4,8 e 6,3 kg e o calado médio entre 30 e 39 mm. O fundo dos alojamentos das baterias está a 80 mm, seco nas duas pontas do intervalo.',
    'The components have been weighed: 2.0 kg, against 3.2 kg in the CAD. The structure has not: calculated from the 4 mm timber, total mass should fall between 4.8 and 6.3 kg and mean draft between 30 and 39 mm. The battery bay floors sit at 80 mm, dry at both ends of that range.'
  ],
  'b3.k': ['03 — Autonomia', '03 — Autonomy'],
  'b3.t': ['Decide e protege-se', 'It decides, and it protects itself'],
  'b3.b': [
    'Um Raspberry Pi calcula o rumo e os waypoints. Um ESP32 vigia-o: se deixar de receber comandos válidos durante 1,1 segundos, corta os motores sozinho. Três circuitos elétricos independentes, um por casco e um para a eletrónica.',
    'A Raspberry Pi computes heading and waypoints. An ESP32 watches over it: if valid commands stop arriving for 1.1 seconds, it cuts the motors on its own. Three independent electrical circuits, one per hull and one for the electronics.'
  ],

  'hero.author':  ['Gonçalo Martins da Silva · Instituto Superior Técnico', 'Gonçalo Martins da Silva · Instituto Superior Técnico'],

  /* ---------- visualizador ---------- */
  'v.title':      ['Modelo interativo', 'Interactive model'],
  'v.lead': [
    'Roda, aproxima e desliga subsistemas. Clica em qualquer componente para ver as suas especificações. A geometria vem diretamente do ficheiro CAD do projeto.',
    'Orbit, zoom and toggle subsystems. Click any component to see its specifications. The geometry comes straight from the project CAD file.'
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
  'v.hint':       ['Clica num componente', 'Click a component'],
  'v.hintbody': [
    'Arrasta para rodar · roda do rato para aproximar · clica numa peça para ver os detalhes. Liga «ver interior» para ver as baterias dentro dos cascos.',
    'Drag to orbit · scroll to zoom · click a part for details. Turn on "see inside" to reveal the batteries inside the hulls.'
  ],
  'v.qty':        ['Quantidade', 'Quantity'],
  'v.dims':       ['Envolvente', 'Bounding box'],
  'v.close':      ['Fechar', 'Close'],
  'v.wlnote':     ['Calado de referência a 6,2 kg (intervalo estimado: 30–39 mm)', 'Reference draft at 6.2 kg (estimated range: 30–39 mm)'],

  /* ---------- estados ---------- */
  'st.validated': ['Validado', 'Validated'],
  'st.estimated': ['Estimado', 'Estimated'],
  'st.derived':   ['Derivado', 'Derived'],
  'st.open':      ['Em aberto', 'Open'],
  'st.legend': [
    'Validado — medido ou confirmado em bancada. Estimado — cálculo de arquitetura sobre datasheet, ainda sem medição. Derivado — calculado a partir da geometria CAD. Em aberto — decisão por tomar.',
    'Validated — measured or confirmed on the bench. Estimated — architecture calculation from datasheets, not yet measured. Derived — computed from the CAD geometry. Open — decision still to be made.'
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
    'Dois cascos com núcleo em XPS de célula fechada e pele em contraplacado marítimo de 4 mm, também na proa em cunha, desenhada com quatro faces planas. Três travessas unem os cascos e aparafusam a longarinas embutidas no convés, nunca à espuma. A configuração catamarã foi escolhida pela estabilidade, pela área útil e pela distribuição de massa.',
    'Two hulls with a closed-cell XPS core and a 4 mm marine plywood skin, including the wedge bow, which is drawn with four flat faces. Three crossbeams tie the hulls together and bolt into stringers recessed in the deck, never into the foam. The catamaran configuration was chosen for stability, usable deck area and mass distribution.'
  ],
  's.power.t': ['Energia e distribuição', 'Power and distribution'],
  's.power.b': [
    'Três circuitos completamente independentes. Cada casco tem a sua LiPo 3S de 5000 mAh alojada abaixo do convés, o seu fusível de 40 A e a sua loop key XT90-S, alimentando apenas o ESC e o waterjet daquele lado. A eletrónica tem circuito próprio: LiPo 3S de 2200 mAh, fusível de 10 A, interruptor estanque e conversor DC-DC de 5 V. Nenhum cabo de potência atravessa a ponte — só passam sinais. Os negativos dos dois cascos encontram o GND da eletrónica num único ponto, dentro da caixa IP66, pelo fio preto da ficha servo de cada ESC.',
    'Three completely independent circuits. Each hull carries its own 5000 mAh 3S LiPo below deck, its own 40 A fuse and its own XT90-S loop key, feeding only that side\'s ESC and waterjet. The electronics run on their own circuit: a 2200 mAh 3S LiPo, a 10 A fuse, a sealed switch and a 5 V DC-DC converter. No power cable crosses the bridge — only signals do. The two hull negatives meet electronics ground at a single point inside the IP66 enclosure, through the black wire of each ESC servo lead.'
  ],
  's.propulsion.t': ['Propulsão', 'Propulsion'],
  's.propulsion.b': [
    'Dois waterjets independentes, cada um com o seu motor brushless de 300 W e o seu ESC de 40 A instalado junto ao motor para manter curtos os cabos de fase. Não há leme. A manobra faz-se só por empuxo diferencial entre os lados, com a autoridade de guinada a vir do braço de 234 mm entre os eixos. Os bocais ficam fixos nesta fase: o servo que os orientava foi posto de parte por não ser preciso. O regime é de deslocamento — o planeio está excluído tanto pela massa como pela forma dos cascos.',
    'Two independent waterjets, each with its own 300 W brushless motor and its own 40 A ESC mounted next to the motor to keep the phase leads short. There is no rudder. Steering is by differential thrust alone, with yaw authority from the 234 mm arm between the axes. The nozzles stay fixed in this phase: the servo that would have steered them was dropped as unnecessary. The regime is displacement — planing is ruled out by both mass and hull form.'
  ],
  's.compute.t': ['Computação', 'Compute'],
  's.compute.b': [
    'Um Raspberry Pi 4 como computador de bordo e um ESP32 como controlador de tempo real, ligados por USB-C, os dois dentro de uma caixa IP66 assente ao nível do convés. Os cabos saem por três bucins para dentro da travessa do meio, que é oca, e descem daí para cada casco: um cabo de seis fios por lado. A caixa não pode descer abaixo do convés: tem 155 mm de largura e o túnel entre cascos tem 118 mm.',
    'A Raspberry Pi 4 as on-board computer and an ESP32 as real-time controller, linked over USB-C, both inside an IP66 enclosure seated at deck level. Cables leave through three glands into the hollow middle crossbeam and drop from there into each hull: one six-core cable per side. The enclosure cannot sit below deck: it is 155 mm wide and the tunnel between hulls is 118 mm.'
  ],
  's.sensing.t': ['Perceção', 'Sensing'],
  's.sensing.b': [
    'GPS NEO-8M com antena ativa em UART dedicada, IMU BNO055 e ADC ADS1015 a partilhar o barramento I2C. O GPS está no ponto mais alto do veículo e a IMU está elevada e centrada, ambos afastados dos cabos de potência — a interferência elétrica nos sensores é um risco identificado e a separação física é a mitigação.',
    'A NEO-8M GPS with active antenna on a dedicated UART, a BNO055 IMU and an ADS1015 ADC sharing the I2C bus. The GPS sits at the highest point of the vehicle and the IMU is raised and centred, both kept away from power cabling — electrical interference with the sensors is an identified risk and physical separation is the mitigation.'
  ],

  /* ---------- especificações ---------- */
  'sp.title': ['Especificações', 'Specifications'],
  'sp.lead': [
    'Cada valor está marcado com a sua origem. Os motores e os ESCs já estão em mãos e pesados, mas ainda não giraram: nenhum número de desempenho é ainda uma medição.',
    'Every value is tagged with its provenance. The motors and ESCs are in hand and weighed, but have not spun yet: no performance figure here is a measurement.'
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
  'sf.3.b': ['Loop key XT90-S em cada casco, mais interruptor estanque no circuito da eletrónica. Sem chave inserida, aquele casco não tem alimentação — e o sinal de sense, ligado a jusante da chave, lê 0 V e reporta o ramo como desarmado.',
             'An XT90-S loop key in each hull, plus a sealed switch on the electronics circuit. With no key inserted that hull has no power — and the sense signal, tapped downstream of the key, reads 0 V and reports the branch as disarmed.'],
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

  'sf.open.t': ['Kill-switch remoto: em revisão, por montar', 'Remote kill-switch: under review, not yet built'],
  'sf.open.b': [
    'O corte é um relé na linha positiva de cada casco, a jusante do fusível e da loop key, com a bobina alimentada pela bateria desse mesmo casco. Essa parte mantém-se. O que mudou foi o rádio: o barco deixa de ter comando RC e passa a receber coordenadas por LoRa de 868 MHz, e a proposta é que uma placa própria, separada do Raspberry Pi e do ESP32 dos motores, abra os relés quando deixa de ouvir a estação de terra. Isso põe firmware do projeto no caminho de corte, que a versão anterior evitava, e a decisão está em aberto. As compensações propostas são relés normalmente abertos, watchdog de hardware, um interruptor físico em terra e rearme só por ordem explícita. As loop keys XT90-S mantêm-se como corte manual. Nada disto está montado, e continua a ser obrigatório antes de qualquer teste sem corda ou operação afastada da margem.',
    'The cut-off is a relay in the positive line of each hull, downstream of the fuse and the loop key, its coil fed by that hull own battery. That part stands. What changed is the radio: the boat no longer has an RC transmitter and will receive coordinates over 868 MHz LoRa, and the proposal is for a dedicated board, separate from the Raspberry Pi and the motor ESP32, to open the relays when it stops hearing the ground station. That puts project firmware on the cut-off path, which the previous version avoided, and the decision is still open. The proposed safeguards are normally-open relays, a hardware watchdog, a physical switch on the ground station and re-arming only on an explicit command. The XT90-S loop keys remain as the manual cut. None of it is built yet, and it remains mandatory before any untethered test or operation away from the bank.'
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
  'stt.open':   ['Decisões em aberto', 'Open decisions'],
  'stt.d1': ['Comunicação Raspberry Pi ↔ ESP32 por USB-C, com parser não bloqueante', 'Raspberry Pi ↔ ESP32 communication over USB-C, with a non-blocking parser'],
  'stt.d2': ['Failsafe por timeout, confirmado experimentalmente', 'Timeout failsafe, experimentally confirmed'],
  'stt.d3': ['Máquina de estados, heading hold e navegação por waypoints em simulação', 'State machine, heading hold and waypoint navigation in simulation'],
  'stt.d4': ['Logging CSV com eventos ao milissegundo', 'CSV logging with millisecond events'],
  'stt.d5': ['Raspberry Pi operacional headless, I2C e Serial ativos', 'Raspberry Pi running headless, I2C and Serial enabled'],
  'stt.d6': ['Arquitetura mecânica v6.1 validada em 3D', 'Mechanical architecture v6.1 validated in 3D'],
  'stt.d7': ['Trava de propulsão no ESP32: a resposta que a destranca foi observada em bancada', 'Propulsion latch on the ESP32: the reply that unlocks it was observed on the bench'],
  'stt.d8': ['Firmware compilado pelo arduino-cli e gravado na placa', 'Firmware compiled by arduino-cli and flashed to the board'],
  'stt.d9': ['GPS NEO-8M validado em hardware: 2 600 tramas sem um checksum mau, fix com 8 satélites e HDOP 1,05', 'NEO-8M GPS validated on hardware: 2,600 frames without a single bad checksum, fix with 8 satellites and HDOP 1.05'],
  'stt.d10': ['Primeiro rumo real do BNO055 (10 nov.): calibração completa, estável a cerca de 1° em repouso', 'First real BNO055 heading (10 Nov): full calibration, steady to about 1° at rest'],
  'stt.d11': ['Componentes pesados: cerca de 2,0 kg sem a estrutura, contra 3,2 kg assumidos pelo CAD', 'Components weighed: about 2.0 kg without the structure, against 3.2 kg assumed by the CAD'],
  'stt.w1': ['Massa total entre 4,8 e 6,3 kg: os componentes estão pesados, a estrutura não', 'Total mass between 4.8 and 6.3 kg: the components are weighed, the structure is not'],
  'stt.w2': ['Impulso, corrente e autonomia, todos a partir de datasheet', 'Thrust, current and endurance, all from datasheets'],
  'stt.w3': ['Consumo real da eletrónica, ainda por medir — o limiar de regresso depende dele', 'Real electronics consumption, still unmeasured — the return threshold depends on it'],
  'stt.w4': ['Motores e ESCs já rodaram em bancada, a 30 %. Falta registar corrente e impulso, e a água de refrigeração não chegou a encher os tubos', 'Motors and ESCs have run on the bench at 30%. Current and thrust still to be logged, and the cooling water did not fill the lines'],
  'stt.w5': ['Rumo calibrado com a placa na mão: por refazer no barco, com declinação e offset de montagem por medir', 'Heading calibrated with the board in hand: to be redone on the boat, with declination and mounting offset still unmeasured'],
  'stt.w6': ['Sense de tensão: código e testes prontos, divisores por montar e calibrar', 'Voltage sensing: code and tests ready, dividers still to be built and calibrated'],
  'stt.o1': ['Corte remoto por LoRa: aceitar, ou não, firmware do projeto no caminho de corte', 'Remote cut-off over LoRa: whether to accept project firmware on the cut-off path'],
  'stt.o2': ['Posição dos alojamentos das baterias: depende da pesagem da estrutura, porque o caimento pode trocar de sinal', 'Battery bay position: depends on weighing the structure, because the trim may change sign'],
  'stt.o3': ['Trajeto de Return-To-Home — o gatilho já está decidido, o caminho não', 'Return-to-home path — the trigger is decided, the route is not'],
  'stt.o4': ['Telemetria em tempo real', 'Real-time telemetry'],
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
  'f.docs':     ['Arquitetura v1.13 · esquema elétrico v1.11 · CAD v6.4 · madeira R8 (geometria do site: v6.3)', 'Architecture v1.13 · electrical schematic v1.11 · CAD v6.4 · woodwork R8 (site geometry: v6.3)'],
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
