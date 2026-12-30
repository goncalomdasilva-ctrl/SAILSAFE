# Engineering log

A viabilidade do projeto SAILSAFE tem vindo a ser analisada desde fevereiro de 2026. Durante o período letivo, o foco esteve na exploração de opções de arquitetura, integração de subsistemas e definição dos principais requisitos técnicos.

Uma das tentativas iniciais incluiu o desenho de uma PCB para integração elétrica. Essa abordagem revelou-se inadequada para distribuição de potência, sobretudo pela ausência de planos de cobre e pela fase ainda inicial de experiência em desenho de PCBs. Ainda assim, essa tentativa foi útil para clarificar restrições do sistema e reforçar a decisão de adotar uma arquitetura elétrica mais conservadora e robusta.

Após várias iterações, foi definida uma arquitetura inicial suficientemente sólida para avançar para a fase de execução e validação experimental.

### 2026-07-05

#### Trabalho realizado

* Preparação inicial do código do ESP32 antes da chegada dos ESCs e do Raspberry Pi.
* Criação do esquema elétrico v1.

#### Problemas / limitações

* Curva de aprendizagem inicial do KiCad, com algum tempo necessário para compreender a ferramenta e estruturar corretamente o esquema.

#### Resultado do dia

* Base inicial de firmware preparada.
* Primeira versão do esquema elétrico concluída.

#### Próximo passo

* Refinar a arquitetura elétrica e continuar a consolidação da documentação principal.

### 2026-07-06

#### Trabalho realizado

* Firmware inicial do ESP32 preparado.
* Esquema elétrico v1 fechado.
* Documentação principal do projeto atualizada.
* BOM consolidada.
* Estratégia de controlo inicial por Wi-Fi definida.
* Recebido o Raspberry Pi 4 para o projeto.
* Configurado cartão microSD de 32 GB com Raspberry Pi OS.
* Configurado acesso remoto por SSH.
* Atualizado o sistema operativo do Raspberry Pi.
* Ativadas as interfaces I2C e Serial.
* Instaladas ferramentas base de desenvolvimento: Python 3, pip, venv, git, i2c-tools, screen e minicom.
* Criada a estrutura inicial de pastas do projeto no Raspberry Pi.

#### Decisões técnicas

* O kill-switch físico/remoto foi identificado como requisito futuro, mas adiado por motivos de orçamento.
* Foi decidido não ligar ainda ESCs, motores ou baterias de potência antes da validação da comunicação Raspberry Pi → ESP32.

#### Problemas / limitações

* O KiCad não incluía vários módulos específicos necessários para o projeto, obrigando ao uso de conectores genéricos no esquema.
* O esquema elétrico ainda requer melhorias de representação, embora os pontos principais de arquitetura estejam definidos.
* A preparação inicial do Raspberry Pi exigiu adaptação de hardware disponível para configurar o microSD.

#### Resultado do dia

* O projeto ficou num estado técnico muito mais sólido em termos de arquitetura, documentação e preparação para testes de bancada.
* O Raspberry Pi ficou operacional e preparado para integração futura com sensores e comunicação com o ESP32.
* O projeto encontra-se a aguardar a chegada dos componentes para iniciar testes físicos.

#### Próximo passo

* Testar comunicação Raspberry Pi → ESP32 por USB.

### 2026-07-07

#### Trabalho realizado

* Iniciada a criação do repositório GitHub do projeto SAILSAFE.
* Definida a estrutura inicial para documentação pública do projeto.
* Preparado o conteúdo inicial do README e da organização de ficheiros.
* Estruturados assistentes de IA para apoio à documentação, organização de tarefas e maior consistência na escrita técnica.

#### Decisões técnicas

* Foi decidido começar com uma estrutura simples de repositório, suficientemente organizada para ser mantida sem fricção excessiva.
* A documentação pública será construída de forma incremental, em vez de tentar formalizar tudo de uma só vez.

#### Problemas / limitações

* Curva de aprendizagem inicial do GitHub e da lógica de repositórios.
* Ainda sem integração total dos ficheiros técnicos no repositório.

#### Resultado do dia

* O projeto passou a ter uma base inicial para documentação pública e portefólio técnico.
* Ficou definido um caminho mais claro para organizar arquitetura, software, hardware e registos de evolução.
* Os assistentes de IA passaram a integrar o processo como ferramenta de apoio à produtividade e revisão técnica, sem substituir validação própria.

#### Próximo passo

* Fazer upload da documentação principal, esquema elétrico, ficheiro 3D e código do ESP32 para o repositório.



### 2026-07-08

#### Trabalho realizado

* Validada comunicação Raspberry Pi 4 → ESP32 por USB (ligação detetada como /dev/ttyUSB0).
* Confirmada interface USB-série CH341 no sistema.
* Validada comunicação UART entre Raspberry Pi e ESP32.
* Confirmado formato de comando textual:
L:10 R:10
* Validada conversão interna no ESP32:
percentagem → PWM (ex.: 10% → 1100 µs).
* Confirmado funcionamento de failsafe por perda de input (timeout → motores parados).
* Criado script Python no Raspberry Pi para envio periódico de comandos (keep-alive).
* Reestruturado parser UART do ESP32 para abordagem não bloqueante baseada em buffer + newline.

#### Problemas / limitações

* Cabo USB inicial não suportava dados (sem deteção do ESP32).
* Uso de screen causava envio inválido de comandos (carácter a carácter).
* Diferença entre documentação e implementação (PWM vs percentagem).
* Parser inicial (readStringUntil) introduzia risco de bloqueio.
* Conflito de acesso à porta série ao usar simultaneamente screen e Python.

#### Decisões técnicas

* Manter arquitetura:

  * Raspberry Pi → controlo de alto nível
  * ESP32 → controlo em tempo real + failsafe
* Congelar protocolo atual:
comando textual em percentagem (L:x R:y + newline)
* Limitar output inicial a 0–30% para segurança em bancada.
* Usar keep-alive como mecanismo normal e failsafe como redundância.

#### Resultado do dia

* Cadeia de controlo RPi → ESP32 validada em bancada.
* Protocolo básico de comando e segurança funcional.
* Base sólida estabelecida para integração futura com ESCs e motores.

#### Próximo passo

* Validar repetibilidade do keep-alive e comando STOP.
* Evoluir comando para modelo throttle + steering.
* Só depois iniciar integração com ESCs, motores e testes de potência.





### 2026-07-10

#### Trabalho realizado

* Aquisição de material elétrico para preparação da montagem física do sistema.
* Compra de cabos elétricos com secções de 6 mm², 1,5 mm² e 0,75 mm².
* Compra de conectores Wago para ligações de baixa corrente e sinais.
* Compra do carregador para as baterias LiPo.
* Aquisição de consumíveis e acessórios necessários à futura montagem elétrica.

#### Decisões técnicas

* Reservar o cabo de 6 mm² para o circuito de potência: bateria de 5000 mAh, fusíveis, barramentos e alimentação dos ESCs.
* Reservar o cabo de 1,5 mm² para alimentação da eletrónica, entrada do conversor DC-DC e ligação de referência entre os negativos dos dois subsistemas.
* Reservar o cabo de 0,75 mm², ou os fios originais dos módulos, para sinais PWM, GND de sinal e sensores.
* Manter os Wagos limitados a ligações de baixa corrente e sinais, não os utilizando no caminho principal de corrente dos motores.

#### Resultado do dia

* Material elétrico principal obtido para iniciar a preparação e os testes de montagem.
* Cablagem disponível com secções diferenciadas para potência, eletrónica e sinais.

#### Próximo passo

* Definir a arquitetura mecânica dos cascos, a localização das caixas, dos ESCs e das passagens de cabos antes de cortar ou montar a estrutura definitiva.

### 2026-07-11

#### Trabalho realizado

* Revisão crítica da arquitetura mecânica e elétrica do primeiro protótipo.
* Definição preliminar de dois cascos em XPS de célula fechada, revestidos com fibra de vidro e resina epóxi.
* Definição de reforços locais em contraplacado nas popas, pontos de fixação das travessas, base da caixa central e ponto de recuperação por corda.
* Definição preliminar de dimensões: aproximadamente 800 mm de comprimento total, 350 mm de largura total, cascos com cerca de 100–110 mm de largura e 130–140 mm de altura.
* Definição de três travessas estruturais: frontal, central e traseira.
* Análise da passagem dos cabos por conduítes no interior das travessas e, depois, pela face superior/interior dos cascos, devidamente fixos e protegidos.
* Revisão da localização dos ESCs, passando a privilegiar a instalação de cada ESC próximo do respetivo waterjet para reduzir o comprimento dos três cabos de fase do motor.
* Consolidação da separação das duas baterias: LiPo 5000 mAh dedicada à propulsão e LiPo 2200 mAh dedicada à eletrónica através do conversor DC-DC.
* Clarificação da estratégia de GND comum entre potência e eletrónica.

#### Decisões técnicas

* Não ligar os positivos das duas baterias e não colocar as baterias em paralelo.
* Ligar o negativo da bateria de potência ao barramento negativo de potência e o negativo da bateria de eletrónica ao ponto de GND da eletrónica.
* Criar uma única ligação de referência, em estrela, entre o GND da eletrónica e o barramento negativo de potência.
* Manter os fios GND que acompanham os sinais PWM dos dois ESCs, sem depender exclusivamente destes fios finos para estabelecer o GND comum do sistema.
* Usar cabo de 6 mm² entre a distribuição de potência e cada ESC.
* Usar cabo de 1,5 mm² para a ligação única de referência entre o GND eletrónico e o barramento negativo de potência.
* Isolar os fios de 5 V/BEC dos ESCs, caso existam, enquanto a eletrónica for alimentada pelo conversor DC-DC dedicado.
* Não fixar os waterjets diretamente ao XPS; utilizar contraplacado reforçado na popa, laminado e selado, com parafusos, anilhas e vedação adequados.
* Manter os ESCs acessíveis, protegidos contra água e com possibilidade de dissipação térmica; não os encapsular permanentemente em foam ou epóxi.

#### Riscos e limitações identificados

* A estimativa inicial de massa de 1,8–2,2 kg pode ser otimista para o protótipo completo; a massa real deve ser medida durante a construção.
* O XPS sem laminação não possui resistência suficiente para impactos, parafusos ou cargas concentradas.
* Cabos exteriores mal fixos podem entrar na admissão dos waterjets, sofrer abrasão ou conduzir água para as caixas.
* A inexistência de kill-switch físico/remoto mantém a restrição de testes na água com corda de recuperação, potência limitada e supervisão direta.

#### Resultado do dia

* Conceito mecânico preliminar consolidado para uma construção híbrida: XPS + fibra de vidro + epóxi, com reforços estruturais em contraplacado.
* Percurso preliminar de cabos e localização dos ESCs definidos.
* Arquitetura de duas baterias e GND comum clarificada sem união dos positivos.
* Base técnica preparada para atualizar o documento de arquitetura para a versão v1.5.

#### Próximo passo

* Confirmar as dimensões físicas e a massa de todos os componentes.
* Fazer uma disposição à escala real em cartão antes de cortar XPS ou madeira.
* Confirmar o modelo exato, o procedimento de arming e a presença de BEC nos ESCs.
* Comprar os materiais mecânicos e de laminação após confirmar disponibilidade, compatibilidade e quantidades.

### 2026-07-12
 
#### Trabalho realizado
 
* Compra de contraplacado para os cascos e para a estrutura.
* Iteração de vários modelos CAD (.step); consolidada a versão v3 do modelo: caixas centrais ocas em contraplacado de 9 mm com tampas, placa base a distribuir a carga da pilha de caixas pelas travessas 1 e 2, componentes internos modelados (baterias, bus bars, fusível principal, Raspberry Pi 4, ESP32, DC-DC, BNO055, ADS1015, módulo GPS), antena GPS relocalizada para o topo da tampa e coberturas de proteção sobre os ESCs.
* Revisão do orçamento de massa com base nos volumes reais do modelo v3: ≈4,5–5,5 kg tal como modelado (madeira ≈2,6 kg, XPS ≈0,74 kg, fibra+epóxi ≈0,45 kg, restantes componentes ≈1,3 kg), invalidando a estimativa anterior de 1,8–2,2 kg.
* Análise de compatibilidade massa/potência: a 5,5 kg, ≈110 W/kg e impulso/peso estimado de 0,4–0,55 — adequado a navegação em deslocamento e ao OBJ-001; planeio excluído. Calado estimado ≈31 mm (≈6 mm/kg), favorável à submersão das admissões dos waterjets.
* Documento de arquitetura atualizado para v1.6: REQ-MEC-003, secções 5.3 e 17.2 e histórico de revisões.
* Conversor DC-DC colocado em funcionamento, com saída estimada em ≈5,1 V reais.
* Diagnóstico do multímetro: erro de escala consistente de ×1,86 confirmado com três referências independentes (LiPo a 11,8 V confirmados pelo carregador vs 22 lidos; pilha alcalina ~1,6 V vs 3,00 lidos; leitura do DC-DC coerente com o mesmo fator).
#### Decisões técnicas
 
* Alvo de saída do DC-DC fixado em 5,1 V (compensação da queda na cablagem até ao Raspberry Pi); ligação do Pi condicionada a verificação sob carga.
* Validação do DC-DC feita por medição comparativa contra referência conhecida, dado o erro de escala do multímetro; valores absolutos deste multímetro considerados não fiáveis até substituição.
* Meta de aligeiramento estrutural registada na v1.6: contraplacado de 5–6 mm nas caixas, travessas furadas ou em tubo de alumínio 20×20 e possível unificação das duas caixas (objetivo 3,5–4,0 kg).
#### Problemas / limitações
 
* Multímetro com leituras infladas por fator ≈1,86 (referência interna degradada); compartimento da pilha inacessível até agora, substituição pendente.
* As leituras erradas causaram falso alarme inicial (baterias aparentemente a 21–22 V e DC-DC aparentemente a 9,4–9,6 V), consumindo tempo de diagnóstico.
* A compra de contraplacado para os cascos pode implicar mudança da arquitetura de cascos (XPS + fibra → contraplacado), com impacto direto no orçamento de massa da v1.6; decisão ainda não formalizada.
#### Resultado do dia
 
* DC-DC operacional com saída estimada correta; baterias validadas como saudáveis (11,8 V confirmados pelo carregador).
* Modelo CAD v3 com componentes integrados e correções estruturais; documentação de arquitetura atualizada para v1.6 com orçamento de massa realista.
* Material estrutural (contraplacado) adquirido.
#### Próximo passo
 
* Adquirir multímetro fiável antes de qualquer teste com ESCs e motores.
* Verificar a saída do DC-DC sob carga e remedir a referência no fim da sessão.
* Decidir formalmente a arquitetura dos cascos (XPS + fibra vs contraplacado) e refazer o cálculo de massa antes de qualquer corte definitivo.
* Manter a disposição à escala real antes do corte, conforme definido a 2026-07-11.

  
### 2026-07-13
 
#### Trabalho realizado
 
* Consolidação física da cadeia de alimentação de 5 V: soldaduras reforçadas, fusível adicionado ao circuito e termorretráctil aplicado em todas as ligações.
* Validação da saída do conversor DC-DC: 5 V estáveis confirmados após a consolidação.
* Análise comparativa das duas vias de alimentação do Raspberry Pi 4: entrada USB-C (com cabo A-para-C descarnado) vs pinos GPIO (5 V nos pinos 2/4, GND nos pinos 6/14).
* Avaliação dos cabos disponíveis: cabo A-para-C descarnado considerado subdimensionado para a corrente do Pi 4 (condutores finos, retorno pela malha de blindagem); identificado cabo micro-B para a ligação Pi → ESP32.
* Definição do procedimento de identificação dos pinos GPIO com multímetro (continuidade pino 2 ↔ pino 4; continuidade pino 6 ↔ carcaça USB) e do procedimento de soldadura (solda no topo do pino, ≤3–4 s, termorretráctil, alívio de tensão com abraçadeira ao furo de montagem).
#### Decisões técnicas
 
* Alimentar o Raspberry Pi 4 pelos pinos GPIO (2/4 = +5 V; 6/14 = GND) com fio de 0,75 mm², usando os dois pares para dividir corrente e dar redundância mecânica; via USB-C mantida como alternativa.
* Alimentar o ESP32 exclusivamente pelo cabo USB a partir do Pi (dados + alimentação); não ligar VIN em simultâneo com USB.
* Instalar condensador eletrolítico (470–1000 µF, ≥10 V) junto ao ponto de entrega no Pi, como reservatório para picos de corrente; cerâmico de 100 nF a adicionar quando disponível.
* Riscos de soldadura identificados: ponte entre pino 2 (5 V) e pino 1 (3,3 V) é destrutiva; verificação final de continuidade 5 V↔GND e 5 V↔3,3 V obrigatória antes de dar corrente.
* Critério de aceitação da alimentação: vcgencmd get_throttled = 0x0 com o sistema em bateria.
#### Problemas / limitações
 
* Apenas disponível o condensador eletrolítico; o cerâmico de 100 nF fica pendente (impacto reduzido: filtra ruído de alta frequência, não afeta a estabilidade de tensão média).
* Multímetro de confiança ainda por adquirir; medições de corrente e verificações finais dependem dele.
#### Resultado do dia
 
* Cadeia de alimentação de 5 V consolidada e protegida (fusível + termorretráctil), com saída estável.
* Arquitetura de alimentação do par Pi/ESP32 decidida e documentada: DC-DC → GPIO do Pi; Pi → USB → ESP32.
* Procedimentos de identificação de pinos, soldadura e verificação definidos antes da execução.
#### Próximo passo
 
* Soldar os rabichos de 0,75 mm² aos pinos GPIO com o procedimento definido.
* Primeiro arranque do Pi em bateria; verificar get_throttled; só depois ligar o ESP32 e repetir.
* Testar o cabo micro-B (deteção de /dev/ttyUSB0) e correr keep-alive + failsafe integralmente em bateria.
* Comprar multímetro e condensador cerâmico de 100 nF.

### 2026-07-14

#### Trabalho realizado
- Soldadura do condensador eletrolítico junto ao ponto de alimentação do Raspberry Pi 4.
- Soldadura dos cabos de alimentação diretamente aos pinos de alimentação do Raspberry Pi:
  - +5 V nos pinos físicos 2 e 4;
  - GND nos pinos físicos 6 e 14.
- Isolamento das ligações e preparação da cablagem para alimentar o Raspberry Pi através do conversor DC-DC.
- Primeiro ensaio de alimentação do Raspberry Pi através do circuito do barco.
- Observação dos LEDs de alimentação e atividade durante o arranque.
- Teste comparativo com alimentação através da entrada USB-C.
- Ligação do cartão microSD ao computador para diagnóstico.
- Confirmação de que o cartão era reconhecido fisicamente e de que a partição `bootfs` permanecia acessível.
- Regravação do Raspberry Pi OS através do Raspberry Pi Imager.
- Nova configuração do Wi-Fi, hostname, utilizador e acesso por SSH.

#### Decisões técnicas
- Não alimentar simultaneamente o Raspberry Pi pela entrada USB-C e pelos pinos GPIO.
- Validar inicialmente o Raspberry Pi sem o ESP32, sensores ou outros periféricos ligados.
- Confirmar primeiro o funcionamento do Raspberry Pi através de uma fonte USB-C de confiança.
- Repetir posteriormente o teste com alimentação exclusiva através da bateria e do conversor DC-DC.
- Utilizar `sudo poweroff` antes de interromper fisicamente a alimentação, sempre que existir acesso ao sistema.
- Manter `vcgencmd get_throttled` como principal verificação interna da qualidade da alimentação.
- Adotar `throttled=0x0` como critério inicial de aceitação da alimentação pelo circuito do barco.

#### Problemas / limitações
- Durante o primeiro ensaio existiu receio de danificar o Raspberry Pi devido à alimentação direta pelos pinos GPIO.
- A alimentação foi interrompida antes de o sistema concluir o arranque e sem encerramento controlado.
- Após a interrupção, ocorreu provável corrupção de ficheiros ou da configuração do Raspberry Pi OS no cartão microSD.
- O Raspberry Pi deixou de ficar acessível por SSH e não apareceu de forma fiável na rede local.
- Alguns endereços IP encontrados respondiam a `ping`, mas recusavam ligações na porta 22, dificultando a identificação do Raspberry Pi.
- A tentativa de ativar manualmente o SSH através da partição `bootfs` não resolveu imediatamente o problema.
- Foi necessário regravar o cartão microSD para recuperar uma instalação limpa e eliminar a incerteza causada pela possível corrupção de ficheiros.

#### Resultado do dia
- Não foram observados sinais imediatos de dano elétrico no Raspberry Pi, como fumo, cheiro a queimado, aquecimento rápido ou perda do LED vermelho de alimentação.
- O cartão microSD não ficou fisicamente danificado: continuou a ser reconhecido pelo computador e a partição `bootfs` permaneceu acessível.
- A falha de acesso foi associada a corrupção lógica ou perda da configuração do sistema, e não a uma avaria física confirmada.
- O Raspberry Pi OS foi regravado com sucesso.
- O hostname `sailsafe-pi`, o utilizador, o Wi-Fi e o acesso por SSH foram novamente configurados.
- O Raspberry Pi voltou a ficar preparado para acesso remoto.
- A alimentação através do circuito soldado ficou pendente de validação completa com o Raspberry Pi arrancado exclusivamente pela bateria e pelo conversor DC-DC.

#### Lições aprendidas
- O LED vermelho confirma a presença de alimentação, mas não garante, por si só, que a tensão esteja correta e estável.
- O LED verde pode piscar intensamente durante o arranque e apenas ocasionalmente depois, sem que isso represente necessariamente uma falha.
- Interromper a alimentação durante a atividade do cartão pode corromper o sistema de ficheiros sem danificar fisicamente o microSD.
- O cartão microSD deve ser regravado quando a instalação ainda não contém dados importantes e o estado do sistema fica incerto.
- A alimentação do Raspberry Pi deve ser validada de forma incremental, começando pelo Raspberry Pi isolado.
- Deve existir um procedimento de encerramento seguro antes de desligar fisicamente a alimentação.
- A validação visual dos LEDs deve ser complementada por verificações internas do sistema.

#### Próximo passo
- Confirmar o arranque e o acesso por SSH com alimentação USB-C.
- Encerrar corretamente o Raspberry Pi com `sudo poweroff`.
- Retirar completamente a alimentação USB-C.
- Arrancar o Raspberry Pi exclusivamente através da bateria e do conversor DC-DC.
- Confirmar que não existe nenhuma outra fonte ligada simultaneamente à linha de 5 V.
- Após o arranque, executar `vcgencmd get_throttled`.
- Confirmar que o resultado é `throttled=0x0`.
- Executar `uptime` para verificar se o Raspberry Pi não reiniciou.
- Consultar os registos de possíveis problemas de alimentação com `dmesg | grep -i -E "under-voltage|voltage|thrott"`.
- Manter o Raspberry Pi ligado durante 10–15 minutos e repetir as verificações.
- Só depois ligar o ESP32 por USB e repetir o teste de estabilidade da alimentação.

### 2026-07-15

#### Trabalho realizado
- Validação completa da alimentação do Raspberry Pi 4 através do conversor DC-DC ligado aos pinos GPIO.
- Execução de stress test (CPU 100%) para validação de estabilidade elétrica.
- Monitorização do estado de alimentação através de vcgencmd get_throttled.
- Confirmação de ausência de undervoltage e throttling durante operação sob carga.
- Configuração e validação do systemd para execução automática do software.
- Criação do serviço sailsafe.service em /etc/systemd/system/.
- Debug de erros de configuração do systemd:
  - Correção de paths inválidos (/etc/system vs /etc/systemd/system).
  - Correção do utilizador (pi → goncalo).
  - Correção do caminho do script Python.
- Integração inicial com GitHub:
  - Clonagem do repositório SAILSAFE para o Raspberry Pi.
  - Introdução do fluxo de deploy baseado em git (git pull).
- Diagnóstico de falha de execução do serviço:
  - Identificação de ausência de código no Raspberry Pi.
  - Identificação de inconsistência na estrutura do repositório.
- Revisão e refactor do código Python de controlo:
  - Implementação de retry automático da porta serial.
  - Tratamento de exceções na escrita e leitura.
  - Reconexão automática em caso de falha.
  - Tornar o código compatível com execução via systemd.

#### Decisões técnicas
- Utilizar systemd como mecanismo de execução automática do software no Raspberry Pi.
- Utilizar GitHub como fonte única de verdade para o código (deploy via git pull).
- Definir um ponto de entrada único para o sistema: software/main.py.
- Implementar robustez mínima no código antes de integração com hardware (retry + reconexão).
- Adiar implementação de udev rules para fixação da porta serial para fase seguinte.
- Manter potência de saída limitada (≈10%) para testes iniciais.

#### Problemas / limitações
- Estrutura do repositório GitHub inconsistente e não alinhada com o systemd.
- Ausência inicial do código no Raspberry Pi após reset do sistema.
- Dependência de path fixo (/dev/ttyUSB0) sem garantia de persistência.
- Possível ausência de dependências Python (ex: pyserial).
- Ausência de kill-switch físico/remoto (restrição já conhecida).
- Código ainda sem validação completa com hardware real (ESP32).

#### Resultado do dia
- Alimentação do Raspberry Pi validada sob carga máxima (sem throttling).
- systemd configurado corretamente e funcional ao nível de sistema.
- Pipeline de deploy (GitHub → Raspberry Pi) definido e operacional.
- Código Python atualizado para versão robusta compatível com operação contínua.
- Sistema global próximo de execução autónoma.

#### Riscos identificados
- Porta serial dinâmica (/dev/ttyUSB0 pode mudar após reboot).
- Falha de comunicação com ESP32 pode levar a ausência de controlo.
- Ausência de kill-switch mantém risco operacional em testes reais.
- Estrutura do repositório pode causar erros de integração futuros.

#### Próximo passo
- Confirmar estrutura final do repositório:
  - SAILSAFE/software/main.py
- Executar teste manual do script Python no Raspberry Pi.
- Validar funcionamento do serviço systemd (estado active running).
- Instalar dependências Python necessárias (pyserial).
- Testar comunicação real Raspberry Pi ↔ ESP32.
- Implementar udev rule para fixar a porta serial.

### 2026-07-16

#### Trabalho realizado
- Revisão crítica do plano de desenvolvimento com base em restrições logísticas (impossibilidade de receber encomendas durante duas semanas).
- Definição de estratégia de desenvolvimento em duas fases:
  - Semana fora: foco exclusivo em software e integração lógica.
  - Regresso: início da construção da estrutura mecânica com apoio especializado.
- Análise detalhada do sistema de segurança e decisão de adiar a implementação do kill-switch remoto baseado em RC.
- Introdução de uma solução temporária de segurança:
  - utilização de loop key XT90 como método de corte manual de energia.
- Revisão da arquitetura elétrica para acomodar a ausência de kill-switch remoto:
  - bateria → loop key → fusível principal → distribuição → ESCs.
- Planeamento da distribuição de fusíveis:
  - fusível principal (~80A estimado)
  - fusíveis individuais de 40A por ESC.
- Definição de política de testes para fase atual:
  - testes de motores apenas em bancada
  - potência limitada
  - sistema fisicamente contido
- Decisão de adiar aquisição de sistema RC (rádio + receiver) para fase posterior, por restrições de orçamento.
- Consolidação da estratégia de compras:
  - prioridade a conectores (XT90, XT60), fusíveis e solução de corte manual
  - adiamento de componentes não críticos para a fase atual.
- Planeamento detalhado do uso do tempo durante as próximas semanas:
  - desenvolvimento de software durante o período fora
  - desenvolvimento mecânico após regresso

#### Decisões técnicas
- Implementar loop key XT90 como solução de kill manual temporária.
- Adiar sistema de kill-switch remoto baseado em RC para fase posterior.
- Adiar aquisição de rádio e receiver devido a restrições de orçamento e ausência de necessidade imediata.
- Separar claramente fases de desenvolvimento:
  - Fase 1: software e integração lógica
  - Fase 2: estrutura e integração física
- Limitar testes de potência até existência de sistema de segurança mais robusto.

#### Problemas / limitações
- Ausência de conectores adicionais XT90 limita montagem elétrica completa.
- Impossibilidade de receber encomendas durante duas semanas impede avanço em subsistema de potência.
- Ausência de multímetro impede validação elétrica detalhada (tensão, continuidade, quedas).
- Ausência de kill-switch remoto limita segurança em testes com motores.
- Dependência de ferramentas e apoio externo para construção da estrutura.

#### Resultado do dia
- Estratégia global do projeto ajustada à realidade logística e financeira.
- Arquitetura elétrica simplificada e adaptada à fase atual.
- Plano de desenvolvimento para as próximas semanas claramente definido.
- Riscos principais identificados e mitigados dentro do possível.

#### Riscos identificados
- Dependência de corte manual de energia (loop key) como único mecanismo de segurança.
- Potencial erro de ligação elétrica sem instrumentação adequada.
- Possível atraso na integração de potência devido a falta de componentes.
- Risco de comportamento inesperado dos ESCs em cortes sob carga.

#### Próximo passo
- Finalizar software do Raspberry Pi:
  - garantir execução estável via systemd
  - implementar logging básico
  - integrar leitura da IMU
- Validar comunicação contínua Raspberry Pi ↔ ESP32.
- Preparar estrutura do código para integração futura do controlo (heading hold).
- Definir layout físico preliminar da estrutura antes da construção.
- Adquirir conectores e componentes elétricos assim que possível após regresso.

  
### 2026-07-17

#### Trabalho realizado
- Revisão do feedback técnico recebido sobre as prioridades imediatas do projeto: implementação de um corte físico independente, desenvolvimento de heading hold antes da navegação por waypoints e logging completo desde o início dos testes.
- Revisão da arquitetura de segurança da Fase 1, tendo em conta a indisponibilidade temporária de um kill-switch remoto.
- Definição de uma solução temporária de corte manual através de uma loop key com conector XT90.
- Definição da cadeia elétrica de segurança: bateria de propulsão → loop key XT90 → fusível principal → distribuição → fusíveis individuais → ESCs.
- Atualização do documento principal de arquitetura da versão v1.9 para v1.10.
- Adição da secção 10.1 — Arquitetura de Segurança Temporária — Fase 1.
- Adição de SAFE-007 para falha total do sistema, com corte manual imediato de energia através da loop key.
- Adição de TEST-011 para validar o comportamento do sistema durante a remoção da loop key.
- Adição de RISK-009, relativo ao possível comportamento imprevisível dos ESCs durante um corte de energia sob carga.
- Atualização de OPEN-008 para registar a loop key como solução temporária e manter o kill-switch remoto como requisito obrigatório antes de operação autónoma ou testes sem corda.
- Inclusão explícita da loop key no diagrama da arquitetura elétrica.
- Revisão do estado do fusível principal de 100 A.
- Definição do plano de desenvolvimento do software até 2026-07-26.
- Separação entre as funcionalidades que podem ser desenvolvidas sem hardware físico e as validações que dependem da chegada da loop key, GPS, ESCs e restantes componentes.
- Definição de uma abordagem baseada em fontes simuladas para desenvolver e testar o heading hold e a navegação por waypoints sem depender imediatamente do BNO055 ou do GPS físico.

#### Decisões técnicas
- Utilizar temporariamente uma loop key XT90 como meio manual de corte da alimentação da propulsão durante a Fase 1.
- Instalar a loop key entre a bateria de propulsão e o fusível principal, garantindo que a sua remoção desenergiza todo o circuito de potência dos ESCs.
- Manter o kill-switch remoto independente como requisito obrigatório antes de testes sem corda, operação autónoma ou operação afastada da margem.
- Não considerar a loop key como substituto definitivo do kill-switch remoto, uma vez que exige a presença física do operador e não permite corte à distância.
- Não energizar os ESCs antes de existir um meio físico, imediato e independente de cortar a alimentação.
- Não transportar os ESCs para os trabalhos de software enquanto não estiver prevista a sua energização; os ESCs poderão ser levados apenas para inspeção, identificação de ligações ou preparação da montagem.
- Manter os testes em água proibidos enquanto não existir um sistema de recuperação por corda, supervisão direta e potência limitada.
- Alterar o estado do fusível principal de 100 A de “confirmado” para estimativa baseada no dimensionamento teórico de dois ESCs de 40 A.
- Validar o valor definitivo do fusível principal apenas depois de existirem medições reais de corrente, incluindo picos de arranque e funcionamento simultâneo dos dois motores.
- Implementar e validar primeiro o heading hold, antes de avançar para a navegação por waypoints.
- Começar o heading hold com um controlador proporcional simples, adiando a utilização de PI ou PID até existirem dados físicos que justifiquem maior complexidade.
- Normalizar o erro angular do heading para o intervalo entre −180° e +180°, evitando erros durante a transição entre 359° e 0°.
- Separar as fontes de dados da lógica de controlo, permitindo utilizar heading e posição simulados enquanto o BNO055 e o GPS físico não estiverem disponíveis.
- Criar uma fonte de posição simulada para desenvolver o cálculo de distância, bearing, raio de chegada e transição entre waypoints.
- Identificar explicitamente todos os dados simulados como sintéticos, evitando apresentá-los como medições reais.
- Implementar o logging antes dos testes físicos dos ESCs e antes da validação da navegação autónoma.
- Criar um ficheiro CSV diferente para cada sessão, contendo timestamps, estado do sistema, modo de controlo, comandos, estado da comunicação, failsafe, heading, GPS e dados dos waypoints.
- Implementar uma máquina de estados com, pelo menos, BOOT, DISARMED, ARMED, RUNNING, FAILSAFE e ERROR.
- Garantir que o sistema inicia sempre em estado seguro e que os comandos de movimento são rejeitados enquanto o sistema estiver desarmado.
- Garantir que o regresso da comunicação após um failsafe não provoca movimento automático; deverá ser exigido um novo comando explícito de arming.
- Manter o comando STOP com prioridade absoluta sobre qualquer modo manual ou automático.
- Definir como objetivo para 2026-07-26 a conclusão do software MVP em bancada lógica e simulação, sem declarar ainda o sistema autónomo como fisicamente validado.

#### Problemas / limitações
- A loop key XT90 ainda não se encontra disponível, ficando prevista apenas para a semana seguinte.
- A ausência da loop key impede, por razões de segurança, a energização dos ESCs através da bateria de propulsão.
- O GPS físico ainda não se encontra disponível.
- A integração e calibração física do BNO055 não estão concluídas.
- O valor de 100 A do fusível principal ainda não foi confirmado através de medições reais.
- O comportamento dos ESCs durante a inicialização, arming, timeout, corte de energia e reposição da alimentação permanece por validar.
- O neutro real, a gama de comando e a resposta dos ESCs ainda não foram medidos.
- A afinação do heading hold não pode ser concluída apenas por simulação, pois dependerá da resposta física do barco, da inércia, dos waterjets, do vento e das condições da água.
- A navegação por waypoints poderá ser implementada com dados simulados, mas continuará pendente de validação com GPS físico e testes na água.
- O prazo até 2026-07-26 permite concluir o MVP de software, mas não permite garantir a validação física completa de todos os subsistemas que ainda não estão disponíveis.

#### Resultado do dia
- Documento principal de arquitetura atualizado e fechado como SAILSAFE Architecture v1.10.
- Arquitetura temporária de segurança com loop key XT90 definida e documentada.
- Limitações da solução temporária e condições obrigatórias para testes registadas formalmente.
- Estado do fusível principal corrigido para refletir que o valor de 100 A continua por validar experimentalmente.
- Decisão tomada de não energizar os ESCs antes da chegada da loop key ou da disponibilidade de outro meio de corte físico devidamente dimensionado.
- Confirmado que a ausência temporária da loop key e do GPS não bloqueia o desenvolvimento do software.
- Definida uma estratégia de desenvolvimento com GPS e heading simulados.
- Heading hold priorizado antes da navegação por waypoints.
- Logging definido como funcionalidade obrigatória antes dos testes físicos.
- Plano de trabalho estabelecido para concluir o software MVP até 2026-07-26.
- Validações físicas pendentes claramente separadas das funcionalidades implementáveis em simulação.

#### Lições aprendidas
- Um failsafe por timeout protege contra perda de comunicação, mas não cobre todos os modos de falha possíveis do software, ESP32 ou ESCs.
- Um botão STOP por software não substitui um corte físico independente da eletrónica de controlo.
- Uma solução temporária de segurança deve ter as suas limitações explicitamente documentadas, não podendo ser apresentada como equivalente à solução definitiva.
- “Implementado” e “validado fisicamente” são estados diferentes e devem ser registados separadamente.
- A ausência temporária de sensores ou atuadores não impede o desenvolvimento quando o software utiliza interfaces bem separadas e fontes simuladas.
- O heading hold deve ser validado antes dos waypoints, porque a navegação por GPS depende de um controlo de rumo estável e previsível.
- O logging deve ser desenvolvido antes dos ensaios físicos, para garantir que qualquer falha ou comportamento inesperado pode ser posteriormente analisado.
- Os dados sintéticos são adequados para testar a lógica, desde que sejam claramente identificados e não sejam confundidos com medições reais.
- A complexidade do controlador deve aumentar apenas quando os resultados experimentais demonstrarem essa necessidade.

#### Próximo passo
- Consolidar e congelar o protocolo de comunicação Raspberry Pi → ESP32.
- Rever o parser não bloqueante do ESP32 e confirmar a utilização de newline como delimitador.
- Implementar uma máquina de estados explícita no ESP32.
- Garantir arranque em DISARMED e rejeição de movimento antes de um comando ARM válido.
- Confirmar o funcionamento do keep-alive a 5 Hz e do timeout de comunicação.
- Garantir que STOP tem prioridade sobre todos os restantes comandos.
- Criar o sistema de logging por sessão no Raspberry Pi.
- Criar fontes simuladas de heading e posição.
- Implementar e testar a normalização do erro angular.
- Implementar o controlador proporcional inicial de heading hold.
- Desenvolver a gestão de waypoints utilizando posições sintéticas.
- Adiar a energização dos ESCs até à chegada da loop key e à preparação da cadeia de potência protegida por fusíveis.


### 2026-07-18

#### Trabalho realizado
- Configuração completa de autenticação SSH no Raspberry Pi para integração com GitHub.
- Geração de chave SSH (ed25519) e validação de autenticação sem password.
- Alteração do remote do repositório de HTTPS para SSH (git@github.com).
- Validação da ligação através de git fetch.
- Diagnóstico da ausência de ficheiros de comunicação (serial_link.py) no sistema local.
- Identificação de inconsistências entre repositório GitHub e diretório local.
- Execução de git pull para sincronização completa com o repositório remoto.
- Análise da estrutura resultante após sincronização.
- Identificação de estrutura incorreta no repositório:
  - pasta com nome inválido ("rasberry pi")
  - duplicação de diretórios (rasberrypi vs software/rasberry pi)
- Tentativas de reorganização manual do sistema de ficheiros.
- Identificação de erros recorrentes devido a:
  - typos nos paths
  - uso incorreto de nomes com espaços
- Localização correta do ficheiro serial_link.py dentro de:
  software/rasberry pi/
- Início do processo de refactor da estrutura de pastas para arquitetura modular:
  - raspberrypi/comms
  - raspberrypi/control

#### Decisões técnicas
- Utilizar exclusivamente SSH para operações Git no Raspberry Pi.
- Utilizar GitHub como fonte de verdade única para o código.
- Corrigir a estrutura do repositório antes de avançar com desenvolvimento.
- Adotar uma arquitetura modular:
  - comms (comunicação)
  - control (lógica de decisão)
  - main (orquestração)
- Eliminar nomes inválidos (espaços e typos) em diretórios.
- Priorizar consistência de naming como requisito de arquitetura.
- Adiar desenvolvimento de lógica de controlo até estrutura do projeto estar estável.

#### Problemas / limitações
- Estrutura do repositório inconsistente (pastas duplicadas e mal nomeadas).
- Presença de espaços em nomes de diretórios (ex: "rasberry pi") a dificultar comandos shell.
- Múltiplos typos nos paths (rasberry, rasberypi, rasberrpi).
- Dificuldade em localizar ficheiros devido a inconsistência estrutural.
- Confusão entre diretório local e conteúdo sincronizado do Git.
- Falta de disciplina inicial no versionamento (ficheiros fora do repo).
- Curva de aprendizagem do sistema de ficheiros Linux e comandos CLI.

#### Resultado do dia
- Sistema Git totalmente funcional via SSH.
- Ligação Raspberry Pi ↔ GitHub estabilizada.
- Repositório sincronizado com sucesso.
- Ficheiro serial_link.py confirmado no repositório.
- Problemas de localização de ficheiros diagnosticados.
- Identificada a causa raiz:
  - estrutura incorreta + naming inconsistente
- Plano claro para reorganização do projeto.
- Base estabelecida para modularização do software.

#### Lições aprendidas
- `git fetch` não atualiza ficheiros locais (necessário `git pull`).
- A estrutura do repositório é tão importante como o código.
- Espaços em nomes de diretórios criam fricção significativa.
- Pequenos erros de naming (typos) escalam rapidamente em sistemas reais.
- O Git não protege contra má organização — apenas versiona o estado atual.
- Debug de sistemas reais depende de inspeção direta (ls, find, pwd).
- AI não substitui visibilidade sobre o sistema real.
- Integração (filesystem + Git + código) é mais difícil que programação isolada.

#### Próximo passo
- Eliminar estrutura duplicada (remover rasberrypi manual).
- Renomear corretamente:
  software/rasberry pi → raspberrypi
- Remover pasta software após migração.
- Criar estrutura final:
  - raspberrypi/comms
  - raspberrypi/control
  - raspberrypi/logging
- Mover serial_link.py para raspberrypi/comms/.
- Validar execução do módulo de comunicação isoladamente.
- Fazer commit da nova estrutura limpa.
- Iniciar implementação de main.py.
- Integrar modelo throttle + steering.


### 2026-07-19

#### Trabalho realizado
- Estudo dedicado do centro de gravidade e da distribuição de peso (documento SAILSAFE_estudo_CG_distribuicao_peso_v1), com orçamento de massas por componente (posições x/z), hidrostática integrada da geometria v5 e comparação de quatro configurações.
- Quantificação do problema na configuração v5: pilha placa base → caixa de baterias → caixa IP66 com topo a ≈385 mm e z_G ≈ 142 mm (≈105 mm acima da linha de água; calado estático ≈37 mm).
- Avaliação das opções: B1 (pilha pousada no convés, −8 mm), B2 (caixa suspensa entre travessas, −24 mm), A (duas baterias alojadas nos cascos, −33 mm) e C (combinada, −42 mm teóricos).
- Cálculo do lastro equivalente: igualar a opção C com chumbo no fundo exigiria ≈2,7 kg (+46 % de massa, +19 % de área molhada); lastro rejeitado.
- Revisão da arquitetura elétrica para três circuitos independentes, sem cabos de potência a atravessar a ponte: por casco, LiPo 5000 → fusível 40 A → loop key XT90-S → ESC → waterjet; na caixa IP66, LiPo 2200 dedicada → fusível/interruptor → DC-DC 5 V → Raspberry Pi + ESP32 + sensores.
- Definição da estratégia de comunicação: Wi-Fi do Pi para desenvolvimento; recetor ExpressLRS 868 MHz (UART/CRSF) como elo de segurança planeado, com canal de três posições desarmado / autónomo / recall; LoRa/4G apenas como evolução posterior.
- Definição das regras de recall/RTH: na Fase 1, recall = paragem dos motores; na Fase 2, recall = Return-To-Home com posição de casa gravada no momento de armar, recusa de arming sem fix GPS e station-keeping à chegada; perda de ligação executa a mesma ação do recall.
- Atualização do documento principal de arquitetura de v1.10 para v1.11: nova secção 20, tabelas vivas (REQ, energia 5.2, BOM, Apêndice B), OPEN-003 fechado e OPEN-006/OPEN-008 atualizados.
- Geração do modelo CAD v6 em STEP (25 sólidos nomeados: cascos com alojamentos escavados, travessas, longarinas, escotilhas, baterias, caixa IP66, calços, transom inserts e waterjets).
- Verificação geométrica 3D com identificação de dois conflitos que o estudo em vista lateral não apanhou: o túnel entre cascos tem 118 mm e a caixa IP66 tem 155 mm de largura (a caixa não pode descer abaixo do convés); e o vão T1–T2 da v5 (133 mm) não recebe nem os alojamentos (165 mm) nem a caixa (204 mm).
- Consolidação do layout v6: T2 reposicionada para X = 485 (vão T1–T2 de 217,5 mm); alojamentos com interior 165×62, centros X = 341 e Y = ±123, fundo interior a z = 45; caixa IP66 pousada em quatro calços de 6 mm ao nível do convés (fundo a z = 152), retida por ripas nas faces de T1/T2; longarinas de convés divididas em dois troços por casco (interrompidas nas escotilhas).
- Recalculo com as cotas finais: z_G ≈ 107 mm (−35 mm vs v5), massa estimada ≈6,2 kg, calado ≈39 mm, x_G ≈ 474 vs LCB ≈ 456 (ligeiro caimento à popa, favorável à alimentação dos jatos).
- Emissão da blueprint madeira v6 (3 folhas: vistas de conjunto, lista de corte revista e detalhes dos alojamentos e do apoio da caixa), em substituição da folha v5.
- Definição prática do GND comum na nova topologia: referência exclusivamente pelos fios de GND das fichas servo dos ESCs até ao ESP32, num único ponto na caixa IP66; sense de tensão das duas baterias de propulsão por fio único de positivo com resistência de ≈10 kΩ na origem e divisor junto ao ADS1015.
- Definição construtiva das loop keys: fêmea XT90-S em série no positivo (ambos os fios da tomada são positivo), chave em macho com pinos em ponte de 12 AWG, montada em poço recortado no convés entre a escotilha e o ESC, com cordão e boia; fusível dentro do alojamento, junto à bateria.
- Definição da sequência de operação: eletrónica primeiro (ESP32 a emitir neutro), só depois inserir as chaves; desarme pela ordem inversa.

#### Decisões técnicas
- Adotada a opção C revista (v6) como arquitetura mecânica: duas baterias de propulsão alojadas nos cascos, eliminação da caixa de baterias e da placa base (peças 3–9 da lista de corte) e caixa IP66 ao nível do convés.
- Rejeitado o uso de lastro para baixar o centro de gravidade; reservados apenas 50–100 g para acerto fino do caimento após a pesagem real.
- Adotada a topologia de três circuitos elétricos independentes; a ligação em estrela entre negativos definida a 2026-07-11 fica sem efeito, substituída pela referência por GND de sinal.
- Adotados dois loop keys (um por casco) como corte manual, substituindo o loop key único na distribuição central; fusível principal de 100 A e bus bars eliminados (proteção por fusível de 40 A junto a cada bateria).
- Rejeitado o corte de energia por rádio com relé ou MOSFET no caminho de potência: num barco autónomo, o corte remoto correto atua no sinal (STOP/recall por software), porque um corte de energia em perda de ligação impediria o próprio RTH; interruptor de estado sólido comandado pelo ESP32 registado apenas como upgrade opcional futuro.
- Ligar o sense de tensão a jusante da tomada do loop, de modo a que a mesma medição indique também o estado armado/desarmado de cada casco; o modo autónomo deverá recusar arming com um casco desarmado.
- Manter as regras LiPo (18.4) estendidas aos alojamentos: forro de contraplacado selado (sem contacto do LiPo com o XPS), respiro no rebordo da escotilha, carregamento sempre fora do barco — agora com três baterias.
- TEST-011 passa a ser executado nos dois ramos de propulsão (remoção e inserção de cada chave, com verificação de ausência de movimento durante o arming).

#### Problemas / limitações
- Os ficheiros de arquitetura originais não estavam disponíveis na primeira sessão de análise; o estudo partiu da folha blueprint v5 e as massas da eletrónica são estimativas assinaladas, a substituir por pesagens reais.
- Erratas identificadas no estudo de CG entretanto emitido: a profundidade do alojamento é de 101 mm desde o convés (fundo a z = 45; onde se lê 55 mm) e a posição ótima teórica das baterias (x ≈ 270) não é construível — as restrições geométricas fixam x = 341.
- O z_G real da v6 (≈107 mm) é 7 mm pior do que o ótimo teórico da opção C (≈100 mm), por a caixa IP66 não poder descer abaixo do convés.
- A segunda LiPo 5000, as loop keys XT90-S, o recetor ELRS e o multímetro fiável continuam por adquirir; todos os valores de massa, calado e trim permanecem "estimados", não "validados".
- A descarga assimétrica das duas baterias de propulsão passa a ser um modo de degradação próprio da nova topologia; mitigação por saída com cargas iguais e compensação de trim por software, pendente de validação física.

#### Resultado do dia
- Arquitetura mecânica e elétrica revista e fechada como SAILSAFE Architecture v1.11, com cotas finais na blueprint madeira v6 e no modelo SAILSAFE_concept_v6.step.
- Centro de gravidade reduzido de ≈142 para ≈107 mm (−25 %) sem lastro, com trim longitudinal dentro do alvo e autonomia duplicada pela segunda bateria.
- Cadeia de segurança clarificada em três camadas: física (loop keys por casco), lógica (arming/recall por software e, futuramente, ELRS) e automática (failsafe por timeout e watchdog).
- Conjunto de documentos coerente entre si: estudo de CG, documento de arquitetura v1.11, blueprint v6 e STEP v6.

#### Lições aprendidas
- Um estudo em vista lateral não substitui a verificação geométrica 3D: dois conflitos de montagem (largura do túnel e vãos entre travessas) só apareceram ao modelar o conjunto.
- Mover massa para baixo é muito mais eficiente do que acrescentar lastro; o lastro paga-se em calado, área molhada e autonomia.
- Num sistema autónomo, o kill remoto pertence à camada de sinal, não à de potência: cortar energia à distância destruiria a própria capacidade de o barco voltar.
- Separar circuitos elimina classes inteiras de falhas (brownout do Pi, paralelo de baterias), mas cria modos novos (descarga assimétrica) que têm de ser monitorizados.
- O ótimo teórico de um cálculo deve ser sempre confrontado com as restrições construtivas antes de entrar na documentação.

#### Próximo passo
- Pesar todos os componentes reais (waterjets, ESCs, caixa IP66 equipada, baterias) e recalcular z_G e x_G com as fórmulas do estudo de CG antes de qualquer corte.
- Fazer a disposição à escala real no vão T1–T2 (escotilhas + caixa) para confirmar as folgas de 3 e 3,5 mm.
- Adquirir a segunda LiPo 5000, as loop keys XT90-S (fêmeas + machos para as chaves e uma sobresselente), o divisor de tensão e o multímetro.
- Atualizar o esquema elétrico KiCad para a topologia de três circuitos.
- Prosseguir o plano de software de 2026-07-17 (máquina de estados, logging, heading hold com fontes simuladas), agora com o estado armado/desarmado por casco lido pelo sense.

### 2026-07-20

#### Trabalho realizado
- Reescrita do `serial_link.py`: de script de teste (comando fixo 10/10 em loop) para classe reutilizável `SerialLink`:
  - nenhuma ação ao ser importado; nunca envia comandos por iniciativa própria;
  - `connect()` devolve True/False em vez de lançar exceção com o ESP32 ausente;
  - tratamento de exceções em escrita/leitura e STOP (0/0) garantido no fecho da porta;
  - protocolo textual `L: x R: y\n` mantido intacto.
- Teste do módulo com o ESP32 desligado: aviso limpo e saída sem traceback (cenário "ESP32 ausente sem crash" validado).
- Commit e push da alteração; upstream da branch develop configurado no Raspberry Pi.
- Correção da localização do `main.py`: movido de `software/` para `software/raspberry_pi/` com `git mv`.
- Reescrita do `main.py` para integrar o `SerialLink`:
  - abre a ligação série se o ESP32 existir e escuta telemetria;
  - tentativa de religação automática a cada 10 s;
  - mantém-se em DISARMED — nunca envia comandos de propulsão;
  - STOP + fecho da porta garantidos ao sair (SIGINT/SIGTERM).
- Teste do `main.py` sem ESP32: arranque limpo, tolerância à ausência da porta e encerramento seguro confirmados.
- Primeira ligação física do ESP32 ao Raspberry Pi nesta fase: deteção em `/dev/ttyUSB0`.
- Execução do `main.py` com o ESP32 ligado: ligação série ativa e encerramento limpo.
- Validação da comunicação bidirecional com comando STOP (0/0):
  - resposta do ESP32: `Left: 0% -> 1000 us | Right: 0% -> 1000 us`;
  - failsafe do firmware confirmado em condições reais (`FAILSAFE ATIVO - motores parados` após comando isolado).

#### Decisões técnicas
- O `serial_link.py` passa a ser um módulo passivo: quem decide o que enviar é o `main.py`; o único valor por defeito é o STOP.
- O `main.py` permanece DISARMED nesta fase; a validação com hardware foi feita apenas com escuta e STOP, sem comandos de propulsão.
- Testes realizados com o ESP32 alimentado exclusivamente por USB, sem potência aos motores.
- Confirmada implicação de design para a fase seguinte: o modo ARMED terá de enviar comandos periódicos (heartbeat), caso contrário o failsafe do ESP32 corta os motores.

#### Problemas / limitações
- ESP32 inicialmente ligado à porta USB-C do Raspberry Pi (entrada de alimentação, não porta de dados) — sem deteção; resolvido ao mudar para uma porta USB-A.
- O firmware do ESP32 não envia telemetria por iniciativa própria; responde apenas a comandos recebidos.
- Porta série ainda fixa em `/dev/ttyUSB0`, sem udev rule (pendente de fase anterior).
- Eco do terminal ao colar heredocs longos dificulta a confirmação visual; a validação passou a ser feita por execução (um ficheiro truncado daria `SyntaxError`).

#### Resultado do dia
- Cadeia de comunicação Raspberry Pi ↔ ESP32 validada ponta a ponta com o novo código modular.
- Failsafe do ESP32 confirmado com hardware real, como segunda camada de segurança independente do Pi.
- Dois commits publicados na branch develop: refactor do `serial_link.py` e integração no `main.py`.

#### Próximo passo
- Implementar a máquina de estados DISARMED/ARMED no `main.py`, com heartbeat periódico e transições explícitas e seguras entre estados.


### 2026-07-21

#### Trabalho realizado
- Implementada máquina de estados mínima DISARMED ↔ ARMED no `main.py`, com controlo por teclado em bancada (a=ARM, d=DISARM, s=STOP, q=sair).
- Adicionado heartbeat a 5 Hz no estado ARMED (comando 0/0), para manter o failsafe do ESP32 satisfeito sem mover os motores.
- Garantido arranque sempre em DISARMED; rejeição de ARM sem ligação série; STOP com prioridade absoluta; regresso/perda da ligação série nunca arma sozinho.
- Criado o módulo de logging `telemetry/logger.py` (classe `SessionLogger`): um ficheiro `session_<timestamp>.csv` por arranque, colunas `timestamp, event, state, detail`, escrita com flush imediato.
- Adicionado `logs/` ao `.gitignore` (dados de execução, não versionados).
- Integrado o `SessionLogger` no `main.py`: registo de BOOT, SERIAL, STATE, TX, RX, STOP, WARN e SHUTDOWN.
- Validação com hardware real (ESP32 por USB, sem potência aos motores): máquina de estados e logging testados ponta a ponta.
- Três commits publicados na branch `develop` (`9e9ede9`, `b04e118`, `20797b8`).

#### Decisões técnicas
- Heartbeat fixado em 5 Hz (200 ms), com folga larga sobre o timeout do failsafe do ESP32.
- No estado ARMED, o heartbeat envia 0/0 por agora, por ainda não existir fonte de propulsão; o objetivo desta fase foi validar o mecanismo, não mover motores.
- Logging definido com esquema genérico (`event`/`state`/`detail`) para acomodar futuros campos de heading, GPS e waypoints sem quebrar o formato.
- Logs mantidos dentro do projeto (`software/raspberry_pi/logs/`), fora do controlo de versões.
- Adotar daqui em diante o fluxo editar-no-PC → `git push` → `git pull` no Pi, abandonando a edição direta no Pi.

#### Problemas / limitações
- O terminal/SSH do Pi corrompeu repetidamente colagens de várias linhas (perda e substituição de caracteres), impedindo colar ficheiros via heredoc. Contornado com transferência em base64 partida em pedaços pequenos e verificada por hash — solução funcional mas lenta, a eliminar com o fluxo Git.
- O parser não-bloqueante ocasionalmente lê meia linha por ciclo, partindo mensagens do ESP32 em dois registos (ex.: `Right: 0%` e `-> 1000 us` separados); conteúdo correto, apresentação por limpar.
- Surge um `COMANDO INVALIDO` inicial (lixo no buffer quando a porta abre e o ESP32 reinicia); inofensivo, motores parados.
- Heartbeat a 0/0 apenas; sem controlo de propulsão real até existir loop key e cadeia de potência protegida.

#### Resultado do dia
- Máquina de estados DISARMED/ARMED operacional e validada com hardware, com as duas camadas de segurança (heartbeat + failsafe do ESP32) confirmadas a trabalhar em conjunto.
- Sistema de logging por sessão funcional, com timestamps ao milissegundo.
- Timeout do failsafe do ESP32 medido a partir dos logs: ≈ 1,1 s após o último comando — margem confortável face aos 200 ms do heartbeat.
- Cadência do heartbeat confirmada nos dados (~204 ms entre envios).

#### Lições aprendidas
- O logging paga-se sozinho: permitiu medir o timeout do failsafe e a cadência do heartbeat sem instrumentação extra.
- Uma máquina de estados só é segura se o estado seguro for o de arranque e se nenhum evento (perda/regresso de ligação) provocar movimento automático.
- Colar código via terminal não é fluxo de trabalho; a fonte de verdade em Git com `git pull` no destino evita corrupção e retrabalho.

#### Próximo passo
- Migrar o fluxo de desenvolvimento para editar no PC e sincronizar por `git pull` no Pi.
- Limpar o parser das linhas partidas e filtrar o `COMANDO INVALIDO` do arranque.
- Iniciar o heading hold com fontes de heading e posição simuladas (controlador proporcional), conforme o plano de 2026-07-17.
- Adiar a energização dos ESCs até à chegada da loop key e da cadeia de potência protegida por fusíveis.


### 2026-07-22

#### Trabalho realizado
- Adotado o fluxo de trabalho baseado em Git: clonado o repositório no PC (via HTTPS), passando o desenvolvimento a editar-no-PC -> commit/push -> git pull no Pi, eliminando a transferência de código por base64 no terminal.
- Corrigido o parser série do lado do Pi: read_line passa a acumular bytes num buffer interno e só devolve linhas completas; connect faz reset_input_buffer para descartar o lixo de arranque do ESP32 (fim do COMANDO INVALIDO inicial).
- Implementada a lógica de controlo de rumo em control/heading.py: normalize_angle (intervalo -180..+180), heading_error (evita o salto 359<->0) e HeadingController proporcional com saturação.
- Implementado o mixer de propulsão em control/mixer.py: converte throttle + steer em comandos L/R, com saturação.
- Criada a fonte de heading sintética em control/sources.py (SimulatedHeading) e um ciclo fechado de simulação controlador -> mixer -> barco.
- Criados testes automáticos sem hardware (tests/test_heading.py, tests/test_mixer.py), incluindo o caso crítico do salto angular.
- Integrado o modo NAV na máquina de estados do main.py: em NAV, o heading hold gera comandos L/R (limitados a 30%) enviados ao ESP32, com a malha fechada pelo simulador; regista heading e comandos no CSV.
- Validação com hardware real na comunicação: NAV testado com o ESP32 ligado, com o rumo simulado a convergir de 0 para o alvo de 90 graus em ~7 s e os motores a estabilizarem em 20/20. O ESP32 aceitou todos os comandos.
- Auditoria de segredos ao repositório e ao histórico (limpa: sem chaves, passwords, IPs ou emails privados); adicionada LICENSE (MIT) com aviso de segurança.
- Fusão develop -> main; histórico reescrito para uniformizar o autor de todos os commits como Gonçalo Silva; push forçado e re-sincronização do Pi.
- Implementada a navegação por waypoints em control/navigation.py (haversine_m, bearing_deg, WaypointNav) com SimulatedBoat (posição + rumo) em control/sources.py e tests/test_navigation.py; ciclo fechado simulado a percorrer dois waypoints (100 m Norte + 100 m Este) validado no PC e no Pi.

#### Decisões técnicas
- Manter o desenvolvimento do heading hold em simulação: sem motores a malha não se fecha fisicamente; a fonte de dados fica separada da lógica para trocar o simulado pelo BNO055 real sem alterar o controlador.
- Reconciliar o teto de segurança: o Pi limita os comandos de NAV a 30%, alinhando com o PERCENT_MAX_SAFE imposto pelo ESP32.
- Manter o controlador proporcional puro (sem I/D), conforme decidido a 2026-07-17.
- Descartado o uso de um LLM para previsão de eficiência/consumo: é um problema de regressão numérica com estrutura física (modelo físico de energia + regressão sobre os logs + medição de corrente/tensão), não de linguagem.
- Passar a trabalhar diretamente na branch main (projeto solo; a develop cumpriu o seu papel durante a reestruturação).

#### Problemas / limitações
- Falha de importação no Pi por módulos escritos mas não commitados antes de se construir por cima deles; lição: commitar cada peça antes de depender dela.
- O ciclo fechado do NAV é sintético; a afinação real do controlador só será possível com motores e testes na água.
- O BNO055 ainda não está integrado nem calibrado; waypoints pendentes de GPS real.

#### Resultado do dia
- Fluxo de desenvolvimento profissional estabelecido (Git como fonte de verdade).
- MVP de navegação em simulação: heading hold + waypoints, integrado na máquina de estados e validado com comunicação real ao ESP32.
- Repositório público em ordem: main como branch principal, LICENSE, autoria uniformizada.

#### Lições aprendidas
- Separar fontes de dados da lógica de controlo permite desenvolver navegação sem sensores/atuadores reais.
- No fluxo Git, dependências têm de ser commitadas antes do código que as usa.
- Escolher a ferramenta pelo problema: previsão física pede modelo físico e dados medidos, não um LLM.

#### Próximo passo
- Ligar o WaypointNav ao modo NAV do main.py (bearing do waypoint como alvo do heading hold).
- Preparar a interface RealHeading para o BNO055 (teste de rodar à mão, sem motores).
- Adiar a energização dos ESCs e motores até à chegada da loop key e da cadeia de potência protegida por fusíveis.


### 2026-07-23

#### Trabalho realizado
- Revisão mecânica maior: produzido o blueprint em madeira v6.1 (5 folhas). Baterias alojadas dentro dos cascos (X=341, Y=+/-123, fundo z=45, ~6 mm acima da linha de água), eliminando a placa base e a caixa central de baterias. Caixa IP66 (204x155) pousada ao nível do convés (fundo z=152, topo z=252), com calços e ripas de retenção aparafusadas a T1/T2. Travessa T2 recolocada em X=485. Escotilhas 185x85 com reforço perimetral, junta de neopreno 3 mm, 6 insertos M4 de latão e parafusos de orelhas em nylon; compartimento não hermético com respiro (regra 18.4). Pele em contraplacado marítimo 3 mm; proa (X 0-200) laminada em fibra de vidro + epóxi; lista de materiais consolidada (folha 5).
- Correção geométrica da v6 verificada em 3D: o túnel entre cascos (118 mm) é mais estreito do que a caixa IP66 (155 mm), impedindo a caixa de descer abaixo do convés.
- Definidas as sequências de serviço das baterias (retirar chaves -> abrir escotilhas -> extração pela patilha -> carregar fora do barco) e de montagem (fechar tampas -> ligar eletrónica -> esperar neutro do ESP32 -> inserir chaves).
- Pesquisa sobre o kill-switch remoto: avaliada e descartada a hipótese de usar uma antena DVB TW25.
- Definição da arquitetura de logging e armazenamento de dados a bordo e em terra.
- Enquadramento do projeto como campo de treino para a cadeira de Algoritmos e Estruturas de Dados (AED).
- Análise de âmbito para futura câmara e sensores.

#### Decisões técnicas
- Kill-switch remoto: a antena DVB TW25 não serve (antena de receção de TV, banda UHF de broadcast; não transmite nem corta). A solução é um sistema RC de hobby (2,4 GHz) com failsafe do recetor a cortar a potência, ou um link LoRa com heartbeat; a antena tem de ser da banda do rádio escolhido. Mantém-se a loop key XT90 como corte manual temporário.
- Logging a bordo: ficheiro sequencial (CSV ou registos binários de tamanho fixo) com flush regular, sobre um buffer circular em array estático - sem base de dados e sem malloc em ciclo de tempo real. SQLite fica reservado para análise em terra.
- Confirmado que a navegação por waypoints é geometria + controlo (haversine, bearing, cross-track, PID de rumo), não algoritmos de grafos; pathfinding só entraria para zonas proibidas ou cobertura de área.
- Usar o projeto como aplicação prática da AED: buffer circular para amostras a alta frequência, lista ligada para a lista de waypoints da missão, structs + ponteiros para os registos.
- Câmara e sensores adiados para depois do núcleo. Se adicionada, a câmara grava a bordo e analisa-se em terra (sincronização vídeo-logs por timestamp; metadados em SQLite). Preferir geofencing por GPS à deteção de obstáculos por sensores.

#### Problemas / limitações
- PIR não funciona na água; ultrassons e ToF/laser comportam-se mal com ondas e reflexos; deteção de obstáculos em superfície é um problema difícil (câmara + visão), fora do âmbito atual.
- Processamento de vídeo em tempo real no Pi é proibitivo em CPU e consumo.
- Kill-switch remoto continua por resolver em hardware.

#### Resultado do dia
- Arquitetura mecânica consolidada na v6.1, com as baterias nos cascos e simplificação estrutural.
- Estratégia de dados clara: sequencial + buffer circular a bordo, SQLite em terra.
- Caminho do kill-switch remoto esclarecido (RC/LoRa, não antena de TV).

#### Lições aprendidas
- A estrutura de dados certa depende do padrão de acesso: array circular para fluxo contínuo, lista ligada para coleções pequenas e ordenadas editadas manualmente.
- malloc em ciclo de tempo real evita-se por princípio.
- Trabalho de bancada de alto valor sem ESCs nem motores: gravar dados reais do IMU/GPS e afinar o controlo contra dados gravados.

#### Próximo passo
- Ligar o WaypointNav ao modo NAV do main.py, fechando a navegação autónoma completa em simulação.
- Implementar o buffer circular de logging como exercício de AED.
- Definir o sistema de rádio para o kill-switch remoto (RC 2,4 GHz vs LoRa) e a cadeia de corte.
- Manter a proibição de energizar ESCs/motores até existir corte físico dimensionado.

### 2026-07-24

#### Trabalho realizado
- Adicionado `hardware/mechanical/SAILSAFE_concept_v6_2.step`: o modelo v6 (exportação real do Fusion) com aberturas de acesso às baterias cortadas nos dois cascos, para extração vertical dos packs 5000.
- Recorte por casco: janela retangular X 258.5-423.5, Y +/-90.5 a +/-155.5, do assento da bateria (z=45) através do convés (z=146). Deixa lábio de ~10 mm dentro da pegada da escotilha (185x85) para a tampa assentar; folga de 5 mm em X e ~8 mm em Y à volta do pack (155x48x35). Livre entre T1 e T2 (sem travessa por cima).
- Verificado programaticamente (OpenCASCADE): 25 componentes preservados com nomes originais; apenas casco_direito e casco_esquerdo alterados (-50 cm3 cada); janela do convés confirmada aberta (0 cm3 de material residual). Restantes 23 corpos idênticos em volume e bounding box.

#### Notas / limitações
- O corte foi feito por operação booleana sobre a geometria exportada; o ficheiro foi reescrito pelo kernel OpenCASCADE (cabeçalho deixa de ser "Autodesk Translation Framework") e não traz histórico paramétrico. Para versão 100% limpa com timeline, replicar o recorte no Fusion com as cotas acima e reexportar STEP.
- Mantido o `SAILSAFE_concept_v6_1.step` (esboço de caixas) no repo; substituição/remoção fica para decisão separada.

#### Efeito no CG
- As duas baterias 5000 (baixas, z 45-80, simétricas em Y, centradas em X~341) são as maiores massas removíveis. Retirá-las não induz adorno lateral (simetria) mas sobe o CG e desloca-o ligeiramente para a ré; reverificar trim com baterias fora.

#### Próximo passo
- Ligar o WaypointNav ao modo NAV do main.py (navegação autónoma completa em simulação).
- Confirmar as cotas de acesso à bateria contra o blueprint v6.1 e, se necessário, replicar o recorte no Fusion para o modelo mestre.

### 2026-07-25

(Sessão da noite de 25 para 26; os commits correspondentes ficam com data de 26.)

#### Trabalho realizado
- Revisão do esquema elétrico v1.11 durante a passagem do desenho para KiCad. Detetado um erro de dimensionamento no sense de tensão: com o divisor 10k/2k2 (k=0.180328), uma LiPo 3S carregada dá 2.272 V à entrada do ADS1015, acima do FSR por omissão de ±2.048 V. O limite de saturação referido à bateria é 11.36 V, ou seja toda a zona útil de descarga (12.6 → 11.4 V) lia saturado; a bateria pareceria cheia até já ir a meio da descarga.
- Correção adotada sem alterar hardware: PGA do ADS1015 em ±4.096 V (GAIN_ONE). Fundo de escala passa a 22.71 V de bateria, com resolução de 11.09 mV (3.70 mV por célula).
- Escrita a especificação `hardware/electrical/SAILSAFE_sense_v1_11_1.md`: tabelas de conversão, análise de erro, filtro, reserva de canais para corrente, alterações a fazer no KiCad e plano de verificação em bancada.
- Fechada a navegação autónoma em simulação: o modo NAV do `main.py` deixa de manter um rumo fixo de 90° e passa a seguir o bearing do waypoint atual, dado pelo WaypointNav. Era o ponto 1 da lista de próximos passos e o último item em falta do MVP de software.
- `main.py`: `SimulatedHeading` substituído por `SimulatedBoat` (o modo NAV precisa de posição, não só de rumo); acrescentada a missão de demonstração (dois waypoints, 40 m a Norte e depois 40 m a Este) e o raio de chegada de 4 m; removida a constante NAV_TARGET.
- Extraída a função `nav_step()`, um passo de navegação sem qualquer I/O: posição → bearing → heading hold → mixer → barco.
- Novo `tests/test_nav_mode.py` com 8 testes. Passam os 18 testes do projeto (heading 3, mixer 4, navigation 3, nav_mode 8).
- Verificado o ciclo fechado a 5 Hz: missão concluída em 619 passos (~124 s), com a viragem para o segundo waypoint a convergir em ~20 s.

#### Decisões técnicas
- Manter o divisor 10k/2k2 em vez de apertar para 10k/1k5: a resolução extra não se traduz em precisão real (o erro dominante são os resistores, não o ADC) e mantém margem para 4S — 16.8 V dá 3.03 V, dentro do FSR e do máximo absoluto de entrada (VDD+0.3 = 5.3 V).
- Resistores de sense especificados a 1 % metal film. A 5 % o erro seria ±1.07 V a 12.6 V, mais de um terço da janela útil de descarga.
- Calibração de um ponto por canal em software (multímetro → fator de escala em configuração), porque mesmo a 1 % o erro (±0.21 V) é ~19x pior que a resolução do ADC.
- Condensador de 1 µF em paralelo com o resistor inferior de cada divisor (fc = 88 Hz com Rsrc = 1.80 k), para rejeitar o ruído de comutação do ESC.
- Reservados A2/A3 do ADS1015 para ISENSE_E / ISENSE_D (ACS758LCB-050U, Hall isolado, 60 mV/A, 33 mA por conta). Sem corrente não há modelo de autonomia possível; os quatro canais ficam exatamente preenchidos.
- Fim de missão vai a DISARMED com `stop_motors()` explícito, em vez de ficar em ARMED. Zera a propulsão de forma ativa em vez de depender do timeout do failsafe, e não deixa o barco armado à espera; coerente com o princípio de estado seguro por omissão.
- Ao entrar em NAV a missão é recriada do início, a partir da posição atual do barco. Carregar em `n` reinicia sempre a missão, sem estado escondido de execuções anteriores.
- `nav_step()` devolve um namedtuple (left, right, bearing, dist, done, lat, lon), e a posição devolvida é a do instante da decisão e não a de depois do movimento, para o log registar aquilo sobre que o controlador decidiu.
- Testes incluem invariantes de segurança e não só convergência: comandos sempre em [0, 30] (sem marcha atrás, abaixo do teto do ESP32), missão concluída nunca devolve propulsão residual, e coerência entre NAV_THROTTLE, SAFE_MAX e o heartbeat face ao failsafe de ~1 s.

#### Problemas / limitações
- Com os quatro canais do ADS1015 ocupados não sobra entrada para monitorizar o próprio rail de 5 V. A saída do ACS758 é ratiométrica à sua alimentação e o ADS1015 mede contra referência interna, portanto oscilações do 5 V desviam a leitura de corrente. Compensação ratiométrica exigiria um segundo ADS1015 (endereço alternativo pelo pino ADDR).
- Liga-se ao pendente dos servos no rail de 5 V: se os servos ficarem nesse rail, os picos de corrente deles passam a contaminar também a leitura de corrente.
- Um dos testes falhou à primeira por erro do próprio teste (não registava a amostra de chegada ao último waypoint, dando 4.1 m contra um raio de 4.0 m). Corrigido no teste; a navegação estava certa.
- O modo NAV continua a exigir ligação série aberta para arrancar, por isso o ciclo principal completo não é testável sem ESP32; só `nav_step()` é que é. Limitação aceite, não defeito.
- Nada do sense está verificado em hardware: o ADS1015 e os sensores de corrente ainda não existem na bancada.
- Tudo na navegação continua sintético: sem GPS, sem BNO055, sem motores. O que está validado é a lógica, não o comportamento do barco na água.

#### Resultado do dia
- MVP de software concluído dentro do prazo que o próprio log tinha fixado para 2026-07-26: máquina de estados, heading hold, navegação por waypoints, logging e testes, tudo validado em simulação com comunicação real ao ESP32.
- Corrigido um erro de dimensionamento do sense que teria inutilizado a leitura de bateria sem dar sinal de avaria — leria sempre um valor plausível, só que errado.

#### Lições aprendidas
- Verificar sempre a gama de entrada de um ADC contra a configuração por omissão, e não só contra o máximo absoluto. O circuito estava eletricamente seguro e mesmo assim inútil: a saturação não queima nada, só mente.
- Num divisor resistivo, o erro dominante costuma ser a tolerância dos resistores e não a resolução do conversor. Vale mais gastar em 1 % e calibrar um ponto do que em bits.
- Um teste que falha não é necessariamente um defeito no código; desta vez o erro estava no próprio teste. Convém ler o que o teste mede antes de mexer naquilo que ele testa.
- Extrair a lógica para uma função sem I/O (`nav_step`) foi o que tornou o modo NAV testável sem hardware. O que depende de portas série e ficheiros não se consegue testar; o que é cálculo puro, sim.
- Começar a perceber o código já escrito antes de acrescentar camadas por cima. Definida a ordem de leitura de baixo para cima: mixer → heading → navigation → sources → logger/serial → main → firmware do ESP32.

#### Próximo passo
- Interface `RealHeading` para o BNO055 (teste de rodar à mão, sem motores), substituindo a fonte sintética de rumo sem tocar no controlador.
- Buffer circular de logging como exercício de AED.
- Aplicar no KiCad as alterações de sense: tolerância 1 % em R1..R4, condensadores de 1 µF nos dois divisores, nós ISENSE_E/ISENSE_D em A2/A3, e nota do PGA junto de U4.
- Exportar o STEP do Fusion para substituir o `SAILSAFE_concept_v6_1.step` (esboço de caixas) e decidir a sua remoção.
- Kill-switch remoto (RC 2,4 GHz vs LoRa) e cadeia de corte — continua a ser o bloqueio para qualquer ensaio na água.

### 2026-07-26

#### Trabalho realizado
- Modelo de conceito `SAILSAFE_concept_v6_3.step`: o v6_2 tinha só estrutura, baterias e waterjets. Acrescentados 16 sólidos com os componentes que faltavam — eletrónica dentro da caixa IP66, ESCs e motores nos cascos.
- Dentro da caixa (interior útil X 254,5..453,5 · Y ±75 · Z 154,5..252): `raspberry_pi_4` (85×56×20, sobre espaçadores de 8 mm), `esp32_devkit` (55×28×13), `bno055_imu` (20×27×5) sobre `suporte_BNO055`, `gps_modulo` (25×25×8) sobre `suporte_GPS`, `conversor_DCDC_5V` (65×35×20), `distribuidor_fusiveis` (60×40×30), `sensor_corrente` (31×13×15) e `ads1015` (25×18×4).
- Nos cascos: `esc_dir`/`esc_esq` (80×40×30) sob a longarina de ré, e `motor_dir`/`motor_esq` (cilindro Ø36×70) coaxiais com o waterjet, ligados por `veio_motor_*` (Ø5×20) até à admissão.
- `bateria_pi_2200` redimensionada de 120×60×30 (valor inventado) para 105×35×25 (LiPo 3S 2200 mAh real) e movida para a antepara de vante, atravessada — no sítio antigo colidia com o Raspberry Pi.
- Escrito `hardware/mechanical/tools/build_concept_v6_3.py`, que gera o v6_3 a partir do v6_2. Até agora os STEP do repositório não tinham gerador versionado; a partir daqui o modelo de layout é reproduzível.
- Escritos `tools/verify_concept.py` (integridade referencial, colisões AABB, folgas, CG) e `tools/validate_occ.py` (BRepCheck_Analyzer sólido a sólido). Resultado: 0 referências mortas, 0 ids duplicados, 41/41 sólidos válidos, 0 colisões entre componentes.
- Escrito `tools/make_layout_svg.py` e gerado `SAILSAFE_layout_v6_3.svg`: vista de cima e vista lateral com legenda numerada, para rever o arranjo sem abrir CAD.

#### Decisões técnicas
- Não gerar B-rep de raiz. Sem kernel CAD garantido (CadQuery/OCP não instala de forma fiável), o gerador clona a topologia de dois sólidos já válidos do próprio ficheiro — `calco_IP66_1` para caixas e `waterjet_dir` para cilindros — e aplica-lhes uma transformação afim por eixo. Como os moldes estão alinhados aos eixos, a transformação preserva a validade, desde que as *pcurves* sejam reescaladas com os fatores dos eixos locais de cada superfície (para o cilindro, u é ângulo e não escala; v é distância axial e escala).
- GPS no topo e a vante, ~70 mm do Raspberry Pi. O Pi 4 é uma fonte conhecida de ruído perto de 1,5 GHz; encostar o módulo GPS ao Pi degrada a receção. O suporte tira-o também do plano dos cabos de potência.
- BNO055 sobre coluna, ao centro em Y e a meio do comprimento, longe da eletrónica de potência. Como é magnetómetro, interessa afastá-lo dos condutores de corrente elevada e das baterias.
- ESC a z 104..134, 2 mm abaixo da longarina de ré. A primeira tentativa (z 116..146, encostado ao convés) atravessava a longarina — apanhado pelo verificador de colisões, não a olho.
- Componentes modelados como envelopes com folga, não como modelos de fabricante. O objetivo é decidir arranjo e confirmar que cabe, não desenhar suportes.
- Manter as LiPo 4S 5000 mAh nos cascos (155×48×35 já era realista) em vez de as passar para a caixa: baixam o CG e libertam a caixa para a eletrónica.

#### Problemas / limitações
- CG estimado em X = 468 mm, ou seja 58 % do comprimento a contar da proa, com massa total ~11,6 kg. Está deslocado para ré: motores, waterjets, ESCs e transom insert somam ~2,5 kg concentrados no último quarto. Provoca trim de popa; a correção natural é passar as LiPo 5000 mAh para vante nos cascos, que é a massa maior e a mais fácil de mover.
- O `caixa_IP66` do modelo é um tabuleiro aberto (paredes de 2,5 mm, sem tampa). As folgas verificadas são ao interior do tabuleiro; a altura livre real fica menor quando houver tampa e vedante.
- A `cobertura_ESC_*` continua a ser um bloco maciço no modelo, por isso o ESC aparece "dentro" dela em corte. É limitação da representação, não do arranjo.
- Sem cablagem, bucins, suportes de motor nem furação. O veio motor–waterjet é um cilindro reto: não há acoplamento nem chumaceira modelados, e é aí que o alinhamento real vai doer.
- Todas as dimensões dos componentes que ainda não existem (ESC, motores, GPS) são valores típicos de catálogo. Quando as peças chegarem, medir e voltar a correr o gerador.

#### Resultado do dia
- O modelo de conceito passou a responder à pergunta que interessa antes de comprar: cabe tudo, e onde. Sobram ~68 mm à ré do Pi e ~45 mm à proa dentro da caixa, com o pior aperto em +X no distribuidor de fusíveis (5,5 mm).
- Ficou uma cadeia reprodutível: gerar → verificar colisões e folgas → validar sólidos → desenhar. Um erro de arranjo (ESC contra a longarina) foi apanhado por script e não por inspeção visual.

#### Lições aprendidas
- Um modelo de layout com colisões verificadas por script vale mais do que um render bonito. As duas colisões deste dia não se viam na vista de cima.
- Quando não há a ferramenta certa, clonar geometria já válida e transformá-la é mais seguro do que escrever B-rep à mão: herda-se a topologia correta e só há que acertar coordenadas.
- Um valor "provisório" num modelo (a bateria de 120×60×30) sobrevive muito para lá do provisório e depois choca com o resto. Vale a pena pôr dimensões reais assim que se souberem.

#### Próximo passo
- Passar as LiPo 5000 mAh para vante nos cascos e voltar a correr o cálculo de CG, com objetivo de 45–50 % do comprimento.
- Interface `RealHeading` para o BNO055 (teste de rodar à mão, sem motores).
- Buffer circular de logging como exercício de AED.
- Exportar o STEP do Fusion e decidir a remoção do `SAILSAFE_concept_v6_1.step`.
- Kill-switch remoto (RC 2,4 GHz vs LoRa) e cadeia de corte — continua a bloquear qualquer ensaio na água.

### 2026-07-26 (sessão 2 — apresentação e correções cruzadas)

#### Trabalho realizado
- Análise estruturada de todo o material do projeto (STEP v6_3, arquitetura v1.11, layout SVG), com assistência de IA, e relatório de Fase 0: confirmado vs. estimado vs. em falta, contradições entre documentos, e lista priorizada de melhorias visuais.
- Primeira versão do site do projeto: visualizador 3D interativo (three.js) com o modelo reconstruído a partir do STEP, toggles por subsistema, ficha técnica por componente ao clicar, corte longitudinal, linha de água ao calado derivado e vista explodida. Conteúdo bilingue PT/EN. Versão de ficheiro único (`website/SAILSAFE.html`) que abre por duplo clique, e versão modular preparada para GitHub Pages.
- Esquema elétrico v1.11 cruzado com o site e com a arquitetura: detetadas e corrigidas três divergências no conteúdo publicado.
- Modelo `SAILSAFE_concept_v6_4.step` gerado com o motor de clonagem do `build_concept_v6_3.py`: 50 sólidos novos que decompõem os envelopes em geometria reconhecível — Raspberry Pi 4 (13 sólidos: GPIO, USB, RJ45, SoC), ESP32 (8), GPS (4), BNO055 (3), waterjet com admissão/grelha/estator/tubeira/bocal orientável (7 por lado) e servo do bocal (4 por lado). Duto do waterjet da v6_2 reescalado para X 735..793 para dar lugar ao detalhe a jusante.
- `verify_concept.py` sobre o v6_4: primeira passagem acusou 19 colisões do detalhe contra o duto original; anatomia reorganizada até zero colisões. Envelope preservado (815×350×252). Uma colisão era real: o conector CSI contra a RAM do Pi — RAM deslocada em Y como na placa verdadeira.

#### Decisões técnicas
- O site marca cada valor com a proveniência (validado / estimado / derivado / em aberto), mantendo o estatuto que os números têm na documentação — nenhum valor de desempenho é apresentado como medição.
- Divergências fechadas a favor do esquema elétrico, por ser o documento mais recente: bateria da eletrónica é 2S 2200 (não 3S); arquitetura de três circuitos independentes sem fusível principal de 100 A nem bus bars (40 A por casco + 10 A eletrónica, nenhum cabo de potência atravessa a ponte); manobra combina diferencial com bocal orientável por servo (SRV_E/SRV_D) — marcada "em aberto" porque o firmware ainda só tem os dois ESCs.
- Componentes detalhados gerados a partir das cotas dos desenhos mecânicos públicos, não de CAD de terceiros — evita problemas de licença no repositório.

#### Problemas / limitações
- O `verify_concept.py` rebenta no cálculo de folgas com o v6_4 (procura os nomes antigos `raspberry_pi_4` etc., agora decompostos em `rpi4_*`); a verificação de colisões corre completa antes disso.
- O firmware não tem saídas de servo; o esquema tem M3/M4. Divergência registada, por resolver no código.

#### Resultado do dia
- Projeto passou a ter apresentação: relatório de análise, site interativo e modelo com componentes reconhecíveis, tudo coerente com a documentação e com as divergências documentais identificadas e corrigidas.

#### Lições aprendidas
- Cruzar o esquema elétrico com o documento-mãe apanhou três divergências que nenhum dos documentos denunciava sozinho. A validação entre documentos vale tanto como a validação dentro de cada um.
- O verificador de colisões voltou a pagar-se: 19 sobreposições na primeira passagem do detalhe, uma delas um erro real de posicionamento (CSI vs. RAM).

#### Próximo passo
- Adaptar o cálculo de folgas do `verify_concept.py` aos nomes decompostos do v6_4.
- Acrescentar as saídas SRV_E/SRV_D ao firmware do ESP32 ou reverter o esquema, para eliminar a divergência.

### 2026-07-27

#### Trabalho realizado
- Site reescrito como viagem imersiva: panorâmica equirectangular como céu esférico 360º em que a câmara roda de verdade, cinco capítulos guiados pelo scroll (navegação → jatos → casco → praia → interior), arrasto livre para olhar à volta e marcadores ancorados às peças 3D que abrem a ficha técnica de cada componente.
- No capítulo do interior, a caixa IP66, escotilhas e coberturas desvanecem para expor a eletrónica — transição de cenário (mar → areia) por crossfade entre panorâmicas com movimento de câmara.
- Pipeline HDR: escrito leitor de Radiance RGBE de raiz (o imageio colapsava para 8 bits) com tone mapping ACES e exposição automática pela mediana. Convertida uma HDRI CC0 de praia (Poly Haven, 4096×2048) e geradas duas cenas da mesma imagem — dia e fim de tarde (−2 EV, tom quente) — eliminando a panorâmica anterior de 1024 px e a foto com marca de água de origem desconhecida.
- Jato dos waterjets refeito três vezes até ficar aceitável: partículas soltas → núcleo aditivo (parecia uma lanterna) → tubo de água opaco com transmissão/clearcoat/IOR 1,33, dobrado por frame ao longo de parábola balística, com salpicos a nascer no ponto de impacto na água.
- Controlo do palco iterado com feedback de utilização: sensibilidade final ~3× a inicial, zoom por roda removido (roubava o scroll da página), câmara fica onde o utilizador a deixa, botão de repor vista.
- Rotação base do céu calculada analiticamente (R = −az − 2πu, com a água da enseada a u≈0,475 → 2,705 rad) para o barco flutuar na água da fotografia e não sobre a areia.

#### Decisões técnicas
- Sem geração de imagens disponível, a qualidade do fundo fica limitada à resolução da fonte: 4096 nativos na versão GitHub Pages, 2560 embutidos no ficheiro único (3,9 MB). HDRI de 8/16K do Poly Haven ou panorâmica própria de telemóvel como caminho de melhoria.
- Água sem blending aditivo em nenhum elemento — água reflete e transmite, não emite.

#### Problemas / limitações
- O jato ainda é uma aproximação (tubo + salpicos); não há simulação de fluido nem espuma de impacto persistente.
- O ambiente de teste não tem WebGL: a validação visual continua a depender de abrir o ficheiro no browser real.

#### Resultado do dia
- Site com movimento legível (é o cenário que passa), fundo fotográfico ao nível da fonte, jatos com comportamento de água e controlo de câmara utilizável. Onze iterações de ficheiro único até à v11.

#### Lições aprendidas
- Movimento sem referência visual não se lê: o barco "andava" mas o fundo fixo anulava a perceção. Rodar o cenário resolveu o que aumentar a velocidade não resolvia.
- Blending aditivo é para luz, não para água. O mesmo efeito com material físico (transmissão + clearcoat) muda a leitura por completo.
- Em UX de scroll, qualquer elemento que capture a roda do rato compete com a navegação da página — interação de câmara deve ficar no arrasto.

#### Próximo passo
- Panorâmica própria (rio) para substituir a HDRI genérica; conversor pronto em `website/hdr2jpg.py`.
- Publicar no GitHub Pages com as panorâmicas de 4096 externas.
- Fase 2 do interior: cablagem gerada a partir da netlist do KiCad e transições de câmara por subsistema.

### 2026-07-27 (sessão 2 — wash dos jatos, fundo e preparação de publicação)

#### Trabalho realizado
- Wash dos waterjets refeito a partir de fotografia de referência de uma embarcação a jato real: em vez de "tubo de água", espuma branca arejada em três camadas — cadeia de sprites de espuma ao longo da parábola balística do jato, planos de wash junto à superfície com textura a rolar no sentido do escoamento, e partículas de salpico no ponto de impacto. Tudo com blending normal (regra mantida: água não emite luz).
- Fundo fotográfico abandonado em definitivo. Duas tentativas de manter a foto fixa alinhada com a câmara 3D (deslocamento de `backgroundPosition` com o tilt; projeção do horizonte 3D sobre o da foto) falharam pela mesma razão de fundo: uma fotografia é um ponto de vista fixo e a câmara do palco é livre — qualquer rotação lê-se como "a água mexeu-se", não como "eu mexi-me".
- Substituído por gradiente CSS uniforme, como na primeira versão do site. Sem paralaxe não há nada que traia o movimento da câmara. Após teste, o céu branco inicial foi suavizado para azul-cinza (#a9c3d6 → #b9c9cd) por encandear.
- Mantida uma panorâmica pequena (92 kB) apenas como environment map, para os reflexos na água e no casco não morrerem com a saída da fotografia.
- Criado workflow de deploy no GitHub Actions (`.github/workflows/deploy-site.yml`): publica a pasta `website/` no GitHub Pages e só dispara quando há alterações em `website/**`.
- Rebuild final do ficheiro único `SAILSAFE.html` (1,72 MB) e sincronização de todos os ficheiros para o repositório.

#### Decisões técnicas
- Fundo neutro em gradiente em vez de fotografia: menos espetacular parado, mas coerente em movimento — o realismo percebido depende mais da consistência do que da resolução do fundo.
- O environment map fica desacoplado do fundo visível: os reflexos continuam fotográficos com o céu em gradiente.

#### Problemas / limitações
- O wash continua a ser uma aproximação por sprites; sem simulação de fluido, a espuma não interage com a ondulação da água.
- O site nunca foi renderizado num telemóvel real — media queries e LOWQ estão validados apenas por inspeção de código.

#### Resultado do dia
- Palco visualmente estável: jatos com aspeto de wash real, fundo que não compete com o movimento da câmara, repositório pronto para commit, push e ativação do GitHub Pages.

#### Lições aprendidas
- Fotografia de fundo fixa é incompatível com câmara livre; ou o fundo é 360º (panorâmica esférica) ou é neutro. Meio-termo não existe.
- Vale a pena separar o papel visual de um asset (fundo) do papel de iluminação (envmap) — remover um não obriga a perder o outro.

#### Próximo passo
- `git add -A && git commit && git push`; ativar Pages (Settings → Pages → Source: GitHub Actions) e verificar o site publicado, sobretudo no telemóvel.

### 2026-07-28

(Sessão da noite de 28 para 29; os commits correspondentes ficam com data de 29.)

#### Trabalho realizado
- Fechada a arquitetura do kill-switch remoto, que estava em aberto desde a v1.10 (OPEN-008). Corte por relé na linha positiva de cada casco, a jusante do fusível e da loop key, comandado por um canal PWM de rádio que não atravessa o Raspberry Pi nem o ESP32.
- Verificado no modelo v6_4 que a abertura de acesso às baterias sobreviveu às revisões v6_3/v6_4 (0 cm³ de material na janela do convés nos dois cascos) e que nada obstrui a extração vertical além da própria escotilha.
- Medido em simulação o desequilíbrio de trabalho entre cascos em quatro missões: 0,0 % em linha reta, −1,6 % em ziguezague, +8,9 % na missão de demonstração e +13,6 % num quadrado com viragens todas do mesmo lado.
- Calculada a autonomia comparada das baterias em função do tempo a andar, e reatribuídos os quatro canais do ADS1015.
- Confirmada fisicamente a bateria da eletrónica como LiPo 3S 2200 mAh.
- Corrigidos os três sítios do site publicado que indicavam 2S 2200 (`website/assets/js/data.js` ×2 e `i18n.js`).
- Produzido `docs/SAILSAFE_Architecture_v1_12.docx` (nova secção 21, histórico e tabelas de decisões e BOM actualizados) e revista a especificação `hardware/electrical/SAILSAFE_sense_v1_11_1.md` para a revisão 2.
- Levantada e orçamentada a lista de compras; escolhido o caminho de menor custo para o rádio.

#### Decisões técnicas
- O corte remoto atua no POSITIVO, nunca no negativo. O negativo de cada casco é a referência de massa e o seu único caminho até à massa da eletrónica é o fio preto da ficha servo do ESC; cortá-lo obrigaria a corrente de retorno a passar por um fio dimensionado para miliamperes.
- Hierarquia de proteção fixada em fusível (40–50 A) < relé (60–70 A) < cabo (6 mm²). O fusível tem de ser o elo mais fraco por ser o único componente desenhado para falhar de forma controlada. Descartada a hipótese de dimensionar o fusível também a 60–70 A por simetria com o relé: nesse caso deixaria de proteger o ESC de 40 A, que arderia sem o fusível chegar a atuar.
- Bobinas dos relés alimentadas pela bateria do próprio casco, a montante dos contactos: alimentá-las pela bateria da eletrónica custaria ~35 % da autonomia desta (1,9 h → 1,3 h), contra 4–6 % por missão quando saem do casco.
- Um módulo RC-switch por casco, não um partilhado: um só módulo obrigaria a corrente das bobinas a atravessar a ponte pela massa da eletrónica e criaria um ponto único de falha a comandar os dois cascos. Um único canal do recetor comanda ambos.
- O caminho do kill não passa por software do projeto. O PWM do ESP32 é gerado pelo periférico LEDC, em hardware: se o firmware encravar sem reiniciar, o sinal mantém-se com o último valor e o failsafe de software nunca chega a correr.
- Loop keys XT90-S mantidas e não substituídas pelo corte remoto. Respondem a perguntas diferentes: a chave garante que é seguro pôr as mãos junto aos jatos, o rádio garante que o barco pára à distância. Descartada a ideia de as accionar por cordel — o XT90 tem vários quilos de retenção e não é um cordão de emergência; a extração das baterias faz-se pela escotilha.
- Corte apenas de um polo: cortar um já isola a bateria por completo, e cortar o segundo acrescentaria um contacto a mais para arcar ou corroer sem ganho de segurança.
- Sense reatribuído a três tensões (dois cascos e eletrónica) e uma corrente. Um divisor custa cêntimos e um sensor de corrente custa euros, logo o recurso escasso é o canal e não o componente.
- Divisores passam a 5k/1k, aproveitando resistores já disponíveis. Condensador de filtro sobe para 2,2 µF porque a impedância de fonte desceu de 1,80 kΩ para 833 Ω.
- A bateria da eletrónica passa a gatilho de regresso, e não apenas a mostrador.

#### Problemas / limitações
- Com 5k/1k, o limite de saturação no FSR por omissão sobe para 12,29 V — ainda abaixo de uma 3S carregada. A troca de divisor não dispensa a configuração do PGA para ±4,096 V.
- **Revertida a decisão de 07-26.** Nessa sessão a divergência sobre a bateria da eletrónica foi fechada a favor do esquema elétrico (2S 2200), por ser o documento mais recente. Estava errado: a bateria física é 3S 2200, e as secções 5.2 e 17.6 do documento de arquitetura, mais antigas, é que estavam certas. Critério corrigido para o futuro: perante documentos em conflito sobre uma peça física, verifica-se a peça e não a data do documento.
- O esquema elétrico v1.11 indica 2S 2200 mAh para a eletrónica quando a bateria real é 3S 2200 mAh. As secções 5.2 e 17.6 do documento de arquitetura já indicavam 3S, portanto o erro está no esquema. Correção pendente no KiCad.
- Continua sem sobrar canal para monitorizar o rail de 5 V, do qual a saída do ACS758 é ratiométrica.
- O casco direito fica sem medição de corrente até haver segundo ADS1015.
- Um jato obstruído no casco não instrumentado não é detetado diretamente; só indiretamente pela queda de tensão.
- Orçamento por fechar. Apenas o recetor ELRS ER6 tem preço confirmado (29,90 €, distribuidor europeu); as restantes rubricas assentam em ordens de grandeza e carecem de cotação antes de encomendar.
- Nada disto está verificado em hardware: continuam em falta ESCs, motores, GPS, relés e rádio.

#### Resultado do dia
- A última decisão estrutural em aberto desde a v1.10 ficou fechada, e com ela o caminho para ensaios na água sem corda deixa de estar bloqueado por indefinição de arquitetura — passa a estar bloqueado apenas por compras.
- Identificada uma inversão de prioridades que estava errada desde o início: a bateria pequena, e não as de propulsão, é o recurso crítico do sistema.

#### Lições aprendidas
- Duas baterias não se comparam pela capacidade mas pelo relógio a que se gastam. Uma consome-se com o tempo, a outra com a distância, e por isso a mais pequena pode ser a que limita a missão.
- Em cadeias de proteção, cada componente é dimensionado por um critério diferente e em sentidos opostos: o fusível pelo mínimo que protege, o relé e o cabo pelo máximo que suportam. Aplicar o mesmo número a todos anula a proteção.
- Segurança encaminhada através de um sistema que pode falhar não é segurança. O corte de emergência tem de ser independente daquilo de que desconfia.
- Peças que parecem alternativas podem responder a perguntas diferentes. A loop key e o corte remoto não competem: uma protege as mãos, a outra protege o barco à distância.
- Documentos que se contradizem entre si custam mais a descobrir do que um erro isolado. Convém confrontar o esquema com o documento-mãe sempre que se toca num valor.

#### Próximo passo
- Confirmar na ficha do ESC escolhido o comportamento ao perder sinal (OPEN-010), porque determina se um corte ao nível do sinal seria sequer admissível.
- Decidir o sistema de rádio (OPEN-011) e encomendar.
- Corrigir o esquema elétrico no KiCad: 3S 2200 mAh, três divisores 5k/1k, condensadores de 2,2 µF, nota do PGA junto de U4.
- Interface `RealHeading` para o BNO055, ainda por fazer.
- Buffer circular de logging como exercício de AED.
- Modo manual com comando de consola ligado ao Raspberry Pi, como forma de exercitar o código e pilotar em ensaios próximos sem depender do rádio.

### 2026-07-29

#### Trabalho realizado
- Escrito `control/real_heading.py`: leitor de rumo real do BNO055 com a mesma interface `read()` do `SimulatedHeading`, mais o tratamento de tudo o que a fonte simulada nunca teve de tratar (calibração NDOF, ausência de solução de fusão, I2C em baixo, offset de montagem, declinação magnética).
- Escrito `tools/heading_bench.py`: ensaio de "rodar à mão". Não abre a série nem fala com o ESP32; calcula e imprime os L/R que o mixer daria, sem os enviar. Tem modo `--fake` para exercitar o ecrã sem hardware.
- Escritos 13 testes em `tests/test_real_heading.py`, todos com driver falso e sem hardware. Os 18 testes anteriores continuam a passar.
- Arquivadas 10 versões antigas de CAD em `hardware/mechanical/archive/`, com README a explicar o que está lá e o que deliberadamente não está.
- Corrigido `tools/README.md`, que ainda dava o v6_3 como modelo corrente e não listava o `build_concept_v6_4.py`.

#### Decisões técnicas
- **O `RealHeading` levanta exceção em vez de devolver um número.** Um sensor descalibrado não dá erro: dá um valor plausível e errado, que é pior do que a ausência de valor, porque a ausência obriga a decidir e o valor errado não. `HeadingUnavailable` força o chamador ao estado seguro, como já acontece com a perda de série.
- Calibração como condição de segurança e não como mostrador: exige-se `sys >= 3` **e** `mag >= 3`. O `sys` sozinho não basta e há um teste dedicado a isso. Com o I2C em baixo, `calibration()` devolve `(0,0,0,0)` — falha para o lado conservador.
- Tolerância `max_stale_s = 0,5 s`: perante uma leitura falhada devolve a última boa se for mais nova do que isso, e levanta se não for. A 5 Hz uma leitura perdida é normal e desarmar por causa dela dava um barco inutilizável; ignorar falhas dava navegação às cegas. A janela resolve as duas coisas com um só parâmetro.
- Saída em (−180, 180], a convenção do `SimulatedHeading`, e não a de bússola. Como o `heading_error()` normaliza a diferença, a convenção é indiferente ao controlador, e assim o `RealHeading` é mesmo um *drop-in*. O ecrã da bancada mostra `% 360` só para comparação com uma bússola.
- Driver injetado por parâmetro, com o `import adafruit_bno055` dentro do `create_bno055()`: o módulo importa-se e testa-se num PC sem `adafruit-blinka`.
- **O `main.py` não foi tocado, de propósito.** Enquanto a posição vier do `SimulatedBoat`, misturar rumo real com posição simulada dá uma malha incoerente: o barco sintético avança segundo o rumo *dele*, não segundo o do sensor, e as duas coisas divergem à primeira iteração. O `RealHeading` só entra no `main.py` quando houver GPS.
- Ordem de trabalhos revista para o hardware: loop key primeiro, depois um motor em bancada, depois a segunda bateria, e só então o kill-switch remoto. O ESC só chega domingo.
- Fusível de 30 A dado por suficiente para a bancada: com o tecto de 30 % do ESP32 a corrente fica muito abaixo, e 30 A à frente de um ESC de 40 A queima primeiro que o ESC, que é o que se quer num ensaio. Os 40–50 A da hierarquia da v1.12 passam a ser requisito para potência plena na água, não para bancada.

#### Problemas / limitações
- **O `verify_concept.py` não corre no modelo corrente.** Rebenta com `KeyError: 'raspberry_pi_4'` no v6_4, porque o v6_4 decompôs os módulos em sub-peças (42 → 88 sólidos): `raspberry_pi_4` passou a 13 `rpi4_*`, `esp32_devkit` a 8 `esp32_*`, e o mesmo para BNO055 e GPS. Dos 11 nomes da lista `INSIDE`, 7 existem no v6_4 e 11 existiam no v6_3. Consequência: as verificações de *bounding box* e de colisões correram, mas **as folgas ao interior da caixa IP66 e a estimativa de CG nunca correram no v6_4**. O dicionário `MASS` tem o mesmo problema, portanto o CG estaria incompleto mesmo sem o crash.
- Corrigir o KiCad ficou bloqueado: o projeto está em `Documents\Autonomus_boat_catamara\`, fora do repositório, e o repo só tem um netlist de 22-07 e um PNG. A fonte do esquema não está versionada, logo qualquer correção não fica registada. Acrescentar os condensadores de 2,2 µF exige mexer em símbolos e fios e tem de ser feito no Eeschema, não por script.
- Declinação magnética ainda por confirmar. Está a −2,1° como ordem de grandeza para Lisboa, não como valor verificado na calculadora da NOAA/NCEI.
- O `RealHeading` nunca viu um BNO055. Está testado contra um driver falso, o que valida a política e não a leitura.

#### Resultado do dia
- A navegação passa a ter uma fonte de rumo real pronta a ligar, com o comportamento de falha definido antes de haver falhas para observar.
- O `hardware/mechanical/` deixou de ter 14 ficheiros STEP onde 4 interessam.

#### Lições aprendidas
- Ao arquivar versões, o número na versão não diz se é lixo. O `v6_2` parecia velho e é o `SRC` por omissão dos dois scripts de build; o `v6_3` parecia superado e é a geometria de que foi feito o `.glb` do site publicado. Arquivá-los partia a reconstrução do modelo e a proveniência do site. **O critério é quem depende do ficheiro, não a data nem o número.**
- Um script de verificação que rebenta é melhor que um que devolve resultados sobre metade das peças em silêncio — mas só se alguém o correr. Este esteve uma semana sem correr no modelo que verifica.
- Detalhar um modelo CAD tem custo escondido: decompor peças em sub-peças invalida por nome tudo o que dependia dos nomes anteriores.
- Um sensor que falha ruidosamente é mais fácil de programar do que um que mente. A parte difícil do `RealHeading` não foi ler o I2C; foi decidir o que fazer quando a leitura existe e não presta.

#### Próximo passo
- Comprar a loop key. Confirmar na ficha do jato se pode rodar a seco (chumaceira/vedante lubrificados pela água) antes de o pôr a girar sem água.
- Domingo, com o ESC: um motor em bancada, ≤30 %, amarrado, com o fusível de 30 A em série.
- Corrigir a lista `INSIDE` e o dicionário `MASS` do `verify_concept.py` para os nomes do v6_4, e voltar a correr as folgas e o CG.
- Copiar o projeto KiCad para `hardware/electrical/kicad/` e commitar, antes de lhe mexer.
- Correr o `heading_bench.py` no Pi com o BNO055, e calibrar já com o barco montado — o ferro e as correntes do barco distorcem o campo, e uma calibração feita com a placa na mão não vale para o barco montado.

### 2026-07-30

#### Trabalho realizado
- `verify_concept.py` a correr outra vez no modelo corrente. A lista `INSIDE` e o dicionário `MASS`, ambos por nome de sólido, foram substituídos por uma tabela `MODULES` que mapeia módulo → sólidos → massa. A bounding box do módulo é a união das sub-peças e a massa aplica-se no centroide dessa união.
- Acrescentado um bloco de integridade que corre antes das folgas e do CG e reporta as três direções de erro: sólidos sem módulo (órfãos), módulos cujos sólidos não existem no STEP (ausentes) e sólidos declarados em mais de um módulo (duplos). No v6_4 dá `87/87 mapeados, sem órfãos nem duplicados`.
- **Folgas ao interior da caixa IP66 correram pela primeira vez no v6_4: os 11 módulos cabem todos.** Quatro estão a menos de 6 mm de uma parede — `gps_modulo` +Y 3,0 mm, `bateria_pi_2200` −X 3,0 mm, `distribuidor_fusiveis` +X 5,5 mm e `ads1015` +X 5,5 mm.
- **CG recalculado no v6_4:** massa 11,63 kg, X = 469 mm (58,6 % do casco a contar da proa), Y = +0,7 mm, Z = 103 mm.
- Servos do bocal orientável ganharam massa na tabela (0,012 kg por lado). Estavam no modelo desde o v6_4 e não estavam em massa nenhuma.
- `tools/README.md` documenta o raciocínio por módulo e o bloco de integridade.

#### Decisões técnicas
- **A unidade de análise passa a ser o módulo e não o sólido.** A pergunta que as folgas respondem é "o Pi cabe na caixa?", não "o conector CSI cabe na caixa?". Com o módulo como unidade, detalhar mais o CAD deixa de invalidar o verificador: acrescentam-se sólidos à lista do módulo e o resultado físico não muda.
- **Massa do waterjet distribuída pela união das sub-peças em vez de ficar no duto.** Os 0,35 kg por lado são do conjunto; deixá-los no `waterjet_dir` (X 735..793) punha o centroide a montante do jato real, que se estende até X 815.
- Comprimento para a percentagem de CG passou a ser derivado da bounding box dos cascos em vez de `800` fixo no código. O envelope estende-se até 815 por causa do bocal, e a percentagem tem de ser do casco.
- O bloco de integridade imprime sempre, mesmo quando está tudo bem. Um verificador que só fala quando falha não distingue "verificado e correto" de "não corri".

#### Problemas / limitações
- A massa dos servos é de catálogo para a classe SG90 (o corpo modelado é 23 × 12 × 18). Se o bocal exigir engrenagem metálica — provável, contra o impulso do jato — o número triplica. Fica anotado no próprio ficheiro.
- Continua tudo estimado: nenhuma das 43 massas foi a uma balança. O CG e o calado mantêm o estatuto de "estimado".
- As folgas verificam envelopes, não instalação: 3 mm de folga no GPS não deixam espaço para ficha, cabo nem dedo. Cabe no desenho e pode não caber na montagem.

#### Resultado do dia
- A verificação que estava parada há uma semana voltou a correr, e o modo de falha que a tornou inútil — dar resultados sobre metade das peças em silêncio — passou a ser impossível sem aviso no ecrã.
- O CG do v6_4 (11,63 kg, X 469, Z 103) bate com o que tinha sido estimado no v6_2 (~11,6 kg, X 468, z_G ≈ 107). Detalhar o modelo não mexeu na distribuição de massa, que era a dúvida que justificava voltar a correr.

#### Lições aprendidas
- Um valor que confirma o anterior não é trabalho perdido: antes de hoje, "o CG é 468 mm" e "o CG não é verificado desde o v6_2" eram indistinguíveis. Reproduzir o número no modelo corrente é o que transforma um valor herdado em valor válido.
- `dict.get(chave, 0)` é conveniente para ler e perigoso para verificar. Foi o `.get(k, 0.0)` do `MASS`, e não o `KeyError` do `INSIDE`, o erro mais grave dos dois: o `KeyError` gritou, o `.get` teria dado um CG errado com ar de certo.
- A folga apertada aparece onde não se procura. Os quatro módulos a menos de 6 mm da parede não são os grandes — são o GPS, o ADS1015 e o distribuidor, precisamente as peças que "obviamente cabem".

#### Próximo passo
- Rever a implantação dentro da caixa para dar folga de montagem ao GPS (+Y 3 mm) e à bateria da eletrónica (−X 3 mm), contando com fichas e cabos e não só com o envelope.
- Copiar o projeto KiCad para `hardware/electrical/kicad/` e commitar antes de lhe mexer.
- Confirmar a declinação magnética na calculadora da NOAA para as coordenadas do ensaio. O WMM2025 dá ≈ −0,9° para Lisboa, e não os −2,1° que estão no `real_heading.py` como ordem de grandeza; a ~1° a declinação é ruído comparada com o erro de calibração do magnetómetro.
- Bancada adiada por decisão: sem multímetro fiável não há verificação de continuidade, e soldar o BNO055 sem forma de confirmar que não há curto não se justifica. Solda, loop key, ESC, motor e multímetro passam a um único pacote, quando o ESC chegar.
- Confirmar se o recetor ELRS escolhido precisa de emissora que ainda não existe — os 29,90 € do ER6 são metade da cadeia.

### 2026-07-30 (sessão 2 — revisão da cadeia de segurança)

#### Trabalho realizado
- Revisão linha a linha dos três ficheiros que decidem se os motores param: `main.py`, `communication/serial_link.py` e `esp32/esp32_boat_.ino` (475 linhas). Quatro problemas encontrados, um deles corrigido hoje.
- **Corrigido: o modo NAV podia comandar motores reais a partir do barco sintético.** Entrar em NAV *exigia* ligação série, e o `nav_step()` enviava ao ESP32 os L/R calculados a partir da posição do `SimulatedBoat`. Com motores ligados, carregar em `n` punha hélices reais a executar a missão de um barco que só existe em memória.
- As fontes passam a declarar proveniência (`SYNTHETIC`): `True` no `SimulatedBoat` e no `SimulatedHeading`, `False` no `RealHeading`. O `nav_guard()` do `main.py` decide o modo a partir disso e das opções da linha de comandos, uma vez no arranque, e imprime a decisão.
- Três modos: sem opções o NAV **recusa** com fontes sintéticas; `--sim` corre a missão e imprime os comandos **sem os enviar** (só heartbeat 0/0); `--sim-motores` comanda mesmo os motores, com aviso, para bancada com o barco preso.
- O NAV em `--sim` deixou de exigir ESP32 — uma simulação sem propulsão não precisa de hardware nenhum. A perda de série continua a desarmar em todos os modos com propulsão em jogo.
- 9 testes novos no `test_nav_mode.py` (8 → 17; 31 → 40 no total).

#### Decisões técnicas
- **A proveniência é atributo da fonte, não parâmetro do chamador.** Se fosse uma opção passada ao `nav_guard()`, seria mais uma coisa para alguém se lembrar de pôr certa; como atributo de classe, o `SimulatedBoat` traz consigo a informação de que é sintético para onde quer que vá.
- **`is_synthetic()` devolve `True` por omissão.** Uma fonte que não se declara é tratada como sintética e o NAV recusa. É a mesma política do `RealHeading`: perante dúvida, não dar número. O inverso — assumir real — faria com que esquecer o atributo numa fonte nova destrancasse os motores em silêncio.
- **`--sim` não envia propulsão, segue o padrão do `tools/heading_bench.py`:** calcula, imprime, não envia. Já existia precedente no projeto para "exercitar a lógica sem atuar", e não valia a pena inventar um segundo padrão para a mesma ideia.
- `--sim-motores` mantido em vez de proibido: com o barco preso e fora de água, correr uma missão sintética contra os ESCs é um ensaio legítimo. O que não é legítimo é isso acontecer sem ninguém ter pedido.
- A guarda decide-se no arranque e não quando se carrega em `n`: as fontes não mudam durante a execução, e é preferível saber o que a sessão pode fazer antes de começar do que descobri-lo ao tentar.

#### Problemas / limitações
- **Por corrigir: o ESP32 não tem re-arme.** Depois do failsafe disparar, qualquer comando válido volta a pôr os motores a girar (`failsafeActive = false` no `processCommand`). A regra "o regresso da ligação nunca arma sozinho" existe no `main.py` e não existe na camada que segura os ESCs. É o mesmo raciocínio do kill-switch aplicado ao contrário: a autoridade está onde a regra não está.
- **Por corrigir: o STOP é um único `write()` best-effort.** `link.stop_motors()` devolve `True`/`False` e ninguém lê o retorno; não há repetição nem confirmação. Salva-o o failsafe do ESP32 1 s depois, mas então o STOP primário é o timeout e não o comando.
- **Por corrigir: sem terminal não há controlo nenhum.** `KeyReader.enabled = sys.stdin.isatty()`; debaixo de systemd ou `nohup` — que é como isto vai correr no barco — não há ARM, STOP nem DISARM.
- Menores: `SAFE_MAX` (Pi) e `PERCENT_MAX_SAFE` (ESP32) são o mesmo número em dois sítios; `DEFAULT_PORT` fixo em `/dev/ttyUSB0` não é estável com o GPS também em USB; `String` no `processCommand` fragmenta a heap ao fim de horas; `delay(20)` bloqueia o loop.
- Nenhum destes quatro foi observado em hardware. A revisão é de leitura, não de ensaio.

#### Resultado do dia
- O erro que podia partir hardware no primeiro ensaio de bancada com motores deixou de ser possível por omissão, e passou a exigir uma opção com nome que diz o que faz.
- A cadeia de segurança está lida e os três problemas que ficam estão escritos com o mecanismo, não só com o sintoma.

#### Lições aprendidas
- Uma regra escrita no comentário não é uma regra. O `real_heading.py` já dizia que misturar rumo real com posição simulada dá uma malha incoerente, e o raciocínio estava certo — mas ficou no docstring, e o código continuava a deixar fazê-lo. A diferença entre saber e proteger é uma linha de `if`.
- Em sistemas em camadas, a pergunta útil não é "a regra existe?" mas "a regra existe na camada que tem a autoridade?". O Pi recusa armar sozinho; quem manda nos ESCs é o ESP32, e esse aceita qualquer coisa que apareça na porta.
- Valores por omissão são decisões de segurança. `getattr(s, "SYNTHETIC", True)` e `getattr(s, "SYNTHETIC", False)` diferem numa palavra e em tudo o resto: um faz com que esquecer o atributo trave os motores, o outro faz com que os liberte.

#### Próximo passo
- Latch de re-arme no ESP32, antes de ligar motores a sério.
- STOP repetido até confirmação, e caminho de controlo que não dependa de terminal interativo.
- Unificar o tecto de 30% num sítio só e passar a porta série para um caminho `by-id`.

### 2026-07-30 (sessão 3 — trava de propulsão no ESP32)

#### Trabalho realizado
- **Corrigido o segundo dos quatro problemas: o ESP32 já não reinicia os motores sozinho.** O failsafe deixou de se limitar a parar e passa a **travar** a propulsão. A trava só abre com um comando de paragem explícito (`L: 0 R: 0`). Nenhum caminho leva de "parado por falha" a "a andar" sem passar por zero.
- O sistema passa também a **arrancar travado**, e o watchdog nasce expirado (`lastCommandMs = now - TIMEOUT - 1`). Antes, com `millis()` a começar em zero e `lastCommandTime` a zero, o firmware passava o primeiro segundo a acreditar num comando que nunca chegou.
- A lógica de segurança saiu do `.ino` para `software/esp32/motor_safety.h`, sem dependências do Arduino: tecto de 30 %, parsing do comando, failsafe por timeout e trava. O `.ino` ficou com o hardware — série, pinos, PWM.
- Escritos 13 testes em `software/esp32/tests/test_motor_safety.cpp` (182 verificações) que correm num PC com `g++`, sem ESP32. **É a primeira vez que o firmware tem testes.**
- `main.py` manda um `stop_motors()` ao entrar em ARMED e em NAV, que é o que abre a trava. Armar passa a ser o gesto humano que destranca a propulsão.
- Parsing endurecido: `toInt()` da Arduino devolvia 0 perante lixo, o que era seguro mas mudo. Agora uma linha sem dígitos é recusada como malformada e dá mensagem própria. Saiu também o `String` do caminho crítico, que fragmentava a heap.

#### Decisões técnicas
- **A trava abre com o comando de paragem, não com um comando novo de re-arme.** Não obriga a mexer no protocolo, e o Pi já manda `0/0` como heartbeat em ARMED. É o mesmo princípio dos ESCs de aeromodelismo: o acelerador tem de voltar ao mínimo antes de rearmar. Um protocolo com menos verbos é um protocolo com menos maneiras de errar.
- **Um comando travado não alimenta o watchdog.** Se um comando que não produz propulsão refrescasse o `lastCommandMs`, um Pi avariado a debitar 25 % mantinha o failsafe eternamente satisfeito sem nunca mover nada — e no instante em que a trava abrisse, arrancava. O watchdog vigia propulsão; só comandos que produzem propulsão o alimentam. Tem teste próprio.
- **A lógica separada do hardware não é arrumação, é testabilidade.** Enquanto viveu dentro do `.ino`, a única forma de a verificar era gravar o ESP32 e ligar motores — ou seja, testar o failsafe com hélices a girar. É a mesma razão pela qual o `RealHeading` recebe o driver por parâmetro.
- Mantido o `delay(20)` e o resto da estrutura do `.ino`. A refactorização era para separar a decisão da atuação, não para reescrever o que já funcionava.

#### Problemas / limitações
- **Os testes validam política, não hardware.** Que o PWM chegue mesmo aos ESCs só se verifica com osciloscópio ou com um motor na bancada. O que está provado é o que o firmware *decide*, não o que o pino *faz*.
- O firmware novo nunca foi gravado num ESP32. Compila com `g++` na parte que não depende do Arduino; o `.ino` completo não foi compilado com o toolchain do ESP32.
- Ficam dois dos quatro problemas da revisão: o STOP continua a ser um único `write()` best-effort, e sem terminal interativo não há ARM, STOP nem DISARM.
- `SAFE_MAX` (Pi) e `PERCENT_MAX_SAFE` (ESP32) continuam a ser o mesmo número em dois sítios.

#### Resultado do dia
- O firmware que segura os ESCs passou a ter a mesma regra que o Pi já tinha — "o regresso da ligação nunca arma sozinho" — mas agora na camada que tem a autoridade.
- 40 testes em Python e 13 em C++. O `.ino` deixou de ser a única parte do projeto sem forma de ser verificada.

#### Lições aprendidas
- Parar não é o mesmo que ficar parado. Um failsafe que só corta é reversível por acidente; para não o ser tem de deixar o sistema num estado que exija uma ação deliberada para sair. A diferença entre `stopMotors()` e `locked = true` é a diferença entre um travão e um travão de mão.
- Código difícil de testar não é um problema de disciplina, é um problema de desenho. A lógica não tinha testes porque estava presa ao hardware; assim que se separou, os testes escreveram-se em meia hora.
- Um valor por omissão silencioso esconde-se bem: o `toInt()` a devolver 0 falhava para o lado seguro, e por isso ninguém repara que está a falhar. Seguro e mudo ainda é mudo.

#### Próximo passo
- STOP repetido até confirmação e caminho de controlo sem terminal interativo — os dois que faltam da revisão.
- Unificar o tecto de 30 % num sítio só; porta série por `by-id`.
- Compilar o `.ino` com o toolchain do ESP32 antes de gravar.

### 2026-07-30 (sessão 4 — leitura crítica do código de segurança)

#### Trabalho realizado
- Passagem de leitura sobre quatro ficheiros do caminho de segurança, sem alterar código: `control/mixer.py`, `control/heading.py`, `esp32/motor_safety.h` e `esp32/tests/test_motor_safety.cpp`.
- Confirmada linha a linha a ordem das verificações do `handleLine()`: limites primeiro, depois o comando de paragem que abre a trava, depois a trava, e só no fim a obediência. A ordem é o desenho de segurança e não uma sequência arbitrária.
- Reconstruída e verificada a aritmética sem sinal do `lastCommandMs`: a volta ao contador acontece duas vezes, na subtração que se guarda e na que se verifica, e cancela-se. O valor intermédio é grande e nunca é lido por ninguém — a variável só aparece dentro de uma diferença.

#### Decisões técnicas
- **Um defeito real e inatingível documenta-se, não se corrige.** A aritmética do `millis()` deixa de dar a diferença certa ao fim de 49 dias de alimentação contínua. Com 1,9 h de autonomia da bateria da eletrónica, são cerca de 600 vezes mais do que o alcançável. Acrescentar código para o tratar poria instruções novas — logo, defeitos possíveis novos — no caminho crítico do failsafe, para resolver uma situação que não ocorre. Fica registado o limite e o código fica como está.
- Mantida a separação entre o que os testes provam e o que não provam. Os 182 verificações do `test_motor_safety.cpp` validam a **política** — que decisão o firmware toma perante cada comando e perante o silêncio. Não dizem nada sobre o sinal chegar ao pino, o ESC entender o sinal ou o motor rodar. A frase "está testado" não deve ser lida como mais do que isto na bancada de domingo.
- Registada a razão de desenho de duas escolhas que não são óbvias na leitura: o `parseValue()` recebe `long *out` porque tem de devolver duas informações independentes — se conseguiu ler e o que leu — e é isso que distingue um comando ilegível de um pedido legítimo de paragem; e o `tick()` recebe o instante por parâmetro em vez de chamar o `millis()`, que é o que torna possível testar um timeout de 1 s e a volta dos 49 dias sem esperar nem 1 s nem 49 dias.

#### Problemas / limitações
- Leitura não é ensaio. Nenhuma das conclusões desta sessão foi confirmada em hardware.
- Os dois defeitos por corrigir da revisão anterior continuam por corrigir: o STOP é um único `write()` sem confirmação nem repetição, e sem terminal interativo não há ARM, STOP nem DISARM.
- O `.ino` completo continua sem ter sido compilado com o toolchain do ESP32; só a parte independente do Arduino compila com `g++`.

#### Resultado do dia
- A cadeia de segurança está lida de ponta a ponta, com as razões de desenho de cada verificação escritas em vez de implícitas.
- O limite dos 49 dias passou de propriedade desconhecida a limitação conhecida, quantificada e deliberadamente não corrigida.

#### Lições aprendidas
- Ler os testes é a via mais rápida para saber o que um módulo promete. O ficheiro diz *como*; os nomes dos testes dizem *o quê*, e lidos em sequência são a lista de garantias.
- O que entra por parâmetro pode ser fingido no ensaio; o que a função vai buscar sozinha, não. Vale para o relógio do `tick()` e para o driver do `RealHeading`, e é o critério que decide se um módulo é testável antes de existir hardware.
- Um valor intermédio absurdo não é necessariamente um erro. O `lastCommandMs` fica com um número enorme no arranque e está certo, porque nunca é lido isolado — só como extremo de uma diferença.

#### Próximo passo
- Corrigir os dois defeitos que faltam da revisão da cadeia de segurança.
- Compilar o `.ino` com o toolchain do ESP32 antes de gravar.

### 2026-07-31 a 2026-08-03 (site — registo em atraso)

Quatro dias sem entrada no log. O trabalho foi todo no palco 3D do site e está
descrito ao pormenor na mensagem do commit `a71007a`, que fica a valer como
registo: desempenho (ondulação da água iterada só dentro do disco afetado e
normal obtida da derivada analítica em vez de `computeVertexNormals()` sobre
24 200 triângulos por frame, ~18× menos CPU; renderers WebGL pausados fora do
ecrã; duas panorâmicas de 4,26 MB que eram transferidas e enviadas para a GPU
sem nunca aparecerem), enquadramento (barco ao centro, câmara 20% mais
afastada) e contraste (corpo de 2,0:1 para 6,1–12:1, títulos para 7,9–15,6:1).

Fica a nota de processo: nenhum destes números estava escrito em lado nenhum
até hoje, e a razão por que se mediram — o palco no telemóvel ficava ilegível
e a arrastar — não está escrita em sítio nenhum. O log serve para isso e
esteve quatro dias parado.

### 2026-08-04 (sessão 1 — STOP confirmado e controlo sem terminal)

Fecham-se os dois defeitos que restavam da revisão da cadeia de segurança de
07-30. Sessão sem hardware nenhum à frente: o barco só volta a estar acessível
quinta-feira à tarde, e ambos os defeitos são de política, testáveis num PC.

#### Trabalho realizado
- **O STOP deixou de ser um `write()` best-effort.** O `stop_motors()` repete
  até o ESP32 confirmar e devolve um `StopResult` com o que foi enviado, o que
  foi confirmado, quantas tentativas e as linhas lidas pelo caminho. A
  confirmação já existia no protocolo sem estar a ser usada: perante
  `L: 0 R: 0` o firmware responde sempre `Parado. Propulsao DESTRAVADA`
  (`CMD_IDLE`), e é o único comando com essa resposta.
- **O buffer é drenado antes de enviar o STOP.** Sem isto a confirmação era
  falsa: em ARMED o Pi manda 0/0 a 5 Hz e o ESP32 responde a cada um, portanto
  há sempre acks por ler, e um STOP que nunca chegasse ao ESP32 seria
  "confirmado" pelo eco de um comando anterior — precisamente o modo de falha
  que a confirmação existe para apanhar. Tem teste próprio.
- **ARM e NAV passam a exigir prova de que a trava abriu.** Já mandavam
  `stop_motors()` para a destrancar; agora leem o resultado, e sem confirmação
  o sistema fica DISARMED com o motivo escrito.
- **`commands.py` novo: três caminhos de comando, nenhum deles o terminal.**
  `KeyReader` (tty, como antes), `FifoControl` (`echo s > /tmp/sailsafe.ctl`) e
  `SignalStop` (SIGUSR1 → STOP). O `CommandBus` junta-os, consulta-os por
  ordem de prioridade e imprime no arranque o PID e os caminhos que estão mesmo
  disponíveis.
- 44 testes novos: 20 em `tests/test_stop_confirmado.py` e 24 em
  `tests/test_commands.py`. **Total: 84 testes em Python e 182 verificações em
  C++, nenhum a precisar de hardware.**
- Ensaio ponta a ponta na configuração do defeito: `main.py --sim` com
  `stdin` em `/dev/null`, NAV comandado pelo FIFO, STOP entregue por
  `kill -USR1`, saída pelo FIFO. Funcionou e não deu um único alarme falso.
- README atualizado com os três caminhos de comando e as duas garantias novas.
- **`software/esp32/tools/syntax_check.sh`: o `.ino` passa a ser compilado por
  alguma coisa.** Compila-o como C++ contra cabeçalhos falsos do Arduino e do
  ESP32Servo (`tools/stub/`), com `-Wall -Wextra -Wshadow`. Passa sem um único
  aviso. Não substitui o `arduino-cli` — ver limitações — mas fecha o buraco de
  o ficheiro que segura os ESCs não passar por compilador nenhum entre sessões
  de bancada.
- **`esp32_boat_.ino` renomeado para `esp32.ino`.** O Arduino exige que o sketch
  principal tenha exatamente o mesmo nome da pasta que o contém; com o nome
  antigo, o `arduino-cli compile` responde *"main file missing from sketch"*.
  O firmware nunca teria compilado por linha de comandos — só aberto à mão no
  IDE, que é precisamente a razão por que isto nunca deu erro a ninguém.
  Descoberto ao preparar o comando para a compilação de quinta, antes de ele
  ser preciso.
- **O `.ino` compila com o toolchain a sério.** `arduino-cli compile --fqbn
  esp32:esp32:esp32 software/esp32`: 285 267 bytes de flash (21% de 1 310 720)
  e 22 648 bytes de RAM estática (6% de 327 680), o que deixa 305 kB para
  variáveis locais. **É a primeira vez que o firmware é compilado por um
  processo automático e não à mão no IDE.** Confirma também, uma vez, que os
  cabeçalhos falsos do `syntax_check.sh` não divergem da API real do
  ESP32Servo — o risco que estava escrito como limitação.

#### Decisões técnicas
- **O orçamento do STOP cabe dentro do timeout do failsafe, de propósito.**
  3 tentativas × 80 ms = 240 ms no pior caso, contra os 1000 ms do
  `FAILSAFE_TIMEOUT_MS`. Se o STOP demorasse mais, o failsafe disparava
  enquanto o Pi ainda estava a tentar, e o resultado do STOP chegava depois de
  a decisão já ter sido tomada noutra camada. Assim as duas proteções
  encadeiam-se em vez de competirem. Há um teste que verifica a desigualdade,
  para a relação não se perder quando alguém mexer num dos números.
- **`StopResult` é uma classe com `__bool__`, e não um namedtuple.** Um
  namedtuple é sempre verdadeiro, portanto qualquer `if link.stop_motors():`
  futuro passaria a ler sempre "correu bem" — a dúvida convertia-se em sucesso
  silencioso. Com `__bool__` a devolver `confirmed`, quem escrever o teste
  óbvio fica com o ramo conservador sem ter de saber que existe um campo.
- **Uma escrita que rebenta não é repetida.** O `send_motors()` já fecha a
  porta nesse caso; sem porta não há caminho, e insistir só gasta o orçamento.
  A proteção nesse ramo é o failsafe do ESP32, e isso está escrito no `reason`
  em vez de ficar implícito.
- **O `close()` mantém o `write()` único sem confirmação**, também de
  propósito: estamos a fechar a porta a seguir, não há caminho para ler
  resposta nenhuma. Uniformizar aqui seria fingir uma garantia inexistente.
- **O STOP nunca é bloqueado pela falta de confirmação.** A tecla `s` põe o
  estado em DISARMED aconteça o que acontecer ao ack. Uma paragem que só vale
  se o outro lado responder não é uma paragem, é um pedido.
- **Só o caminho mais pobre é que não pode faltar, e é esse que carrega o
  STOP.** O tty depende de haver terminal; o FIFO depende de permissões e do
  sistema de ficheiros; um sinal não depende de nada — enquanto o processo
  existir, `kill -USR1` chega-lhe. A assimetria é o desenho: as funções que
  ARMAM podem faltar, e isso é inofensivo porque um barco que não arma fica
  quieto; a função que PARA está sempre lá.
- **O `FifoControl` segura o próprio descritor de escrita.** Sem isso, o
  instante em que o primeiro `echo` termina fecharia o FIFO em EOF e todos os
  comandos seguintes — incluindo o STOP — desapareciam em silêncio. É o
  primeiro teste que escrevi e o que mais perto esteve de passar despercebido.
- **O handler do sinal só põe uma flag.** Um handler pode interromper qualquer
  linha do programa; as únicas operações seguras lá dentro são as que não podem
  ficar a meio. Nada de `print`, de log ou de série.
- **O alarme de STOP não confirmado só toca com a porta aberta.** Sem série
  nunca houve caminho para a propulsão, logo não há nada para parar e o STOP
  não falhou. Gritar aí enchia de `[ALERTA]` todas as sessões de simulação sem
  ESP32 — que são quase todas, nesta fase.
- O relógio e a espera entram no `stop_motors()` por parâmetro, o que torna os
  testes de timeout instantâneos. É a mesma razão pela qual o `tick()` do
  `motor_safety.h` recebe o instante em vez de chamar o `millis()`.

#### Problemas / limitações
- **Nada disto viu um ESP32.** O ack está tirado da leitura do
  `esp32_boat_.ino`, não de o ter observado a chegar pela série. Se o firmware
  gravado na placa for anterior à separação do `motor_safety.h`, a resposta
  pode ser outra e a confirmação nunca chega — o que, pelo menos, falha para o
  lado ruidoso: o ARM é recusado em vez de o barco armar sem trava aberta.
  **É a primeira coisa a confirmar na bancada de quinta.**
- **O firmware é verboso no caminho quente.** Como o ESP32 responde a cada
  heartbeat, em ARMED a consola e o CSV recebem uma linha 5×/s. A drenagem do
  STOP absorve isso, mas o problema de fundo — imprimir no caminho crítico —
  fica por resolver e vai encher o log de sessão na bancada.
- O STOP bloqueia o loop até 240 ms no pior caso. Em DISARMED é irrelevante;
  convém ver na bancada se atrasa o heartbeat de forma visível.
- O FIFO fica com permissões `0600`: só o mesmo utilizador comanda. Se o
  serviço vier a correr como `root` e o operador for o `pi`, o caminho não
  serve — decidir isso quando houver unit de systemd, não antes.
- **O FIFO não tem autenticação nenhuma:** quem tiver acesso ao ficheiro
  comanda o barco. Aceitável enquanto isto for local; deixa de o ser no
  instante em que houver controlo por rede.
- **O `syntax_check.sh` prova menos do que parece.** As assinaturas em
  `tools/stub/ESP32Servo.h` foram escritas a partir do uso que o `.ino` faz da
  biblioteca, não lidas da ESP32Servo instalada: se a API real mudar, o check
  passa e o build a sério falha. Hoje coincidem — o `arduino-cli` compilou —
  mas isso é uma verificação pontual, não uma garantia mantida. Também não diz
  nada sobre versões do core, macros da Espressif ou o compilador xtensa.
  Apanha erros de escrita, e é só isso que promete.
- O `.ino` depende dos protótipos que o builder do Arduino gera sozinho — o
  `setup()` chama o `aplicarPWM()` 30 linhas antes de ele existir. O script
  gera-os à mão para reproduzir o comportamento. Funciona, mas é uma
  dependência do pré-processador do Arduino que fica escrita em dois sítios;
  se o ficheiro passar a `.cpp`, os protótipos têm de ir para dentro dele.
- Compilar não é gravar: o binário nunca foi para uma placa e o
  comportamento em hardware continua por observar.
- Continuam por fazer: unificar o teto de 30% (`SAFE_MAX` no Pi e
  `PERCENT_MAX_SAFE` no ESP32 continuam a ser o mesmo número em dois sítios) e
  a porta série por `by-id`.

#### Resultado do dia
- **Os quatro problemas da revisão de 07-30 estão fechados.** O NAV já não
  comanda motores a partir de um barco imaginário (sessão 2), o ESP32 já não
  rearma sozinho (sessão 3), o STOP já não é um tiro no escuro e o controlo já
  não desaparece sem terminal (hoje).
- O processo passa a ser comandável na configuração em que vai mesmo correr no
  barco — sem teclado, sem terminal, arrancado por um serviço.

#### Lições aprendidas
- **Uma confirmação que pode ser um resto não é uma confirmação.** A parte
  difícil não foi ler o ack; foi perceber que havia sempre acks antigos à
  espera e que aceitá-los era pior do que não confirmar de todo — dava a
  garantia sem o facto, que é a única coisa mais perigosa do que não ter
  garantia nenhuma.
- **Disponibilidade e funcionalidade de um canal são independentes, e para
  segurança a primeira vale mais.** O canal com menos capacidade do sistema —
  um bit, sem argumentos, sem resposta — é o que leva o comando mais
  importante, porque é o único que não pode estar em falta.
- **Um alarme que dispara quando não está nada em jogo é pior do que não
  existir**, porque ensina o operador a ignorá-lo, e o dia em que ele importa é
  igual a todos os outros.
- **Um valor de retorno que ninguém lê é o mesmo que não devolver nada.** O
  `stop_motors()` devolvia `True`/`False` desde o primeiro dia. A informação
  estava lá; o defeito era ninguém a consultar. Vale a pena procurar os outros
  sítios do projeto onde já se devolve o que não se lê.
- **Uma ferramenta que só se usa à mão esconde os defeitos que só uma
  ferramenta automática apanha.** O `.ino` tinha o nome errado desde sempre e
  nunca deu erro, porque abrir um sketch no IDE não valida a convenção que o
  `arduino-cli` exige. O defeito não estava no ficheiro: estava em ele nunca
  ter sido submetido a nada que o pudesse recusar.

#### Próximo passo
- **Encomendar o multímetro.** Passa a ser o único bloqueio da bancada de
  quinta com prazo de entrega: o ESC já existe, o firmware já compila, faltam
  a loop key e a forma de verificar continuidade antes de soldar.
- Escrever o procedimento de ensaio de bancada *antes* de quinta: ordem das
  operações, o que medir, valores esperados e critérios de aborto. A tarde de
  hardware não se repete e sem protocolo escrito produz impressões em vez de
  dados.
- Na bancada, confirmar por observação que o ESP32 responde mesmo
  `Parado. Propulsao DESTRAVADA` — a confirmação do STOP assenta nisso.
- Unificar o teto de 30% num sítio só; porta série por `by-id`.

### 2026-08-05 a 2026-09-12 (registo em atraso — bancada de 6 de agosto e montagem física)

Trinta e nove dias sem entrada. A bancada de 6 de agosto aconteceu e não foi
registada; o resto do período foi de férias, com trabalho de arquitetura e de
código feito de cabeça e sem produzir um único commit. Esta entrada é escrita a
13 de setembro e assume-se como reconstituição: o que aqui está é o que se sabe
ao certo, e onde não se sabe está escrito que não se sabe.

#### Trabalho realizado
- **6 de agosto, bancada: o firmware foi gravado na placa.** É a primeira vez
  que o binário sai do `arduino-cli` e entra no ESP32. Até aqui o firmware tinha
  sido compilado (04-08) mas nunca gravado, e a distinção estava escrita como
  limitação nesse dia.
- **O ack foi confirmado por observação.** O ESP32 responde mesmo
  `Parado. Propulsao DESTRAVADA` a um `L: 0 R: 0`. Era a primeira coisa a
  confirmar segundo a entrada de 04-08, porque a confirmação do STOP e a prova
  exigida ao ARM assentam nessa resposta e nada mais. Estava tirada da leitura
  do `.ino`, e passou a estar observada.
- **Montagem física numa placa de acrílico.** Furos e parafusos para o Raspberry
  Pi e para o GPS; o BNO055, o ESP32 e o ADS1015 em breadboards pequenas coladas
  à placa. Serve já os ensaios de bancada em segurança, com tudo preso e nada a
  andar solto pela mesa.
- **Soldaduras refeitas com acabamento decente**, com ajuda de quem repara
  máquinas para viver. Não é cosmética: uma soldadura fria é o defeito
  intermitente por excelência, aparece sob vibração e desaparece na bancada.
- **Decidido que o acrílico passa a tabuleiro definitivo**, recortado para
  suportar o ADS1015 e o Raspberry Pi dentro da caixa IP66.
- **OPEN-005 fechada: o GPS liga à UART do GPIO**, em `/dev/serial0` a 9600.

#### Decisões técnicas
- **O tabuleiro de bancada e o tabuleiro definitivo são o mesmo.** Manter a
  disposição das placas ao passar para dentro da caixa faz com que o que for
  calibrado na bancada continue a valer depois de fechar. Isto importa
  sobretudo ao BNO055: a calibração do magnetómetro depende do ferro e das
  correntes que estão à volta, e mudar as placas de sítio invalida-a sem dar
  sinal nenhum de que a invalidou.
- **O corte à distância e a antena ficam para depois da água.** A ordem mudou,
  a regra não: o corte manual pela loop key continua a ser suficiente enquanto
  os ensaios forem com o barco preso e ao alcance da mão, e o corte remoto
  continua a ser obrigatório antes do primeiro ensaio sem corda. O risco desta
  ordem é conhecido e aceite — se algum ensaio de água acabar por acontecer sem
  corda por conveniência do momento, esta decisão passa a ser um erro
  retroativo.
- **GPS na UART do GPIO e não por USB.** A UART ficou livre quando o ESP32
  passou para USB (OPEN-004), e usá-la evita um segundo `/dev/ttyUSB*` a
  disputar nome com o ESP32 — que é precisamente a pendência da porta por
  `by-id`, ainda em aberto.

#### Problemas / limitações
- **Da bancada de 6 de agosto sobra a confirmação do ack e mais nada.** Não se
  observou o ARM a ser recusado sem confirmação, nem o teto de 30% a recusar um
  comando em hardware, nem a perda de série a desarmar dos dois lados. O
  procedimento v1 tinha esses passos escritos e ficaram por fazer — ou foram
  feitos e não ficaram registados, que para o efeito dá no mesmo.
- **Nenhum sensor foi ainda ligado ao Raspberry Pi.** O BNO055, o GPS e o
  ADS1015 estão montados e alimentados, e é tudo.
- **O log esteve parado 39 dias, e é a segunda vez.** A primeira foram os quatro
  dias do site (31-07 a 03-08). A causa é a mesma nas duas: trabalho que não
  produz commits também não produz entradas, e o log está a seguir o git em vez
  de seguir o projeto.
- A bateria da eletrónica continua no modelo 3D com medidas de uma 2S
  (35 × 105 × 25 mm) e o esquema elétrico v1.11 continua a dizer 2S.

#### Resultado do dia
- A cadeia de STOP deixou de assentar numa leitura do código e passou a assentar
  numa observação.
- O sistema tem, pela primeira vez, uma forma física: uma placa com tudo preso,
  que é ao mesmo tempo a bancada e o tabuleiro que vai para dentro da caixa.

#### Lições aprendidas
- **Uma confirmação que nunca foi observada é uma hipótese bem escrita.** O ack
  estava correto — mas isso soube-se a 6 de agosto, não antes, e entre as duas
  datas o sistema inteiro dependia de uma linha lida num ficheiro.
- **Um mês sem commits continua a ser um mês de decisões.** Três decisões de
  arquitetura foram tomadas neste período (o tabuleiro, a ordem do corte
  remoto, a ligação do GPS) e nenhuma delas ficou escrita na altura. O log
  serve exatamente para as decisões que não deixam rasto no código, e foi
  precisamente nessas que falhou.
- **Gravar não é compilar, e compilar não era gravar.** A distinção estava
  escrita como limitação a 4 de agosto e fechou-se dois dias depois. Vale a
  pena procurar as outras limitações escritas que já se fecharam sem ninguém
  as riscar.

#### Próximo passo
- Ligar os três sensores ao Pi, por procedimento escrito.
- Registar a sessão no próprio dia.

### 2026-09-13 (sense do ADS1015, leitor de GPS e correção do site)

Sessão sem hardware à frente, véspera da primeira ligação dos sensores. Escreve-se
o código que amanhã vai ser posto à prova e corrige-se o site, que andava a
anunciar decisões que já estavam fechadas e a contradizer-se a si próprio.

#### Trabalho realizado
- **`sensors/ads1015.py` e `sensors/power_sense.py`:** o sense do documento
  v1.11.1 passa a existir em código. Driver do conversor separado da
  interpretação dos canais, porque um depende do chip e o outro da cablagem, e
  as duas coisas mudam em alturas diferentes.
- **`safety/battery_guard.py`:** o gatilho de regresso pela tensão da bateria da
  eletrónica, que era a consequência de arquitetura da v1.12 e não tinha
  implementação.
- **`control/real_position.py`:** leitor NMEA do NEO-8M com a mesma interface
  das fontes sintéticas, mais um `RealBoat` que junta GPS e IMU para o
  `nav_step()` — escrito, não integrado.
- **`tools/sense_bench.py` e `tools/gps_bench.py`:** um ensaio de bancada por
  sensor, nenhum deles a falar com o ESP32, seguindo o padrão do
  `heading_bench.py`.
- **65 testes novos: 23 do sense, 14 da guarda e 28 do GPS. Total: 149 testes em
  Python e 182 verificações em C++, nenhum a precisar de hardware.**
- **`docs/SAILSAFE_procedimento_sensores_v1.pdf`**, escrito antes da sessão e
  não depois, como o de 4 de agosto ensinou.
- **Site corrigido.** Anunciava o kill-switch remoto como decisão em aberto
  (fechado na v1.12 — só o rádio continua por decidir), dizia 2S/7,4 V para a
  eletrónica em três sítios ao lado de «LiPo 3S 2200 mAh», falava num fusível
  principal de 100 A que a sua própria tabela contradiz com 40 A por casco, e
  não mencionava nada do trabalho de segurança de 30 de julho a 6 de agosto.

#### Decisões técnicas
- **O PGA é reescrito a cada conversão, não uma vez no arranque.** O ADS1015 não
  tem memória: qualquer reset devolve-o aos ±2,048 V, onde os divisores de 5k/1k
  saturam a 12,29 V referidos à bateria — abaixo de uma 3S carregada. Como cada
  conversão single-shot já exige uma escrita ao registo de configuração,
  reafirmar o ganho nessa escrita não custa nada e fecha o buraco.
- **Saturação não é um valor.** Uma contagem no topo da escala não quer dizer
  «muita tensão», quer dizer «isto está fora do que eu consigo medir».
  `read_volts()` levanta em vez de devolver 24,6 V. É o mesmo erro do ack antigo
  do STOP: transformar a ausência de informação em informação.
- **Um canal que não existe devolve `None`, nunca 0.** O ACS758 ainda não foi
  comprado. Um zero seria indistinguível de «casco parado, sem consumo», que é
  exatamente a leitura que se espera de um barco à deriva.
- **A guarda de bateria é latching e a cegueira conta como motivo para
  regressar.** Uma bateria descarregada recupera tensão assim que a carga
  alivia; sem trava, o barco oscilaria entre abortar e continuar, cada vez com
  menos energia. E ficar sem leitura é perder precisamente o aviso que faria
  voltar a tempo — continuar às cegas troca uma certeza pequena por uma
  incerteza grande.
- **A guarda recusa-se a decidir com leituras não calibradas.** Com resistores
  de 5 %, o erro a 12,6 V é de ±1,09 V, maior do que a distância entre «cheia»
  e «no limite». Um limiar aplicado a esses números decide ao acaso.
- **O leitor de GPS fica com a trama mais recente do buffer, não com a
  primeira.** É a mesma armadilha do ack do STOP: o que está na fila não acabou
  de acontecer, e parar na primeira é navegar com passado enquanto o presente
  continua a chegar.
- **A posição 0,0 é rejeitada.** É uma coordenada válida ao largo da África
  ocidental, e é o que alguns módulos reportam quando não têm fix.

#### Problemas / limitações
- **Nada disto viu um sensor.** As razões de divisor, o PGA e a política de NMEA
  estão todas escritas a partir de datasheets e do documento de sense. A sessão
  de amanhã é que diz se estão certas.
- **O `RealBoat` não está integrado.** O `nav_step()` do `main.py` continua a
  fechar a malha no barco sintético, e falta o `main.py` apanhar
  `PositionUnavailable` e `HeadingUnavailable` e ir para estado seguro, como já
  faz quando perde a série. Enquanto isso não existir, o leitor de GPS serve a
  bancada e não a água.
- **A declinação magnética continua a 0,0** no `real_heading.py`, e o BNO055 foi
  colado a uma placa com o Pi e o ESP32 por perto. As duas coisas somam-se no
  mesmo sítio: o rumo verdadeiro.
- Continuam por fazer, desde 4 de agosto: unificar o teto de 30% (`SAFE_MAX` e
  `PERCENT_MAX_SAFE` continuam a ser o mesmo número em dois ficheiros) e a porta
  série por `by-id`.
- O esquema elétrico v1.11 continua a dizer 2S para a eletrónica. O site já foi
  corrigido, o KiCad não — e agora são duas fontes a discordar em vez de duas a
  concordar no erro.

#### Resultado do dia
- O sense e o GPS deixam de ser documentos e passam a ser código com testes.
- O site voltou a dizer o que o projeto é, em vez do que o projeto era em julho.

#### Lições aprendidas
- **Um site desatualizado não envelhece: contradiz-se.** As três contradições
  encontradas hoje não vieram de o site estar velho, vieram de partes dele
  terem sido atualizadas e outras não. Uma fonte parada é honesta; uma fonte
  atualizada por partes mente com ar de estar em dia.
- **A mesma armadilha aparece em sítios diferentes com roupa diferente.** Ler o
  buffer do GPS e ler o buffer do ack são o mesmo problema — aceitar como
  presente o que estava em fila. Foi preciso resolvê-lo uma vez para o
  reconhecer à segunda.
- **Escrever o procedimento antes tira decisões do momento em que se está a
  meio.** O passo que diz para *não* calibrar o ADS nesta sessão é o exemplo: a
  meio da bancada, com a ferramenta à mão, calibrar parece obviamente a coisa
  certa a fazer.

#### Próximo passo
- Sessão de sensores pelo `SAILSAFE_procedimento_sensores_v1.pdf`, e registo no
  próprio dia.
- Com a dispersão do GPS medida, fixar o raio de chegada e a tolerância do ponto
  de regresso — que até aqui são números de catálogo.
- Decidir o rádio (OPEN-011), que também decide se há ou não telemetria de
  retorno (OPEN-007).

### 2026-09-14 (inventário: loop key em mãos, divisores passam a 10k/2k)

Entrada curta, escrita no próprio dia e antes da sessão de sensores, que é
precisamente o que faltou em agosto.

#### Trabalho realizado
- **A loop key XT90-S está em mãos.** Deixa de ser item de compra e passa a item
  de montagem. É a condição que o projeto impôs a si próprio para qualquer
  energização de ESC, e era a única peça em falta para o protótipo poder existir.
- **Inventário dos resistores: o par disponível é 10 kΩ / 2 kΩ**, e não os
  5 kΩ / 1 kΩ que a revisão 2 do documento de sense assumia.
- Documento de sense passa à **revisão 3**; arquitetura v1.13, procedimento de
  ensaio e comentários do código atualizados em conformidade.
- O procedimento ganha uma **secção G** para montar e verificar o primeiro
  divisor, com a calibração condicionada a o condensador já estar montado.
- Condensadores de filtro por confirmar — podem não existir.

#### Decisões técnicas
- **Divisores a 10k/2k, e o rácio não muda.** 2/(10+2) é exatamente o mesmo 1/6
  que 1/(5+1), pelo que o fundo de escala (24,6 V), a resolução (12 mV), as
  tabelas de conversão e o limite de saturação com o ganho errado (12,29 V)
  ficam todos iguais. O `DIVIDER_RATIO` do `power_sense.py` continua a ser
  literalmente o mesmo número. Mudam só as duas grandezas que dependem dos
  valores absolutos e não do quociente: a impedância de fonte duplica
  (833 Ω → 1667 Ω) e a corrente permanente por divisor cai para metade
  (2,10 mA → 1,05 mA).
- **O condensador de filtro passa de 2,2 µF a 1 µF**, para manter o mesmo corte
  de cerca de 90 Hz com a impedância nova. Qualquer valor entre 1 e 4,7 µF
  serve — a tensão de bateria é um sinal lento e mesmo a constante de tempo mais
  longa da tabela é irrelevante para quem lê uma vez por segundo.
- **A falta de condensadores não bloqueia esta fase.** O condensador existe para
  rejeitar o ruído de comutação dos ESCs; enquanto não houver ESCs a comutar não
  há o que rejeitar, e os divisores podem ser montados, lidos e calibrados sem
  ele. Passa a ser obrigatório antes do primeiro ensaio com motores a girar, e a
  calibração tem de ser refeita depois de o pôr — a fuga de um eletrolítico
  entra no rácio.
- **A saída do divisor é medida ao multímetro antes de tocar no ADS.** Trocar os
  dois resistores dá 5/6 em vez de 1/6, ou seja 10,5 V numa entrada que aguenta
  4,096 V. É um erro de montagem trivial de cometer e que o ADS1015 não
  sobrevive a diagnosticar, por isso a verificação acontece com o multímetro e
  com o fio ainda desligado.

#### Problemas / limitações
- **O inventário foi de memória e não por contagem.** São precisos três de cada
  resistor, um por divisor, e isso não está confirmado. Um divisor a menos
  descobre-se com o ferro já quente.
- Mais impedância de fonte é melhor para a bateria e pior para o conversor.
  1667 Ω continua muito abaixo do que o ADS1015 tolera, mas a margem para uma
  futura divisão ainda mais alta encolheu.

#### Resultado do dia
- O protótipo deixa de ter peças em falta para a cadeia de segurança: a loop key
  fecha a condição de energização.
- Uma mudança de componentes que parecia obrigar a rever o sense inteiro acabou
  em duas linhas de números.

#### Lições aprendidas
- **Escrever em função do rácio e não dos valores foi o que tornou isto barato.**
  Praticamente todo o documento de sense está escrito em função de k, e por isso
  trocar os dois resistores não invalidou uma única tabela. Se as tabelas
  estivessem escritas em função de 5k e 1k, hoje era um dia de reescrita.
- **A revisão 1 já tinha 10 k, e o problema nunca foi o divisor.** Voltar quase
  ao par inicial e continuar a precisar exatamente da mesma correção de PGA
  confirma o diagnóstico de julho: o divisor era o suspeito, o ganho é que era o
  culpado.

#### Próximo passo
- Contar os componentes antes de pegar no ferro.
- Sessão de sensores pelo procedimento, e registo no próprio dia.

### 2026-09-14 (sessão 2 — primeira ligação dos sensores: I2C posto a funcionar, BNO055 por resolver)

Sessão de bancada pelo procedimento. Resultado honesto: **nenhum sensor foi
validado**. Três horas de eliminação com o BNO055 a ser detetado de forma
intermitente, que acabam com uma hipótese quantificada e por confirmar. O que
ficou provado ficou provado com medições, e é isso que esta entrada regista.

#### Trabalho realizado
- **O I2C não estava sequer ligado.** O `i2cdetect` falhava com
  `Could not open /dev/i2c-1` — o controlador não estava ativo e o kernel nem
  criava o dispositivo. Resolvido com `raspi-config` (`dtparam=i2c_arm=on`).
  Não era avaria: era configuração que nunca tinha sido feita, porque até hoje
  nunca nada tinha sido ligado ao barramento.
- **Barramento baixado para 10 kHz** (`dtparam=i2c_arm_baudrate=10000`), por
  antecipação e não por sintoma: o BNO055 usa clock stretching e o controlador
  I2C do Broadcom tem um defeito conhecido a lidar com isso, que produz
  leituras corrompidas em vez de erro. **Confirmado ativo** lendo a device
  tree: `/proc/device-tree/soc/i2c@7e804000/clock-frequency` = `00002710`.
- **O repositório do Pi estava 40 dias atrasado** — o `tools/` nem existia lá.
  Um `git pull` trouxe-o até ao estado de 4 de agosto. O trabalho de 13 e 14 de
  setembro continua fora do GitHub, por commitar do lado do Windows.
- Montagem de bancada: BNO055 e ESP32 ligados ao Pi, GPS deixado para depois.
  Alimentação do Pi pelo header, a partir do DC-DC.

#### O defeito, e o que ficou eliminado
Sintoma: o BNO055 aparece no `i2cdetect` de forma intermitente, alternando
entre `0x28` e `0x29` — os seus dois endereços possíveis — sem nunca ficar fixo.

Eliminado **com medição**, por esta ordem:
- **Alimentação à entrada do módulo** — 3,3 V estáveis entre VIN e GND.
- **Continuidade do header aos pads do módulo** — boa nos três sinais.
- **Linhas presas em baixo** — SDA e SCL em repouso a 3,3 V, ninguém as segura.
- **Clock do barramento** — 10 kHz confirmados na device tree, não é o defeito
  do clock stretching.
- **Pino de endereço a flutuar** — a hipótese encaixava no sintoma (um pino de
  endereço indefinido dá exatamente um endereço a saltar entre os dois
  possíveis), mas prender o `ADD` a GND não mudou nada. Hipótese descartada
  pelo próprio teste que a devia confirmar.
- **O módulo ser o culpado** — o ADS1015 posto em paralelo no mesmo barramento
  também não fica estável em `0x48`. Dois dispositivos de fabricantes
  diferentes a falhar igual: o problema está no que partilham.

#### Hipótese atual, quantificada e por confirmar
Medição decisiva, já perto do fim: **o SDA em repouso está a 2,6 V**, e não aos
3,3 V que o pull-up do Pi impõe.

2,6 V é suspeitosamente igual a *alguma coisa mais 0,6 V*. Todo o chip tem
díodos de proteção da entrada para a sua própria alimentação; um chip alimentado
**abaixo** da tensão do barramento conduz por esse díodo e agarra a linha em
VDD + 0,6 V. Logo:

> SDA preso a 2,6 V ⟹ a alimentação interna do módulo anda pelos **2,0 V**,
> quando o BNO055 exige **2,4 V** no mínimo.

E 2,0 V internos com 3,3 V à entrada é o que se espera de uma placa cujo pino se
chama `VIN` — o nome diz que há um regulador atrás dele, e estávamos a alimentar
esse regulador com a tensão que ele devia produzir. É também a explicação de o
ADS1015 ter falhado: o módulo subalimentado puxa o SDA de *todo* o barramento
para baixo através desse díodo, e nenhum dispositivo consegue pôr a linha em
alto como deve ser.

A hipótese faz duas previsões verificáveis, que ficam para a próxima sessão:
1. Desligando o BNO055 por completo, o SDA sobe para 3,3 V e o ADS1015 passa a
   ficar fixo em `0x48`.
2. Com o `VIN` a 5 V, o barramento normaliza — a confirmar **depois** de medir
   SDA e SCL no módulo com ele isolado, para saber se os pull-ups da placa vão
   ao VIN (nesse caso 5 V nas linhas, e não se liga ao Pi) ou ao rail regulado.

#### Problemas / limitações
- **Nenhum sensor leu coisa nenhuma.** O `heading_bench` chegou a arrancar e
  falhou com `[ERRO] BNO055 nao responde no I2C: [Errno 5]`. Não há calibração,
  não há declinação, não há offset de montagem, não há rumo.
- **Um falso positivo por método errado.** Mediu-se continuidade entre o `ADD` e
  o `SDA` **com o circuito alimentado** e o multímetro apitou. Quase mandou a
  investigação atrás de uma ponte de solda que não existe — sem tensão, não
  apita. Continuidade mede-se com o circuito morto, e este erro esteve a um
  passo de custar uma dessoldagem inútil num módulo que está são.
- **Se o sensor acabar em `0x29`, o código não tem por onde o saber.** O
  `create_bno055()` do `real_heading.py` instancia `BNO055_I2C(i2c)` sem
  endereço e não aceita um por parâmetro.
- O procedimento previa calibrar o BNO055 com tudo montado na posição
  definitiva; nada disso aconteceu.

#### Resultado do dia
- O barramento I2C existe, está configurado e está documentado — antes de hoje
  não existia de todo no Pi.
- O defeito do BNO055 está cercado: cinco causas eliminadas com medição, uma
  hipótese quantificada, e duas previsões que a confirmam ou a matam em dez
  minutos.

#### Lições aprendidas
- **Continuidade e tensão DC passam por juntas más.** O multímetro em tensão
  puxa microamperes através de 10 MΩ; uma junta com centenas de ohms mostra
  3,3 V impecáveis e falha assim que o circuito precisa de miliamperes. Estivemos
  três horas a olhar para medições corretas num circuito avariado, e isso não é
  azar — é uma propriedade do instrumento que convinha ter presente desde o
  início.
- **O multímetro integra ao longo de centenas de milissegundos; o I2C vive em
  microssegundos.** A 10 kHz um bit dura 100 µs. Há classes inteiras de defeito
  que este instrumento não consegue ver, por construção.
- **A ponta de prova conserta o que está a medir.** Encostar o multímetro a um
  pino aplica força e fecha contactos marginais. Num defeito intermitente, o ato
  de medir tende a fazê-lo desaparecer.
- **Um segundo dispositivo conhecido no barramento foi o teste com mais
  informação por unidade de esforço.** Quatro jumpers do ADS1015 ilibaram o
  módulo de uma vez — e, se a hipótese se confirmar, mostraram mais do que isso:
  que um módulo subalimentado envenena o barramento para todos os outros.
- **O nome de um pino é informação.** `VIN` quer dizer que há um regulador
  atrás; uma placa de 3,3 V puros teria o pino marcado `VCC` ou `3V3`. A
  primeira suspeita da noite acabou por ser a hipótese final, e passou três
  horas por testar porque parecia demasiado simples.
- **Um sintoma pode ter mais do que uma causa com a mesma assinatura.** O
  endereço a saltar entre os dois valores possíveis é o retrato de um pino de
  endereço a flutuar — e não era isso. Encaixar não é provar.

#### Próximo passo
- As duas previsões da hipótese: desligar o BNO055 e ver o SDA subir a 3,3 V com
  o ADS estável; depois `VIN` a 5 V, com a verificação dos pull-ups antes de
  voltar a ligar as linhas ao Pi.
- Só depois disso, calibração do BNO055, declinação e offset de montagem.
- Commit e push do que está no Windows — 13 e 14 de setembro ainda não saíram de
  lá, e o Pi só recebe pelo GitHub.

### 2026-09-15 (defeito fechado: o módulo BNO055 está avariado)

As duas previsões de ontem foram testadas. A primeira confirmou-se, a segunda
não — e é isso que fecha o caso, embora não no sentido em que se esperava.

#### Trabalho realizado
- **Previsão 1, confirmada.** Com o BNO055 desligado por completo do barramento,
  o SDA sobe aos 3,3 V e o ADS1015 fica **fixo em `0x48`**, sem uma única falha.
  O barramento, o Pi, a cablagem e a configuração de I2C ficam provados bons.
- **Previsão 2, falhada.** Alimentado o módulo com 4,7 V (tirados do `VIN` do
  ESP32, medidos antes de ligar), o barramento **não** normalizou:
  - módulo isolado do header → SDA a **2,7 V**, que é o rail interno da placa;
  - módulo ligado ao Pi → SDA a **2,6 V**, na mesma que antes.
- **Confirmação final:** o `VIN` medido no pino do próprio módulo dá os 4,7 V.
  A tensão chega lá; o rail interno é que não sobe.

#### Conclusão
**O módulo está avariado.** Três sinais independentes, todos a apontar ao mesmo
sítio:

1. Rail interno a 2,7 V com 4,7 V à entrada. Um regulador de 3,3 V com 1,4 V de
   margem não entrega 2,7 V — ou está a ser puxado por consumo excessivo no
   próprio módulo, ou está danificado.
2. O SDA em 2,6 V com o pull-up do Pi a injetar 0,39 mA, ou seja, a linha fica
   **abaixo das duas tensões que a puxam** (3,3 V do Pi e 2,7 V da placa). Só é
   possível se algo estiver a drenar ~0,4 mA num pino que devia estar em alta
   impedância: cerca de 6,5 kΩ de fuga para a massa.
3. O ADS1015, na mesma cablagem, no mesmo Pi, com a mesma configuração, é
   perfeitamente estável.

**A hipótese da subalimentação estava errada.** O rail baixo era sintoma da
avaria, não a sua causa — dar-lhe tensão a mais não o levantou.

#### Decisões técnicas
- **Substituir por placa de origem conhecida**, não por outro clone genérico. A
  documentação da Bosch sobre o BNO055 avisa explicitamente para o risco de
  falsificações nos chips mais sensíveis.
- **Manter o BNO055** como sensor, e não mudar de família: o `real_heading.py`,
  os seus 13 testes e a política de calibração estão escritos para ele.
- **Fica em aberto qual a placa**, entre a da Devantech (Botnroll, 28,50 €, com
  regulação e tradução de níveis para 3,3–5 V) e a breakout da Adafruit
  (PTRobotics). Ver a nota de integração abaixo — não são equivalentes ao ligar.
- **Sem sobresselente, por agora.** O BNO055 é o único sensor de rumo e não tem
  redundância, mas o kill-switch remoto continua adiado por orçamento e é
  obrigatório antes de qualquer ensaio sem corda. Um segundo IMU antes do rádio
  inverteria a ordem de prioridades que o próprio projeto fixou.
- **A placa avariada fica marcada como tal**, com fita e caneta. Uma placa
  suspeita numa gaveta é a que volta ao barco por engano daqui a três meses,
  quando já ninguém se lembra porquê.

#### Nota de integração — a placa da Devantech vem em UART, não em I2C
O BNO055 fala I2C **e** UART, e usa os mesmos pinos físicos para os dois; o modo
é escolhido por um pino de configuração. É por isso que a HW-921 tem os pinos
marcados `SCL\RX` e `SDA\TX`.

A placa da Devantech **vem configurada de fábrica em série (115 200 8N1)**, e é
por isso que a documentação dela fala em TX e RX e não em SDA e SCL. Para a pôr
em I2C **é preciso fechar um link na própria placa**. Depois disso responde em
**0x28**, que é exatamente o endereço por omissão do `create_bno055()`, portanto
não obriga a tocar no código.

Se este passo for esquecido, a placa não aparece no `i2cdetect` e o sintoma é
indistinguível de uma placa morta — que é precisamente a armadilha que acabou de
custar uma noite.

A breakout da Adafruit vem em I2C de origem e não tem link nenhum para fechar.
Mais cara, sem manobras.

#### Válido para qualquer das placas
O `dtparam=i2c_arm_baudrate=10000` **mantém-se**. O defeito de clock stretching
é do controlador de I2C do Broadcom, não do sensor, e não desaparece por se pôr
melhor hardware do outro lado do barramento.

#### Problemas / limitações
- Continua sem haver uma única leitura de rumo. Calibração, declinação e offset
  de montagem estão todos por fazer, e dependem da placa nova.
- Sem rumo real, o modo NAV continua restrito a simulação. O critério não é o
  sensor aparecer no barramento: é dar rumo estável durante um período contínuo.

#### Lições aprendidas
- **Duas hipóteses seguidas encaixaram no sintoma e estavam erradas.** O pino de
  endereço a flutuar explicava o `0x28`/`0x29` a saltar; prendê-lo não mudou
  nada. A subalimentação explicava o SDA a 2,6 V; alimentar bem não mudou nada.
  Encaixar não é provar, e a diferença entre as duas coisas custou horas.
  Regra que fica: **cada hipótese leva uma previsão que a pode matar, e a
  previsão testa-se antes de se agir sobre a hipótese.**
- **A compra foi travada até ao diagnóstico estar fechado.** Medir o `VIN` no
  pino do módulo custou dois minutos e evitou encomendar sobre uma conclusão
  meio feita — que é a forma mais cara de estar enganado.
- **Um módulo avariado não falha sozinho: envenena o barramento inteiro.** O
  ADS1015 era inocente e parecia culpado, só por estar ligado ao mesmo SDA. Num
  barramento partilhado, o sintoma aparece em todos os dispositivos e o defeito
  está num.
- **O preço do clone não foi o preço do clone.** Uma placa morta não condena a
  população toda, mas o custo do mau exemplar foi uma noite inteira e a dúvida a
  contaminar todas as outras medições enquanto não se soube.

#### Próximo passo
- Encomendar a placa. Se for a da Devantech, **fechar o link de I2C antes de a
  ligar**.
- Em paralelo, e sem depender do IMU: GPS na UART do GPIO (secção E do
  procedimento), montagem dos três divisores 10k/2k e os canais de tensão do
  ADS1015, `git pull` no Pi, e o nome `by-id` da porta do ESP32.

### 2026-09-15 (sessão 2 — GPS a funcionar, e dois defeitos meus pelo caminho)

Primeira sessão com um sensor a dar números reais. O GPS ficou validado; o rumo
continua parado à espera da placa nova. Pelo meio apanharam-se dois defeitos na
própria ferramenta de diagnóstico, que é a parte mais instrutiva do dia.

#### Trabalho realizado
- **UART do GPIO ligada e verificada.** Faltava o `enable_uart=1` — o
  `dtoverlay=disable-bt` escolhe *qual* UART vai aos pinos, mas não liga
  nenhuma. Com os dois, `/dev/serial0` passa a apontar para `ttyAMA0`, que é a
  PL011 e tem relógio próprio. O `cmdline.txt` já não tinha `console=serial0`,
  portanto a consola de login não estava a ocupar a porta.
- **NEO-8M ligado e a comunicar.** TX do módulo no pino 10, RX no pino 8, 3,3 V
  e massa. Uma primeira tentativa deu zero tramas — cabos nos pinos errados,
  corrigido à vista.
- **Fix obtido e estável.** Ao fim de ~16 s de arranque quente: estado `A`,
  qualidade `1`. Ao fim de treze minutos: **8 satélites, HDOP 1,05**, e
  **2 600 tramas sem um único checksum mau**.
- **Dispersão medida com o receptor parado durante 10 minutos** (597 fixes,
  guardados em `logs/gps_dispersao.csv`):

  | | valor |
  |---|---|
  | caixa | **31,4 m N-S × 4,3 m E-W** |
  | raio mediano | 8,3 m |
  | raio a 95 % | 18,7 m |
  | raio máximo | 19,9 m |
  | satélites | 5 a 8 |
  | HDOP | 1,05 a 2,77 (591 de 597 abaixo de 2,5) |

#### O que a dispersão diz
**A assimetria é o resultado, não o número isolado.** Trinta e um metros num eixo
e quatro no outro não é ruído — ruído seria redondo. É deriva, e numa direção só.

E contrasta com o curto prazo: entre as 20:44:07 e as 20:44:16 a posição andou
**31 cm em norte-sul e 40 cm em este-oeste**. Ou seja, o receptor é preciso ao
segundo e arrasta-se ao longo dos minutos. Precisão boa, exatidão a prazo má — o
retrato de metade do céu tapada por uma parede, com os satélites todos do mesmo
lado e sinal a ressaltar no edifício.

**Os 6 fixes com HDOP acima de 2,5 foram filtrados pela política, e não é aí que
está o problema.** A deriva acontece com HDOP de 1,05. O filtro faz o seu
trabalho e mesmo assim não protege disto — é informação útil sobre os limites do
critério que escolhemos.

**Medição feita a um parapeito, e portanto pessimista.** Água aberta é o melhor
ambiente que um GPS pode ter: céu inteiro, zero reflexões de edifícios. Estes
15–20 m ficam registados como **limite superior provisório**, a refazer no local
com o barco montado antes de fixar o raio de chegada e a tolerância do ponto de
regresso.

#### Dois defeitos na ferramenta, ambos meus
- **Contador único a mentir.** O `gps_bench` contava como "rejeitada" qualquer
  trama que não produzisse posição — e num arranque a frio *nenhuma* produz,
  além de que `GSA`, `GSV` e `VTG` nunca produzem por não serem dos tipos que
  interessam. A heurística via 100 % de rejeição e anunciava "baud errado" com a
  cablagem perfeita. Passaram a ser **quatro contadores**: `checksum mau` (única
  coisa que aponta para ligação), `sem fix` (trama íntegra sem posição — normal),
  `recusadas` (fix que falhou nos critérios) e `aceites`.
- **Dois leitores da mesma porta.** O mostrador de tramas cruas (`--cru`) lia a
  porta por sua conta, antes do `poll()`. Ficava com as tramas boas e o contador
  só via as sobras: o ecrã mostrava `ok $GPRMC ... A ...` com posição válida
  enquanto a linha de estado dizia `aceites 0` e o fix envelhecia até 9 s. O
  `poll()` passou a aceitar um observador (`on_line`) e o mostrador passou a
  observar em vez de consumir.
- Cinco testes novos, dois deles a reproduzir exatamente estes dois defeitos.
  **Total: 153 testes em Python e 182 verificações em C++.**

#### Problemas / limitações
- **O rumo continua sem existir.** A placa nova ainda não chegou.
- O `max_stale_s=2,0` do `RealPosition` é pouca folga para um módulo a 1 Hz:
  basta perder uma mensagem e está no limite. Hoje o que o disparou foi o
  defeito dos dois leitores, mas o número merece ser revisto com dados reais.
- O tempo até ao primeiro fix medido (1 s no script da dispersão, 16 s no
  `gps_bench`) **não é um TTFF a frio** — o módulo já estava fixo. O TTFF a frio
  fica por medir.
- A dispersão foi medida sem o barco montado e sem a eletrónica toda a
  trabalhar ao lado da antena. Falta saber quanto é que o próprio barco piora
  isto.

#### Resultado do dia
- **O primeiro sensor do projeto está validado com números medidos**, e não com
  datasheets: o GPS lê, fixa, e a qualidade do fix é conhecida.
- A ferramenta de diagnóstico passou a dizer a verdade — o que, num dia em que
  ela mentiu duas vezes, vale tanto como o sensor.

#### Lições aprendidas
- **Um contador que agrega causas diferentes é um alarme falso à espera de
  acontecer.** "Não deu posição" tinha quatro causas com remédios opostos, e
  juntá-las fazia um arranque normal parecer avaria de cablagem. A regra que o
  projeto já tinha escrita para os alarmes vale igual para os contadores: um
  número que dispara quando não se passa nada ensina a ignorá-lo.
- **Observar não pode consumir.** Duas leituras da mesma fonte fazem cada lado
  ficar com metade — e, pior, a metade que interessa tende a cair no lado que só
  mostra. É a terceira vez que este projeto tropeça na mesma família de
  problema: o ack do STOP lido de um buffer com restos, a trama mais recente
  contra a mais antiga, e agora isto.
- **Ferramentas de diagnóstico precisam de testes como o resto.** Os dois
  defeitos de hoje estavam em código escrito para ajudar a encontrar defeitos —
  e ambos apontaram o dedo ao hardware, que estava bom. Uma ferramenta que mente
  custa mais do que a ausência dela.
- **A forma do erro diz mais do que o tamanho.** Trinta metros de dispersão
  parecem um mau receptor; trinta por quatro dizem "parede a tapar metade do
  céu". A geometria do erro apontou a causa que o valor sozinho escondia.

#### Próximo passo
- Repetir a dispersão a céu aberto, para separar "é o módulo" de "era a janela".
  Não urgente: o número que conta é o do local, com o barco montado.
- Montar os três divisores 10k/2k e os canais de tensão do ADS1015, que já está
  provado estável no barramento.
- Quando a placa do BNO055 chegar: se for a da Devantech, **fechar o link de I2C
  antes de a ligar**.

### 2026-09-17 (o GPS entra no sistema, e três defeitos na costura)

O GPS estava validado desde o dia 15, mas só existia dentro do
`gps_bench`. Hoje passou a ser um sensor do processo: o `main.py` lê-o em
todos os estados, grava o ponto de regresso a partir dele e sabe o que
fazer quando ele se cala. O rumo continua parado à espera da placa.

#### Trabalho realizado
- **`--gps` no `main.py`.** Constrói o `RealPosition` na porta do NEO-8M
  e, se a porta não abrir, **sai com código 2 em vez de continuar**.
  Continuar seria correr um sistema diferente daquele que foi pedido,
  com o barco sintético a fazer de posição e ninguém a dar por isso.
- **Posição registada em todos os estados, não só em NAV.** Cada sessão
  de bancada passa a deixar lat, lon, satélites, HDOP, idade do fix e
  origem da trama no CSV, a 1 Hz. A dispersão do dia 15 precisou de um
  script à parte; a próxima sai do registo normal.
- **Política de perda de posição (`PositionWatch`).** Fecha o buraco que
  o docstring do `RealBoat` assinalava desde que foi escrito. Três ciclos
  seguidos sem posição e a missão aborta: STOP confirmado e DISARMED.
  Durante a tolerância a propulsão vai a **zero** e o heartbeat continua
  — o barco fica parado e comandável, em vez de parado pelo failsafe ou a
  andar sem saber para onde. **Latching**, como a trava do ESP32 e a
  guarda de bateria: o GPS a voltar a si não recomeça a missão.
- **Ponto de regresso (`control/return_point.py`).** Média de fixes
  validados numa janela deslizante, gravado no ARM, nunca reescrito. Sem
  ele, com `--gps`, o ARM é recusado. Fecha em código o que o README já
  anunciava como decidido.
- **Missão derivada de uma origem.** Os waypoints deixaram de ser
  coordenadas escritas à mão e passam a ser deslocamentos em metros a
  partir de um ponto. Com GPS, esse ponto é o de regresso. Waypoints
  absolutos só faziam sentido enquanto a origem também era inventada.
- **`--esp32-port`.** Fecha o item que estava em aberto desde o dia 15: a
  porta do ESP32 pode agora ser um nome estável de `/dev/serial/by-id/`
  em vez de um `/dev/ttyUSB*` que troca de número entre arranques.
- **`tools/system_bench.py`**, novo. Ensaia o processo **inteiro** contra
  dois pseudo-terminais: um debita NMEA e faz de NEO-8M, o outro responde
  ao STOP e faz de ESP32. Percorre ARM cedo demais → ARM a sério → NAV →
  GPS a calar-se, e verifica dez coisas. Sem hardware nenhum.
- **186 testes em Python** (eram 153), 182 verificações em C++, e as dez
  verificações de ponta a ponta.

#### O defeito que valeu o dia
O `RealBoat` tinha `SYNTHETIC = False` **fixo na classe**. Foi escrito
quando se assumia que um `RealBoat` só se construía com dois sensores
reais — e hoje a primeira coisa que se quis fazer foi exatamente o
contrário: GPS real com rumo sintético, para o GPS entrar no sistema sem
esperar pela placa nova.

Nessa combinação o `False` mentia. O `nav_guard()` via uma fonte "real",
concluía que não havia nada de sintético no conjunto e devolvia
`NAV_COM_MOTORES` — **motores reais autorizados a seguir um rumo
inventado**, que é precisamente o caso que o `nav_guard` existe para
impedir. A guarda estava certa; a fonte é que lhe mentia na resposta.

Passou a ser calculado: `SYNTHETIC` é verdadeiro se **qualquer** das
fontes o for, e uma fonte que não se declara conta como sintética — a
mesma regra que o `nav_guard` já aplicava ao conjunto, agora também
dentro de cada fonte composta.

#### Três defeitos na costura, todos apanhados pelo ensaio
Nenhum dos três aparece em testes unitários, porque nenhum deles vive
dentro de uma peça. Vivem entre peças.

1. **Tramas RMC não trazem satélites nem HDOP.** O registo formatava-os
   com `:.2f` e rebentava com `TypeError` assim que o último fix aceite
   viesse de um RMC. Os testes unitários do `RealPosition` cobrem RMC; o
   código que *escreve* o RMC no log é que era novo. Passou a distinguir
   "não medido" de zero, e a escrever `n/d`.
2. **O ponto de regresso ficava gravado por um ARM recusado.** A
   verificação tinha de vir antes de se destravar a propulsão — condição
   mais barata falha primeiro —, mas eu estava a **gravar** aí. Um ARM
   recusado por falta de série deixava o ponto fixado num sítio onde o
   barco nunca chegou a estar armado, e como o ponto não se reescreve,
   ficava assim para a sessão inteira. Separou-se `check()` de
   `record()`: pergunta-se antes da trava, grava-se depois de ela
   confirmar.
3. **A mensagem de erro presa no arranque a frio.** Com o GPS calado, o
   ecrã dizia `sem posição: ainda sem leituras` — o motivo da última
   recusa *por critério*, que nunca foi atualizado porque nada tinha sido
   recusado. Silêncio e recusa são defeitos com remédios opostos. O
   `motivo_sem_fix()` passa a olhar para a idade do fix e a dizer "módulo
   calado".

#### Decisões técnicas
- **`max_stale_s` de 2,0 para 2,5 s.** A 1 Hz, os 2,0 s não toleravam uma
  única mensagem perdida: com uma falha, o fix seguinte chega
  *exatamente* ao limite. 2,5 s toleram uma perda com 0,5 s de folga.
- **E o que esse número custa, escrito em vez de escondido:** a 3 m/s,
  2,5 s de posição velha são **7,5 m de incerteza — quase o dobro do raio
  de chegada de 4 m**. Não há valor de `max_stale_s` que resolva isto. Com
  o módulo a 1 Hz, o raio de chegada **não pode ser apertado abaixo do
  orçamento de idade**, por muito bom que seja o fix. O remédio é subir a
  cadência do módulo (o NEO-8M faz 5 Hz por `UBX-CFG-RATE`), e isso passa
  a ser **condição para apertar o raio de chegada**.
- **Tolerância de três ciclos, não um.** Abortar à primeira falha seria um
  alarme a disparar quando não se passa nada — a mesma lição dos
  contadores do `gps_bench`, e um alarme desses ensina-se a ignorar.
  Orçamento total de silêncio: 2,5 + 3 × 0,2 = **3,1 s**, e a tolerância
  (0,6 s) cabe folgadamente debaixo do failsafe de ~1 s do ESP32, portanto
  as duas camadas encadeiam-se em vez de competirem. Há um teste só para
  proteger essa ordem.
- **Dispersão máxima do ponto de regresso: 5 m, provisória.** Sai da
  dispersão de curto prazo medida ao parapeito (~30 cm em 10 s), que é o
  melhor número que há hoje. Fica a refazer em água aberta, tal como o
  raio de chegada.
- **O ARM exige ponto de regresso, o NAV exige-o gravado.** É a mesma
  regra que já vale para a trava: não se anuncia ARMED sem saber se a
  propulsão está destravada, e não se arma sem saber para onde é que o
  barco volta. Sem `--gps` a condição não existe — na bancada, sem posição
  nenhuma, exigi-la só impediria trabalho.

#### Problemas / limitações
- **O rumo continua sem existir.** Com `--gps` e rumo sintético, o
  `nav_guard` devolve `NAV_RECUSADO` sem `--sim` — correto, e é isso que
  limita o NAV a observação até a placa chegar.
- **Com o receptor parado, a missão nunca conclui.** A posição real não se
  mexe, a distância ao waypoint fica nos 40 m para sempre. É o
  comportamento certo para um receptor parado, mas quer dizer que
  `--gps --sim` é um modo de observação e não uma simulação de missão.
- **`bearing_deg` devolve 360,0 em vez de 0,0** quando o ângulo dá um
  negativo minúsculo (`-1e-14 + 360`, e o módulo não o apanha). Cosmético,
  anterior a hoje, apareceu no ensaio com o barco sintético. Fica
  anotado.
- **Nada disto foi ensaiado com o GPS verdadeiro.** O `system_bench` prova
  a lógica da costura, não a cablagem. O próximo passo no Pi é correr
  `main.py --gps --sim` com o NEO-8M mesmo ligado.
- O ponto de regresso é gravado, e **ainda não é usado para nada**: não há
  modo de regresso. Gravá-lo primeiro é deliberado — a guarda de bateria
  e a perda de rumo vão precisar dele, e o ponto tem de existir antes de
  haver quem o consuma.

#### Lições aprendidas
- **Um valor por omissão escrito numa classe é uma suposição sobre como
  ela vai ser usada.** O `SYNTHETIC = False` do `RealBoat` estava certo
  para o mundo em que foi escrito, e ficou errado no dia em que o BNO055
  avariou e a configuração possível passou a ser meia real. A suposição
  não estava escrita em lado nenhum; estava embutida num literal.
- **Os testes unitários cobrem as peças; os defeitos de hoje estavam
  todos entre elas.** RMC sem HDOP, ponto gravado por um ARM recusado,
  mensagem presa no arranque a frio — três defeitos, nenhum deles dentro
  de uma função, todos apanhados na primeira vez que o processo inteiro
  correu contra hardware falso. Foi barato: dois pseudo-terminais.
- **A ordem entre verificar e gravar não é detalhe.** Verificar cedo
  (falhar barato) e gravar tarde (só o que aconteceu) são requisitos
  diferentes, e colapsá-los num único `record()` fez o ponto de regresso
  ficar preso a um ARM que nunca existiu.
- **É a quarta vez que este projeto tropeça na mesma família de
  problema**: uma informação lida de um sítio que não é o que se pensa
  (ack do STOP num buffer com restos, trama mais recente contra a mais
  antiga, dois leitores da mesma porta, e agora o motivo do erro vindo do
  contador errado). Vale a pena tratar isto como padrão e não como azar.

#### Próximo passo
- **No Pi:** `git pull`, e correr `main.py --gps --sim` com o NEO-8M mesmo
  ligado. Ver o ponto de regresso a gravar-se com fixes verdadeiros e
  confirmar que a dispersão da janela passa o critério dos 5 m ao ar
  livre.
- **Subir a cadência do NEO-8M para 5 Hz** (`UBX-CFG-RATE`). É o que
  desbloqueia apertar o raio de chegada, e até lá os 4 m ficam em dívida.
- Montar os três divisores 10k/2k e calibrar os canais de tensão do
  ADS1015. É o que falta para a guarda de bateria deixar de ser teoria.
- Quando a placa do BNO055 chegar: se for a da Devantech, **fechar o link
  de I2C antes de a ligar**.

### 2026-09-17 (sessão 2 — decisão: não há regresso por estima sem GPS)

Pergunta levantada a seguir à integração do GPS: em vez de ficar parado
quando perde o sinal, o Pi não podia inverter o sentido e refazer o
percurso ao contrário até apanhar posição outra vez? Fica registada aqui
porque a resposta é não, e porque daqui a três meses a pergunta volta.

#### O que guiaria o retrocesso
Refazer o caminho ao contrário exige saber o caminho, e sem GPS isso é
estima: rumo × velocidade integrados no tempo. O barco **não tem sensor
de velocidade nenhum** — a velocidade seria assumida a partir do impulso
— e o rumo viria de um magnetómetro dentro de uma caixa ao lado de dois
brushless e de LiPos. É o sensor menos fiável do sistema a comandar a
manobra, sem nada com que o confrontar, porque o que o confrontava era
exatamente o GPS que falhou.

Ordens de grandeza, para não se discutir isto a olho:

| erro | efeito em 150 m |
|---|---|
| 5° de rumo | 13 m de desvio lateral |
| 10° de rumo | 26 m |
| 10% na velocidade assumida | 15 m ao longo da rota |
| corrente de 0,3 m/s (ida + volta de 300 m) | ~30 m, e **não cancela** |

A corrente merece nota à parte: ao refazer a sequência de comandos ao
contrário, ela continua a empurrar para o mesmo lado no referencial do
fundo. O erro da ida **soma-se** ao da volta em vez de se anular.

#### O argumento que fecha a questão
**O erro do GPS é limitado; o da estima não é.** A dispersão medida a 15
de setembro — 15 a 20 m no pior cenário possível, com metade do céu
tapada — não piora com o tempo. Um estimador cego começa em zero e cresce
para sempre. Trocar um erro limitado por um ilimitado é mau negócio,
mesmo que nos primeiros trinta segundos pareça melhor.

#### Não se sabe porque é que o GPS falhou
As causas têm remédios opostos e o sistema não as distingue:

- avaria do receptor ou da cablagem → o barco está onde pensa, andar era
  aceitável;
- antena tapada, multipath, reflexões → talvez;
- **entrou água, capotou, a eletrónica está a morrer** → o barco não está
  em estado de executar nada, e mandar impulso durante dois minutos só
  espalha o estrago e afasta-o de quem o vai buscar.

O único caso em que mexer é catastrófico é indistinguível dos outros. É a
mesma lógica já escrita na guarda de bateria — "ficar cego conta como
motivo para regressar" — só que aqui aponta ao contrário: ficar cego é
motivo para **não** andar.

#### O rádio torna o retrocesso desnecessário exatamente onde seria seguro
Quatro casos:

| | rádio a funcionar | rádio em baixo |
|---|---|---|
| **GPS em baixo** | o operador leva-o a casa à mão — melhor do que qualquer retrocesso autónomo | duas falhas independentes ao mesmo tempo ⇒ causa comum (energia, água). O pior momento possível para andar |
| **GPS bom** | operação normal | já é caso de abortar |

O retrocesso autónomo só ajudaria no canto superior esquerdo, e aí o
operador faz melhor. **A condição que o tornaria seguro — haver rádio — é
a mesma que o torna dispensável.**

#### O que a ideia tem de certo, e que fica para fazer
- **"Parado" não é "quieto".** Um catamarã à deriva com 0,3 m/s de
  corrente anda 180 m em dez minutos. Vender o STOP como "fica onde está"
  seria mentira, e o log tem de dizer isto quando descrever o
  comportamento.
- **Vale a pena CALCULAR a estima; não vale a pena ANDAR sobre ela.** Um
  estimador a correr em paralelo com o GPS, enquanto o GPS é bom, dá duas
  coisas de graça: (1) mede-se o erro da estima contra o GPS em contínuo,
  no barco verdadeiro e na água verdadeira, e sai um número em metros por
  minuto; (2) quando o GPS cai, o barco sabe dizer "último fix bom aqui,
  palpite ali, a crescer a X m/min", que se transmite por rádio e serve
  mesmo para uma busca.
- Isto transforma a pergunta em aritmética: se a estima for boa a 5 m em
  três minutos, o retrocesso passa a ser discutível com dados; se der
  80 m, nunca foi boa ideia. É a política que o projeto já segue — números
  de medição, não de datasheet.
- **A resposta real a "como recupero o barco sem GPS" é telemetria, não
  autonomia.** Saber onde ele está bate adivinhar para onde deve ir.

#### Decisão
- O comportamento em caso de perda de posição **mantém-se**: tolerância
  curta, depois STOP e DISARMED, latching.
- Fica em aberto, para registar na arquitetura como **OPEN-014**: estima
  como **observador**, nunca como atuador — a correr em paralelo com o
  GPS, com o erro medido contra ele e registado no CSV.
- A questão do retrocesso só se reabre quando existirem as três coisas ao
  mesmo tempo: rádio, rumo calibrado, e o erro da estima **medido**. Até
  lá não há nada para decidir, só para especular.

#### Lições aprendidas
- **Autonomia completa não se ganha acrescentando comportamentos de
  recuperação.** Ganha-se tendo sensores independentes que cheguem para
  que uma falha isolada deixe o estado ainda confiável. Uma manobra que
  age sobre uma estimativa única e não verificável *reduz* a segurança com
  aparência de a aumentar — e essa aparência é que é perigosa, porque
  passa em revisão.
- **A condição de segurança e a condição de utilidade eram a mesma.** Foi
  o argumento decisivo e não veio de contas: veio de perguntar "o que é
  que tem de ser verdade para isto ser seguro?" e reparar que a resposta
  era a mesma coisa que tornava a funcionalidade inútil. Vale a pena fazer
  esta pergunta antes das contas, e não depois.
- **A ordem de prioridades do projeto já tinha a resposta.** O
  kill-switch remoto é obrigatório antes de qualquer ensaio sem corda, e
  já se recusou um segundo IMU por vir antes do rádio. Construir
  recuperação autónoma antes do rádio invertia exatamente a mesma regra.

### 2026-09-20 (decisão: fundo dos alojamentos sobe de z=45 para z=80)

Revisão do blueprint e do CAD antes de o marceneiro cortar o contraplacado.
A revisão em si correu bem — o modelo v6_4 não tem colisões, os 87 sólidos
estão mapeados e tudo o que vai na caixa IP66 cabe lá. O que não está bem é
o orçamento de massa, e ele decide uma cota que vai ser cortada em madeira.

#### O problema
O blueprint põe o fundo dos alojamentos das baterias a **z=45**, descrito
como «6 mm acima da linha de água estática», com a WL a 39 mm. Esses 39 mm
saem de uma massa de **6,2 kg** que a própria folha marca como estimativa —
*«PESAR antes de cortar»*.

O `verify_concept.py` no v6_4 dá **11,63 kg**, o que pela área de flutuação
implícita (0,159 m²) daria uma WL de **73 mm** — 28 mm acima do fundo do
alojamento.

Refazendo as contas com o material que está mesmo na lista de compras —
**okoumé**, ~430 kg/m³, e não contraplacado genérico a 650 — um casco
completo (pele + XPS + epóxi + proa em fibra) dá-me ~0,96 kg, contra os
2,2 kg que a tabela assume. Total revisto: **~7,4 kg, WL ≈ 47 mm**.

**Três estimativas — 6,2 / 7,4 / 11,6 kg — e nenhuma foi pesada.** As WL
correspondentes são 39 / 47 / 73 mm. O fundo a z=45 está acima da primeira
e abaixo das outras duas.

#### Porque é que isto importa, já que o alojamento é selado
Não é hidrostática: 2 mm de coluna de água são ~20 Pa, não é nada. O
argumento é o da **consequência de uma falha do forro**, e tem duas partes
que não são óbvias:

1. **A linha de água estática não é o nível real.** Com o caimento à popa
   (x_G 469 contra LCB 456), ondulação e a esteira do próprio barco, o nível
   contra o costado anda bastante acima do estático em andamento.
2. **O respiro obrigatório trabalha contra nós neste cenário.** A regra 18.4
   — LiPo nunca em volume estanque — obriga aos 2 entalhes de 2 mm no
   rebordo, e está certa. Mas significa que o alojamento está aberto à
   atmosfera pelo topo: se o forro ceder por baixo, a água sobe até igualar
   o nível exterior e fica lá. Um compartimento estanque criaria uma bolha
   de ar que limitaria a entrada; este não pode, por construção.

Somando a ausência de sensor de sentina: com o forro acima da água, uma
falha dá um alojamento húmido que se descobre ao abrir a escotilha; abaixo
dela, dá um alojamento cheio com LiPos lá dentro e nada que avise.

E o forro não é uma junta que se inspecione — é epóxi sobre topo de
contraplacado de 3 mm, num compartimento que se abre a cada saída e por onde
se arrasta uma bateria numa fita. Falha por abrasão, e falha invisível.

#### A cota nova: z = 80
Escolhida para ser robusta às três estimativas em vez de depender da que
ainda não foi medida:

| massa | WL | margem com fundo a 80 |
|---|---|---|
| 6,2 kg (blueprint) | 39 | 41 mm |
| 7,4 kg (revista) | 47 | 33 mm |
| 11,6 kg (CAD) | 73 | 7 mm |

Custo da subida, verificado no corte A-A da folha 3/5: o alojamento é um
**poço aberto até ao convés** — a LiPo assenta no fundo e tem espaço livre
por cima. Subir o fundo só torna o poço menos fundo, não colide com nada.

- topo da bateria passa de z=80 para z=115; face inferior do convés a ~143,
  sobram **28 mm** de poço para a patilha de webbing (que é o que tira a
  bateria — a folga lateral de 5–7 mm nunca permitiu fazê-lo com os dedos);
- z_G sobe ~5 mm (1,10 kg de LiPos a subir 35 mm num barco de ~7,4 kg).
  Irrelevante num catamarã com 350 mm de boca;
- o XPS por baixo do alojamento passa de 39 para 74 mm — quase o dobro de
  espuma sólida debaixo das baterias, que é o melhor sítio para a ter.

#### Defeitos encontrados na tabela de massas do verify_concept.py
- **`longarina_re` a 0,35 kg cada.** Uma ripa de 370×20×10 em pinho pesa
  0,037 kg. É um ponto decimal, e as quatro longarinas inflacionam o total
  em ~0,7 kg. O mesmo na `longarina_proa` (0,08 contra ~0,0045).
- **Cascos a 2,2 kg** com densidade de contraplacado genérico. A lista de
  compras diz okoumé. Por corrigir junto com as densidades reais
  (okoumé 430, pinho 500, XPS 30 kg/m³).

#### Problemas / limitações
- **O blueprint não tem gerador no repositório.** Todos os outros artefactos
  gerados deste projeto têm o script commitado — os procedimentos, o CAD, o
  SVG de implantação. O blueprint é um PDF sem fonte. Enquanto assim for,
  esta alteração vive só aqui no log e não no desenho que vai para a
  bancada, que é exatamente o sítio onde ela é precisa. **Fica como
  OPEN-016.**
- A cota de 80 continua a assentar em estimativas. A pesagem mantém-se como
  passo 1 e pode ainda mexer nisto.
- Parte superior do poço (acima dos 50 mm forrados) fica em XPS sem forro,
  com a bateria a passar por lá a cada saída. Por confirmar se é mesmo assim
  no desenho ou se é leitura minha do corte.

#### Outra decisão que fica em aberto, e é da mesma urgência
**O motor não tem acesso nenhum.** Escotilhas em X 248,5–433,5 (baterias),
cobertura do ESC em X 690–785, motor em X 630–700 — e a travessa T3 assenta
mesmo por cima, em X 640,5–685,5. Só os últimos 10 mm do motor caem sob a
abertura do ESC. É um motor arrefecido a água, com camisa e duas ligações de
tubo. E a longarina de convés de ré corre em X 430–800, Y ±107–127, portanto
uma escotilha sobre o motor atravessa-a a meio do vão — é decisão de
estrutura, não de montagem, e tem de estar no desenho antes do corte.

#### Lições aprendidas
- **Uma margem de projeto vale o que valer o número de que foi subtraída.**
  Os «6 mm acima da linha de água» eram uma margem perfeitamente razoável
  sobre uma WL que ninguém mediu. A margem não estava errada; o que estava
  por baixo dela é que não tinha chão.
- **Uma regra de segurança pode remover uma proteção acidental.** O respiro
  obrigatório dos LiPos elimina o efeito de bolha de ar que limitaria a
  entrada de água num alojamento furado. As duas regras estão certas; o que
  não existia era a leitura conjunta delas.
- **O documento mais importante da construção é o único sem fonte.** Não se
  deu por isso enquanto não foi preciso alterá-lo — que é sempre quando se
  dá.

#### Próximo passo
- **Pesar**, e é o passo 1: o que já existe em componentes, e um bocado de
  okoumé de 3 mm de área conhecida para tirar kg/m². Com isso a WL deixa de
  ser palpite.
- Decidir a escotilha de acesso ao motor antes de levar os desenhos.
- Sensor de água na sentina de cada casco, como **OPEN-015**: o circuito de
  arrefecimento mete água sob pressão dentro do casco e nada a deteta.
- Ensaio dos ESCs e motores **desacoplados do jato** — a seco, com camisa de
  arrefecimento vazia, só impulsos curtos a baixo regime. Confirmar sentido
  de rotação antes de acoplar.

### 2026-09-25 (pesagem dos componentes, propulsão e ponto de situação)

Primeira pesagem real. Os componentes pesaram-se; a estrutura ainda não —
falta o bocado de okoumé de área conhecida. Pelo caminho: loop key e
fusível soldados para o primeiro ensaio de ESCs e motores.

#### Pesagens (balança, por unidade)
| item | g | nota |
|---|---|---|
| motor + waterjet (conjunto) | 107 | **o motor e o jato são uma só peça** |
| ESC | 45 | |
| fusível do ESC | 19 | |
| bateria de propulsão 3S 5000 | 328 | só existe uma; a segunda compra-se com o casco |
| bus bar | 82 | |
| cabos + conectores | 160 | |
| eletrónica | 450 | |
| caixa IP66 | 306 | |

Contando dois de tudo o que é por casco: **não-estrutura ≈ 2,0 kg**. O CAD
assumia 3,20 kg para os mesmos itens. Tudo veio mais leve — e a propulsão
muito mais: o CAD tinha 0,69 kg por lado (motor 0,32 + jato 0,35 + veio
0,02), o real são **0,107 kg**, 6,4× menos. A caixa IP66: 306 g contra 900.
As baterias: 656 g contra 1100. Faltam só os servos dos bocais (gramas).

#### O que isto faz às contas
- **Massa total entre 5,3 e 10,4 kg**, conforme a estrutura seja a minha
  estimativa com okoumé (3,3 kg) ou a da tabela do CAD (8,4 kg). WL entre
  **33 e 65 mm**. Os 5 kg de incerteza estão agora **todos na estrutura**.
- **O fundo dos alojamentos a z=80 aguenta as duas pontas** (47 mm de margem
  no caso leve, 15 mm no pesado). Decisão de 09-20 validada com pesos reais.
- **O caimento pode trocar de sinal.** Tirar ~1,17 kg de propulsão de uma
  zona centrada em X≈720 puxa o x_G de 469 para **~441 mm**, à frente do LCB
  (456). Caimento à proa levanta a popa e aproxima da superfície as
  admissões dos jatos (z 21–28) — é como se ventila um jato. A correção
  provável é **recuar os alojamentos das baterias** (hoje X 263,5–418,5), e
  a posição deles é cortada nos cascos. Conta provisória: assenta na massa
  de estrutura, que falta.

#### Propulsão: velocidade e o teto de 30%
- Estimativa grosseira, **por medir**: 1,5–2 m/s a fundo. É a ordem normal
  para um catamarã de deslocamento de 80 cm (velocidade de casco ~1,1 m/s).
  O `SimulatedBoat` assume 3 m/s a 100%, provavelmente otimista.
- Impulso ∝ ω² e arrasto ∝ v², portanto a velocidade acompanha a
  aceleração quase linearmente: **30% ≈ 30% da velocidade máxima ≈
  0,5 m/s**. Anda — mas uma corrente de 1 nó ou vento moderado anulam-no, e
  um barco que não faz caminho contra a corrente não regressa.
- **Decisão: o teto passa a ser por fase, não um número fixo.** Bancada 30%
  (como está); água presa por cabo, mais alto, o suficiente para vencer a
  corrente; navegação livre, só com kill-switch remoto. Continua no
  firmware do ESP32, para o Pi nunca o poder ultrapassar — subi-lo é um
  reflash deliberado.
- Tensão: 3S = 11,1 V nominal, **12,6 V cheia**, ~10 V no fim. É o 12,6 que
  conta para dimensionar. Os ESCs especificam-se em células (confirmar que a
  etiqueta cobre 3S).

#### Fusível: dimensiona-se pelo fio, não pela carga
- O porta-fusíveis tem **rabicho fino**. Se for 18–20 AWG (11–16 A), um
  fusível de 30 A deixa o fio derreter antes de abrir — protege a coisa
  errada.
- A 30% com o motor desacoplado a corrente anda por **~1 A**. 30 A são
  trinta vezes isso; só abriria num curto franco.
- **Bancada: fusível de 5 A.** Abre logo numa fase trocada ou numa
  soldadura má — que é para isso que serve na primeira energização.
- **Instalação final: 30 A**, com **12 AWG** e porta-fusíveis de terminais
  aparafusados (MIDI/AMI ou ANL), não de lâmina com rabichos. Coerente com o
  ACS758-050U (0–50 A por casco).
- Fusível e loop key em série no positivo, fusível o mais perto possível da
  bateria.

#### Lições aprendidas
- **A tabela de massas estava errada em quase todas as linhas, e sempre
  para o mesmo lado.** Estimativas "com folga" somam folga em cima de folga:
  cada linha pessimista parece prudente, e o total fica a dizer que as
  baterias vão debaixo de água. Folga põe-se uma vez, no fim, não em cada
  parcela.
- **O componente mais leve mudou o problema mais pesado.** 580 g a menos à
  popa não mexem na flutuação de forma relevante, mas podem inverter o
  caimento — e o caimento decide onde se corta a madeira.

#### Próximo passo (por esta ordem)
1. **Ensaio de ESCs e motores desacoplados**, fusível de 5 A, impulsos de
   2–3 s a 10–15%. Confirmar o sentido de rotação **antes** de acoplar e
   marcar a ordem das fases. Medir a corrente (wattmeter de RC ou
   multímetro na escala de 10 A). Primeira vez que trava, failsafe, teto e
   STOP confirmado correm contra atuadores reais.
2. **Ensaio de impulso num alguidar**, jato submerso (para o arrefecimento
   ferrar), preso a uma balança de mola. Dá o impulso real e substitui a
   estimativa de velocidade por um número.
3. **Pesar a estrutura:** bocado de okoumé de 3 mm de área conhecida
   (→ kg/m²) e o XPS se já existir. Com isso: corrigir a tabela do
   `verify_concept.py` com massas medidas, recalcular x_G, e decidir
   **(a)** a posição X dos alojamentos, **(b)** confirmar z=80, **(c)** a
   escotilha de acesso ao motor.
4. **Encontrar o gerador do blueprint** (OPEN-016) e aplicar as alterações
   no desenho. Só então os desenhos vão para o marceneiro.
- Em paralelo, quando der: sessão no Pi com `main.py --gps --sim`.
- Bloqueados, sem trabalho possível: placa nova do BNO055; kill-switch
  remoto (orçamento).

#### Correção (mesmo dia): o fusível de 30 A fica
A recomendação de 5 A para a bancada partia de o rabicho do porta-fusíveis
ser 18–20 AWG, deduzido de "parece fino" sem confirmar o calibre. **É
14 AWG**, que aguenta ~30 A: o fusível de 30 A está bem dimensionado para
ele e o argumento "o fio derrete primeiro" não se aplica. Parece fino por
comparação com os cabos da bateria (10–12 AWG).

- **Condições:** confirmar o calibre (impresso, ou condutor ~1,6 mm) e que é
  **cobre, não CCA** — núcleo prateado ao raspar a ponta. Em CCA a
  capacidade cai para ~60% e 30 A passa a ser demais.
- **Os 5 A tinham um defeito próprio:** o pico de carga dos condensadores de
  entrada do ESC ao meter a loop key pode desgastar ou rebentar um fusível
  pequeno e rápido sem avaria nenhuma. E as falhas típicas de bancada
  (polaridade trocada, curto numa soldadura) são quase curtos francos, que
  os 30 A apanham.
- **O que protege o ESC na primeira ligação é medir a polaridade com o
  multímetro antes da loop key.** Polaridade invertida mata-o antes de
  qualquer fusível abrir.
- Instalação final: 14 AWG a 30 A não tem margem para corrente sustentada.
  Decide-se depois de medir a corrente a fundo.

Lição: perguntar o calibre em vez de o deduzir de uma impressão. Um
"parece fino" não é uma medição.

#### Nota (mesmo dia): o motor não se desacopla do jato
São uma só peça, portanto o "ensaio desacoplado" planeado não existe. A
seco, só impulsos de ~1 s a 10% para ver o sentido de rotação — e o próprio
failsafe do ESP32 limita cada impulso: um comando à mão dá no máximo 1 s de
rotação e depois trava. Tudo o que for mais longo, com o jato num alguidar.
Para medir corrente são precisos impulsos longos com heartbeat, e não há
ferramenta para isso: fica `tools/motor_bench.py` por escrever.

### 2026-11-10 (BNO055 novo: primeiro rumo real)

Regresso ao projeto depois de seis semanas parado. A placa de substituição
do BNO055 chegou e foi soldada; é a da **Devantech** (robot-electronics.co.uk).

#### Trabalho realizado
- **Link de I2C fechado.** A placa vem em série (115 200 8N1) e só tem os
  pinos marcados `Vcc / Rx / Tx / 0v`. O link é a pastilha redonda partida ao
  meio junto à marcação "S.18", no lado dos componentes. Fechada com uma gota
  de estanho, continuidade verificada com a placa morta, resíduo de fluxo
  limpo com álcool etílico a 96%.
- **Ligação em I2C, em paralelo com o ADS1015:** `Vcc` → 3,3 V, `Rx` → SCL,
  `Tx` → SDA, `0v` → GND. Vcc a 3,3 V e não a 5 V de propósito: o tradutor de
  níveis da placa (FXMA2102) segue o Vcc do lado do conector, e com 5 V as
  linhas iriam a 5 V no Pi. Sem pino de endereço nesta placa — fixo em 0x28.
- **`i2cdetect -y 1`: 0x28 e 0x48 fixos**, várias vezes seguidas. O barramento
  partilhado está são, ao contrário do que a placa avariada de setembro fazia.
- **Primeiro rumo real do projeto.** Calibração NDOF completa (`cal=3333`)
  feita à mão no `heading_bench`. Em repouso, estável a ~1° (troço de ~15
  leituras seguidas em 272°); a rodar, acompanha sem saltos e atravessa os 0°
  corretamente (357,9 → 3,8 → 353,8, com o erro a trocar de sinal pelo lado
  curto). O controlador e o mixer reagem como previsto, com o teto de 30%.

#### Problemas, por ordem de aparecimento
- **Quedas do barramento ao mexer na placa.** Duas sessões acabaram em
  `sem resposta do sensor` permanente, uma delas com reinício do sensor a
  meio (a calibração voltou toda a zero, gyro incluído — o BNO055 só a perde
  se perder alimentação). Sempre durante os movimentos de calibração, com a
  placa numa breadboard pequena e jumpers maus.
  **Fechado:** com jumpers fêmea–fêmea diretos ao conector da placa, ~590
  leituras numa sessão, a mexer, **zero falhas de I2C**. O defeito era dos
  cabos; a parte elétrica (pull-ups, 10 kHz) fica ilibada.
- **Um salto isolado de ~110° numa amostra:** 23 → 134 → 25 graus a 5 Hz, com
  calibração 3/3 e sem erro de I2C. Seriam ~550°/s. Causa por determinar
  (leitura corrompida ou falha momentânea da fusão). No NAV seria um golpe de
  leme de uma amostra.
- **Gyro a 0 numa sessão inteira**, com o sys a oscilar por causa disso. O
  gyro só calibra com a placa completamente parada alguns segundos; é o
  primeiro passo, e foi saltado.

#### Decisões técnicas
- **Quarentena de leituras impossíveis no `RealHeading`.** Uma leitura que
  implique rodar acima de `max_rate_dps` (180°/s por omissão) desde a última
  boa não entra; devolve-se a última boa, que é o que a falha transitória já
  fazia. É aceite se a leitura seguinte concordar com ela — duas leituras
  coerentes entre si são uma rotação real e rápida, uma leitura que não
  concorda com nada, nem antes nem depois, é o defeito. Custo: uma amostra de
  atraso num salto real. Sem referência recente (última boa mais velha do que
  `max_stale_s`) aceita sempre, para o filtro nunca ficar preso contra um rumo
  antigo depois de uma falha longa. **180°/s não é medido**; rever com dados
  da água.
- **Calibração gravada e carregada.** `save_calibration()` só grava com 3333;
  `load_calibration()` valida tudo (três offsets int16 e dois raios) antes de
  escrever no sensor, e um ficheiro mau deixa o sensor como estava. Carregar
  **não** abre o gate do `read()`: continua a exigir sys e mag a 3, que o
  sensor só volta a reportar depois de algum movimento. Encurta a calibração,
  não a dispensa — e há um teste que o fixa.
- **O ficheiro de calibração não vai para o git.** É da placa e da montagem;
  offsets de outra montagem carregados por engano dão um rumo plausível e
  errado, que é a falha que esta classe existe para não ter.
- `heading_bench`: `--guardar-cal`, `--carregar-cal`, `--taxa-max`, e aviso
  na linha quando um salto é rejeitado, com o total no fim.

#### Testes
- `test_real_heading.py`: 13 → 24. Os casos são os observados na bancada
  (23 → 134 → 25 rejeitado; 74 → 327 → 320 aceite com uma amostra de atraso),
  mais a passagem pelo zero, rotação lenta intocada, falha longa, saltos
  incoerentes seguidos, e a calibração (ida e volta, recusa de gravar
  incompleta, ficheiro mau não toca no sensor, carregar não dispensa o gate).
- Total: **197 testes Python** e o `system_bench` com 10/10.

#### Problemas / limitações
- A calibração foi feita com a placa na mão. **Não vale para o barco**: tem
  de ser refeita no tabuleiro definitivo, com baterias e motores no sítio.
- Declinação ainda a 0 e offset de montagem por medir. O rumo mostrado é
  magnético e é o da placa.
- O `RealHeading` continua fora do `main.py`; o NAV continua sintético.
- O filtro de quarentena e a persistência da calibração estão testados contra
  drivers falsos. **Nunca correram contra o sensor real** — o primeiro
  `--guardar-cal` / `--carregar-cal` no Pi é o teste que falta.

#### Lições aprendidas
- **Um defeito mecânico imita um elétrico.** Reinício do sensor, barramento
  perdido e calibração a zero eram exatamente os sintomas da placa avariada
  de setembro. A diferença estava na correlação com o movimento — e o teste
  que a separou foi trocar os cabos, não medir.
- **A placa da Devantech não aparece no barramento sem o link.** Estava
  escrito no log de 15 de setembro e foi o que poupou a noite.

#### Próximo passo
1. No Pi: `--guardar-cal` numa calibração completa (gyro primeiro, parado),
   desligar, `--carregar-cal`, e ver quanto movimento é preciso para o rumo
   voltar.
2. Teste dos 90° com a placa pousada, e uma sessão longa parada para contar
   saltos rejeitados.
3. Calibração no tabuleiro definitivo; offset de montagem e declinação.
4. Mantém-se o ensaio de ESCs e motores, e a pesagem da estrutura.

#### Ensaio no Pi e correção (mesmo dia): carregar a calibração não pede movimento
O `--guardar-cal` / `--carregar-cal` correu contra o sensor real:
- **Calibração completa e gravada.** Com o gyro primeiro (placa pousada e
  parada — na mão nunca passa de 0, o tremor chega), ~80 s desde o arranque
  até ao primeiro rumo.
- **Desligado, religado, `--carregar-cal`:** `cal=0333` na segunda leitura e
  **`3333` em ~1 s, sem movimento nenhum**. Primeiro rumo ao fim de ~1,8 s.
- Zero falhas de I2C nas duas sessões. Quatro saltos rejeitados no total
  das três sessões da noite: dois isolados com rumo contínuo antes e depois
  (o defeito, filtrado), e rotações reais confirmadas pela leitura seguinte.

**O que estava escrito acima está errado:** carregar os offsets não obriga a
movimento para o sensor voltar a reportar 3. E isso tem uma consequência que
não é só de documentação: **o gate do `read()` não protege contra offsets
errados.** O sensor confia nos offsets que recebe e declara-se calibrado.
Offsets de outra placa ou de outra montagem dariam um rumo plausível e
errado com os quatro contadores a 3 — exatamente o modo de falha que a
classe existe para não ter. Hoje a única proteção é o ficheiro não ir para o
git e viver só no Pi. Corrigidos os docstrings, o README e a mensagem do
`heading_bench`.

Fica por decidir (**OPEN-017**): como amarrar o ficheiro à montagem — uma
etiqueta de montagem gravada com os offsets e exigida ao carregar, ou uma
verificação de rumo contra uma referência conhecida antes do ARM.

#### Observação: o controlador oscila com o erro em ±180°
Com o alvo a 0° e o rumo em torno de 180°, o steer troca entre +100 e −100
de uma leitura para a seguinte (180,2 → 179,6 → 180,1). É matemática, não
ruído do sensor: o lado curto muda com décimas de grau. Na bancada é
inofensivo; no barco é dar leme todo para um lado e para o outro a 5 Hz
enquanto estiver virado ao contrário do alvo. Precisa de histerese no
sentido de rotação (manter o sentido escolhido até o erro sair de uma banda
à volta de 180°). **OPEN-018.**

### 2026-11-11 (decisões para a próxima sessão: corte independente e corrente)

Conversa de fim de noite, sem bancada. Ficam registadas para não se perderem.

#### O ESP32 encravado deixa os motores a andar (OPEN-019)
O `esp32.ino` gera os pulsos dos ESCs com o `ESP32Servo`, que usa o periférico
LEDC: o PWM é feito em hardware e **continua a sair com o último valor se o
processador bloquear**. O failsafe por timeout está no `loop()` e bloqueia com
ele. Não há watchdog de hardware ativo. Um `loop()` encravado a 30% deixa o
barco a 30%, e nenhuma camada atual o apanha — o Pi pode mandar STOP à vontade.

Antes do ensaio dos motores:
1. **Ligar o watchdog do loop** (~1 s → reinício). No reinício os GPIO voltam
   ao estado por omissão e o PWM para; o firmware já arranca travado.
2. **Medir o que o ESC faz sem sinal:** motor a 10%, tirar o fio de sinal,
   tem de parar. É esta propriedade do ESC que torna seguro o ponto 1 — e um
   ESP32 sem alimentação ou morto. Não assumir; é de catálogo até se ver.

#### Corte físico à distância: revisita a decisão de julho
Em julho rejeitou-se o corte de potência por rádio porque impediria o RTH.
Hoje não há RTH, e o argumento não pesa contra um corte de **último
recurso** que coexista com o recall por software. Proposta: recetor RC →
módulo de interruptor RC → relé (ou interruptor eletrónico) **normalmente
aberto, energizado para andar**, no positivo de cada bateria de propulsão,
sem passar pelo Pi nem pelo ESP32. Perda de sinal, falta de alimentação do
recetor ou o interruptor do rádio abrem-no. Custo estimado ~15–25 € para os
dois cascos, mais o rádio (FS-i6 ~40–50 € ou ELRS ~70–80 €; por confirmar).
Bobina ~150 mA por relé, a somar ao orçamento de energia.

Intermédio sem custo: **heartbeat do operador** por Wi-Fi (o portátil manda
sinal a ~5 Hz; sem ele ~1 s, o Pi faz STOP). Cobre a perda de Wi-Fi, não um
Pi vivo e errado. Aceitável em água calma e recuperável, com corda solta só
depois disto e do ponto acima.

#### Corrente e coulomb counting: reconsiderar antes de comprar
O ACS758 no A3 serve para corrente instantânea mas é fraco para integrar:
offset que deriva com a temperatura e se acumula, saída ratiométrica ao 5 V
sem canal para a corrigir, amostragem pontual de uma corrente com ripple de
ESC, e só um casco (OPEN-012). Alternativa: **INA228 + shunt** por casco, no
I2C — acumulador de carga em hardware, sem erro ratiométrico, endereços
configuráveis, liberta os canais do ADS1015. Contas no Pi chegam. Sem BMS: a
proteção da LiPo é carga balanceada, LVC do ESC configurado para 3S, fusível,
e guarda por tensão por célula com compensação da queda pela corrente — o
coulomb counting é para autonomia, não para proteção, porque deriva. O
aviso na interface não chega: a decisão tem de ser automática e travada,
como no `battery_guard`.

#### Próximo passo
1. OPEN-019 (watchdog + ESC sem sinal), depois o ensaio dos motores.
2. Rádio + relé quando houver orçamento; heartbeat do operador antes disso.

### 2026-11-11 (sessão 2 — revisão geral sem bancada: site, OPEN-018 e motor_bench)

Sessão de secretária, sem hardware, feita com assistência de IA sobre a pasta
inteira: site, modelos, software e plano. **Nada do que se segue tocou numa
placa.** O que foi verificado foi-o por testes sem hardware e por abrir o site
num browser; está escrito abaixo, item a item, o que isso prova e o que não.

#### Trabalho realizado
- **Site posto em dia com o projeto.** Estava parado em meados de setembro e
  já se contradizia com o README: dizia que os motores não tinham chegado (estão
  em mãos e pesados desde 25-09), 149 testes, massa de 6,0–6,5 kg «nunca pesada»,
  calado de 38 mm como número único, «nenhum leitor viu ainda o seu sensor»
  (GPS validado a 15-09, primeiro rumo a 10-11), divisores a 10k/2k2 (são 10k/2k
  desde 14-09), fusível de 40 A sem mais, e «interface web» para o operador, que
  não existe. Textos em `i18n.js`, números em `data.js`, PT e EN.
- **A secção de estado passa a ter data** (`stt.updated`). É a defesa contra a
  lição de 13-09: uma fonte atualizada por partes mente com ar de estar em dia.
- **O site deixa de chamar «watchdog» ao failsafe por timeout** e passa a listar
  OPEN-019 e OPEN-017 nas decisões em aberto. Um site que diz «watchdog» na
  semana em que se descobriu que não há watchdog era a contradição seguinte.
- **Três defeitos de apresentação, medidos no browser e não a olho:**
  (1) no telemóvel, a dica «arrasta para olhar à volta» ficava impressa por cima
  do parágrafo em três dos cinco capítulos, e o botão «repor vista» por cima da
  última linha em todos; (2) o bloco do protocolo de comando não tinha
  `white-space:pre` e as seis linhas corriam seguidas num parágrafo; (3) no
  diagrama de arquitetura as setas atravessavam as legendas e o ramo ESP32 → ESCs
  não estava ligado ao tronco.
- **O bloco do protocolo contradizia o `mixer.py`:** dizia
  `esquerdo = base − correção`, e o código faz `left = throttle + steer` com
  steer positivo a estibordo. Corrigido para a convenção do código.
- **OPEN-018, histerese em ±180° no `HeadingController`.** Dentro de uma banda de
  ±15° à volta dos 180° o controlador compromete-se com o primeiro sentido
  escolhido e mantém-no até o erro sair da banda. 8 testes novos, incluindo os
  três valores observados na bancada (180,2 → 179,6 → 180,1) e uma malha fechada
  com barco lento: sem histerese, 149 trocas de lado em 150 ciclos e rotação
  líquida nula; com ela, zero trocas.
- **`tools/motor_bench.py`**, a ferramenta que faltava para impulsos com mais de
  1 s. Abre a trava com STOP confirmado, sobe em rampa, repete o comando a 5 Hz
  e acaba sempre em STOP confirmado. Exige `--seco` (máx. 10 % e 1 s) ou
  `--submerso`. 23 testes contra um ESP32 falso que espelha a trava, o teto e o
  failsafe.
- **`system_bench` deixa de ficar pendurado** quando o `main.py` morre no
  arranque (visto num PC sem pyserial: o `open()` do FIFO bloqueava para sempre).
- READMEs: `test_nav_mode.py` faltava na lista de testes da raiz; o do site
  descrevia um workflow e uma estrutura de ficheiros que já não existem.
- Total: **228 testes Python**, 182 verificações C++, `system_bench` 10/10.

#### Decisões técnicas
- **O firmware não foi tocado.** OPEN-019 (watchdog do loop) é o próximo passo
  do plano e podia ter sido escrito hoje — mas o toolchain do ESP32 não estava
  disponível na sessão, e a API do watchdog muda entre o core 2.x e o 3.x do
  arduino-esp32. Um watchdog escrito de memória e verificado só contra os
  cabeçalhos falsos de `tools/stub/` era exatamente o que o `syntax_check.sh`
  avisa que não prova nada. Fica para uma sessão com `arduino-cli compile`.
- **A largura da banda (15°) é de secretária**, como os 180°/s da quarentena.
  Está numa constante (`FLIP_BAND_DEG`) com o aviso ao lado; zero desliga-a e
  repõe o comportamento antigo.
- **O `motor_bench` não mede corrente**, aceita-a no fim, lida do wattmeter,
  para ficar no log ao lado do impulso. Os divisores e o sensor não existem;
  inventar uma leitura seria o erro que o `power_sense` já recusa cometer.
- **Não se mexeu no aspeto do palco de abertura.** As escolhas de contraste
  estão comentadas no CSS como deliberadas; corrigiram-se sobreposições, não
  gostos.

#### Problemas / limitações
- **A histerese nunca viu o BNO055.** O caso que a motivou foi observado no
  `heading_bench`; falta repeti-lo lá: alvo a 0°, sensor virado a 180°, e ver o
  steer ficar num lado.
- **O `motor_bench` nunca correu contra a placa nem contra um ESC.** O ESP32
  falso é um espelho em Python do `motor_safety.h`; se os dois discordarem, é o
  espelho que está errado. Primeiro uso real: `--seco --pct 10 --dur 1`, com o
  procedimento de 25-09 feito e OPEN-019 fechado.
- **Os botões do visualizador 3D não foram ensaiados nesta sessão** (browser sem
  GPU: o canvas renderiza, a interação não é fiável). O palco e todas as secções
  de texto foram vistos em 1440 px e em 390 px, PT e EN, sem erros de consola.
- **A arquitetura v1.13 está atrás do log** desde setembro: não tem a pesagem,
  o z=80, o BNO055 novo nem OPEN-014 a OPEN-019. O site já diz que, onde os dois
  discordam, vale o log — mas o documento continua por atualizar.
- **O `sailsafe.glb` do site é do CAD v6.3** e mostra as baterias a z=45 e motor
  e jato como peças separadas com 0,69 kg por lado. O site diz agora que é
  assim; a geometria só se corrige depois de pesada a estrutura e decidido o X
  dos alojamentos.
- O `SAILSAFE.html` (ficheiro único) foi regenerado nesta sessão e aberto por
  `file://` sem erros. Não vai para o git: qualquer alteração futura ao site
  obriga a `cd website && node build_standalone.mjs` outra vez.
- Classificação por rever no site, deixada como estava: a potência do motor
  (300 W) e a potência combinada (600 W) estão marcadas «validado» e são números
  de catálogo.

#### Próximo passo
- Mantém-se a ordem de hoje de manhã: OPEN-019 primeiro, depois os motores.
- No Pi, antes disso: `python3 -m tools.heading_bench` com o alvo oposto ao
  rumo, para ver a histerese com o sensor verdadeiro.

### 2026-12-12 (madeira v8, simulação GPS e filme)

#### Madeira
- A lista de 8 de dezembro e o modelo v7 de 3 mm ficaram em `hardware/mechanical/archive/madeira_3mm/`. A decisão de 11 de dezembro, registada na pasta da oficina, foi usar contraplacado marítimo de okoumé de 4 mm em todas as peças de contraplacado.
- A referência para corte é `hardware/mechanical/madeira_corte_4mm/01_Lista_de_corte_4mm.pdf`. O CSV soma 96 peças, das quais 70 de contraplacado e 26 de madeira maciça. P5, TR1, TR2 e TR3 contam em dobro para colar duas camadas e formar 8 mm. O alojamento da bateria tem 165 × 62 mm livres em planta.
- Verificação do STEP montado v8 com OpenCascade. As duas cópias do STEP são idênticas. A montagem mede 804 × 350 × 252 mm com a caixa de referência. Os 73 sólidos passaram a verificação de validade. Não foram detetadas interseções volumétricas acima de 0,01 mm³ nos pares examinados com sobreposição das caixas envolventes de pelo menos 0,001 mm em cada eixo. A montagem inclui XPS e referências e representa peças coladas como conjuntos. A contagem difere da encomenda.
- Pendente a fixação da caixa IP66. As duas ripas de retenção de 160 × 20 × 10 mm estão na lista e ficaram fora da montagem. A espessura de 10 mm excede as folgas de 6,5 e 7 mm. Confirmar a solução, o aproveitamento das placas com margens e largura de corte e a montagem física antes da produção.

#### Software e simulação
- Uma leitura GPS guardada podia contar como cinco medições para definir a partida. O processo principal passou a exigir GGA com qualidade válida e a distinguir as horas UTC. Repetir a mesma hora não renova a idade da posição.
- Em Ubuntu via WSL passaram 228 testes existentes e nove novos. O ensaio completo passou 10 de 10 verificações na execução normal e 11 de 11 com o relógio do GPS congelado. Neste último, o programa recusou armar com a hora repetida, gravou o ponto após cinco medições distintas e passou a DISARMED com a última posição a 2,9 s durante a perda de sinal simulada.
- Relatório em `docs/GPS_Simulacao.md`. Registos em `docs/ensaios/2026-12-12/`. Não houve instalação no Raspberry Pi, ensaio físico nem navegação real. Faltam testar o recetor e a fila de mensagens atrasadas. A calibração por canal e OPEN-019 continuam pendentes.

#### Comunicação
- Filme de conceito, legendas e fontes guardados em `media/filme_missoes/`. A animação usa a silhueta v7 e sensores ilustrativos. Não é uma demonstração de desempenho nem um desenho de fabrico.

### 2026-12-22 (junção do trabalho local, revisão da madeira v8 e quatro defeitos de comando)

Sessão de secretária com assistência de IA. Nada foi corrido em hardware.

#### Madeira v8: o que bate certo
- As 70 peças de contraplacado cabem em 100 × 100 + 100 × 75 cm sem rodar
  nenhuma, com 4 mm de largura de corte e os +3 mm da proa.
- As medidas das peças são coerentes com o modelo. O fundo do alojamento está a
  z=80 e o motor passou a ter escotilha.

#### Madeira v8: por resolver antes de cortar P2, P4 e P5
- **O jato não tem por onde receber água.** A P2 é lisa, e no modelo há 4 mm de
  contraplacado e 16 mm de XPS por baixo da cavidade do motor. No v6.4 a
  admissão estava a z 21–28, também sem abertura no fundo.
- **O eixo do jato (z=40) fica acima da linha de água na popa.** Os 40 mm vêm do
  estudo de CG, onde estão escritos como assumidos. Com o volume do v8 e os
  componentes pesados, a massa dá 4,8 a 6,3 kg, com a linha de água a 25–34 mm
  em X=800 e cerca de 0,9° de caimento à proa (x_G ≈ 439, LCB ≈ 459).
- Falta medir no jato: distância da base ao eixo de saída, abertura da admissão,
  diâmetro do tubo e comprimento.
- A massa é uma estimativa: contraplacado a 430–600 kg/m³, XPS a 30–38 kg/m³,
  0,15 a 0,60 kg de cola e tinta. Substitui os 9,55 kg do v6.4 quando se pesar
  uma placa.

#### Software: quatro defeitos, cada um com teste
- **Propulsão a voltar sozinha.** Se o ESP32 reiniciasse em NAV, o Pi ignorava o
  aviso de trava e continuava. Uma falha curta de GPS mandava `0/0`, que abre a
  trava, e os motores arrancavam. Agora o aviso leva a DISARMED, sem mandar nada.
- **Palavras no FIFO armavam.** `parar`, `abort` e `halt` davam `a`. Agora só uma
  letra sozinha é comando e qualquer outra palavra é STOP.
- **STOP perdido no FIFO** atrás de outro comando pendente. Agora um STOP deita
  fora tudo o que estiver à espera.
- **STOP preso no teclado** quando vinha colado a outra tecla. A seta para cima
  também podia armar, porque chega como `ESC [ A`.
- O quinto defeito da revisão, a RMC a contornar o filtro de satélites, já estava
  resolvido pelo `require_gga` de 12-12.
- Total: **245 testes Python**, 182 verificações C++, `system_bench` 10/10 e
  11/11 com `--frozen`.

#### Continua em aberto
- OPEN-019 (watchdog do ESP32).
- O ensaio dos motores a 30 % foi feito e ainda não tem registo: falta percentagem,
  duração, corrente, profundidade do jato e o que fez a água de refrigeração.
- O KiCad que entrou no repositório é ainda o esquema de julho (fusível de
  100 A, bus bars, ESP32-C3, ADS1115).

### 2026-12-22 (sessão 2 — jato por fora da popa)

#### Decisão
- **O waterjet fica todo por fora do casco.** Motor e jato separam-se, o motor
  entra por dentro e os dois voltam a aparafusar-se através do furo da popa. Os
  tubos de arrefecimento atravessam o casco. Dentro ficam só o motor e o ESC.
- Consequência: a P2 não precisa de abertura e corta-se lisa. Fica sem efeito o
  que a sessão anterior dizia sobre ela.

#### O que o furo da popa tem de respeitar
- A popa tem 12 mm (P4 de 4 + P5 de 8). Se o motor encostar à madeira por dentro,
  afasta-se 12 mm do jato, e o veio e os parafusos deixam de chegar. O furo tem de
  deixar passar a frente do motor, para as duas peças se tocarem como hoje. Ø24 é
  o diâmetro do próprio motor, sem folga nem camisa.
- A admissão do jato deve ficar ao nível do fundo ou um pouco abaixo. A altura do
  furo é a distância da base da admissão ao eixo, e não os 40 mm assumidos.
- Ao baixar o eixo, a cavidade no XPS (fundo a z=20) também tem de descer.

#### Passagem de cabos: o que falta no modelo v8
- O XPS entre o alojamento da bateria e a cavidade do motor está cheio, e nenhuma
  parede do alojamento (P7, P8) tem furo. A bateria não tem como chegar ao ESC.
- Para a caixa há Ø12 por casco (convés e TR5) e Ø20 na TR4. Chega para os fios de
  sinal, não para passar conectores já montados.
- Proposta, por aprovar: canal de 30 × 26 mm no XPS por baixo da longarina, abertura
  de 30 × 25 mm numa P8 por casco, rasgos de 30 × 16 mm no convés e na TR5, e de
  40 × 20 mm na TR4.

### 2026-12-22 (sessão 3 — lista de corte R2)

- **A madeira é cortada por um carpinteiro**, por isso todas as aberturas passam a
  estar na lista. A espuma corta-se à mão, à medida, e deixa de contar para isto.
- Nova lista R2 em `madeira_corte_4mm/` (substituída pela R3 da sessão 4); a anterior foi para
  `archive/madeira_4mm_R1/`. Os contornos do contraplacado não mudaram.
- Aberturas novas ou alteradas, que substituem a proposta da sessão 2:

| Peça | Antes | Agora |
|---|---|---|
| P3 | lisa na lista: faltavam até as escotilhas | 2 × (155 × 55) para as escotilhas, 16 × 30 para os cabos, 16 × 30 para a loop key |
| P8, uma por casco | lisa | 36 × 22 |
| P4 e P5 | Ø24 a 40 mm do fundo | Ø24 a 19 mm do fundo, por confirmar; 2 × Ø8 a 70 mm, para a refrigeração |
| TR4, uma | Ø20 | 60 × 24 |
| TR5, uma | 2 × Ø12 | 2 × (30 × 16) |

- Assumido, por confirmar: Ø8 serve o tubo de refrigeração, e a posição da loop key
  (entre a T2 e a T3, do lado de fora).
- **Furo do motor: 24 mm**, medida de hoje. O centro fica a 19 mm do fundo, o
  mínimo possível: 4 do fundo + 12 de raio + 3 de madeira por baixo, na P5.
- **Falta confirmar a altura.** Se o eixo do jato estiver até 19 mm acima da base da
  entrada de água, fica assim; se estiver mais alto, o furo sobe para essa medida.
  Escreve-se em `JATO`, em `tools/lista_corte_4mm.py`; até lá a lista diz PROVISÓRIA.
- **Comprimento do conjunto motor + jato: 143 mm** (medido). Com o motor 2440 de 40 mm
  por dentro e a face da frente encostada ao jato no plano de fora da popa (X=804), o
  jato sai cerca de 103 mm: o barco passa de 804 para cerca de 907 mm de comprimento.
- As ripas de retenção da IP66 passam de 10 para 6 mm: as folgas são de 6,5 e 7 mm.
- O modelo v8 lê as aberturas da mesma tabela. Conferido: medidas e volume das
  peças iguais à lista, e passagens alinhadas entre peças (a proa só foi comparada
  com a lista anterior).

### 2026-12-23 (sessão 4 — popa redesenhada para o motor real, lista R3)

- Uma fotografia do conjunto mostrou que a R2 **não servia**. Só há 5 mm de motor com
  24 mm de diâmetro à frente; a seguir vem a camisa de água, com cerca de 32 mm. Num furo
  de 24 mm através dos 12 mm da popa, a camisa batia por dentro e o motor ficava a 7 mm
  do jato.
- **P4 (4 mm):** Ø25, só para a ponta do motor, que fica 1 mm para lá da face de fora.
- **P5 (8 mm):** recorte de 36 × 46 aberto em baixo e redondo em cima, onde entram a
  camisa e o bico da frente (virado para cima).
- **O centro sobe de 19 para 22 mm do fundo.** Quem manda na altura é a camisa: com
  32 mm, passa 2 mm acima da P2. A altura do eixo do jato deixa de ser precisa.
- Conferido no modelo: motor, camisa e bico entram sem tocar na madeira, com camisas até
  34 mm. Os 32 mm da camisa e os 5 mm livres do motor estão medidos; o bico (7) foi
  tirado da fotografia, à escala do motor.
- Montagem: tirar os parafusos, enfiar o motor por dentro, vedar e aparafusar o jato por
  fora antes de o vedante secar.
- A base do jato fica cerca de 5 mm acima do fundo do casco, 20 a 29 mm debaixo de água
  com o barco parado (linha de água calculada). **A ver no primeiro ensaio:** se aspira
  ar em andamento.
- O jato não pode ficar preso só pelos parafusos do motor: falta decidir a fixação à
  popa e a vedação do furo.
- A R2 e a R3 não chegaram à oficina e ficam só no histórico do Git.
- **Em aberto: água pelo veio do motor.** Entre a chapa onde o motor aperta e o corpo
  fechado do jato, a zona do acoplador é aberta dos lados. No uso normal fica dentro do
  casco, a seco; com o jato por fora fica na água, e o veio está 3 a 12 mm abaixo da
  linha de água calculada, com o barco parado. O vedante à volta do motor fecha o furo da
  P4, mas não o veio, que roda: a água pode entrar pelo rolamento da frente, passar pelo
  motor e chegar ao casco. Proposta: tampa estanque sobre essa zona, encostada à P4 e
  desmontável. Faltam a largura da base do jato e o comprimento da zona aberta.

#### Tampa da zona do veio (lista R4)
- Uma tampa por casco, toda em contraplacado de 4 mm: J1 (2 lados, 40 × 32), J2 (cima,
  40 × 42), J3 (trás, 34 × 32) e J4 (aro, 66 × 48, com 4 furos de 3 mm). O aro aparafusa à
  popa e a caixa é aberta em baixo, para entrar por cima do jato e poder sair.
- Por dentro tem 34 de largura e 32 de altura. O jato mede 29 de largura e 27 de
  altura (medido), por isso cabe com folga para o silicone.
- A J3 vai lisa: o recorte para o corpo do jato faz-se na montagem, com molde de cartão.
- Conferido no modelo: a tampa não toca no jato simplificado nem na popa, os parafusos
  apanham os 12 mm de madeira e as 80 peças cabem nas mesmas duas placas.
- Parafusos do aro com 12 mm no máximo, para não furarem a popa de lado a lado.
- **O carpinteiro só corta e fura, não cola.** A folha dele deixou de ter instruções de
  colagem; P5, TR1, TR2 e TR3 vão em peças soltas de 4 mm e colam-se 2 a 2 na montagem.

#### Só contraplacado de 4 mm (lista R5)
- Só há madeira de 4 mm, ou 8 com duas camadas. **As 26 ripas maciças saem da lista**, e
  não ficam tiras estreitas para cortar: o lado mais pequeno de qualquer peça é 20 mm.

| Antes | Agora |
|---|---|
| Moldura das tampas, 16 tiras de 8 × 8 | P11, 4 chapas de 153 × 53, coladas no centro das tampas |
| Longarinas 20 × 10 | L1 (170 × 28) e L2 (45 × 28), 2 camadas = 8 mm |
| 4 calços 24 × 20 × 6 e 2 ripas de retenção 160 × 20 × 6 | C1, 8 peças de 45 × 20: 4 calços e 4 encostos |

- As longarinas ficam 2 mm mais baixas e 8 mm mais largas: cerca de 70 % da rigidez das
  antigas, sem contar com a ajuda do convés e da espuma.
- A caixa IP66 desce 2 mm. Os encostos ficam ao lado da saída dos cabos, com 2,5 a 3 mm de
  folga para neopreno. Falta decidir o que prende a caixa para não levantar.
- 100 peças, todas de 4 mm, nas mesmas duas placas. Conferido no modelo: medidas iguais à
  lista, sem colisões, passagens de cabos e chave livres.

#### Um só documento para o carpinteiro (R6)
- **A madeira é uma placa de 2500 × 1250 × 4 mm**, e não as duas placas pequenas. As peças
  são as mesmas da R5.
- Plano novo: 9 tiras ao comprido da placa, cada uma cortada depois às peças. 4 mm para a
  lâmina, 5 mm livres nas bordas. Sobra uma faixa de cerca de 2500 × 518 mm.
- Lista, plano, ordem de corte e desenhos passam a estar no mesmo PDF. Cada furo tem o
  diâmetro e a posição do centro cotados no próprio desenho.
- Proa (P12, P13, P14): o PDF dá as medidas de corte, já com 3 mm a mais de cada lado, em
  vez de pedir ao carpinteiro que os some. O tracejado é a medida final.
- Conferido: 100 peças, quantidades iguais à lista, nada sobreposto, e o plano faz-se só com
  cortes de lado a lado.

#### Passagens de cabos com espaço de reserva (R7)
- Caminho decidido, todo por dentro: caixa IP66 (furada atrás) → abertura da TR4 → travessa
  do meio, que é oca → rasgo da TR5 e da P3 → casco. No convés só fica à vista o rasgo da
  chave de corte.
- As passagens crescem, para caber mais coisas no futuro. O plano da placa não muda.

| Passagem | Antes | Agora |
|---|---|---|
| Caixa → travessa (TR4) | 60 × 24 | 90 × 24 |
| Travessa → casco (TR5 e P3) | 30 × 16 | 30 × 24 |
| Bateria → resto do casco (P8) | 36 × 22 | 40 × 26 |

- Tubo de refrigeração: 5 mm por fora (medido). Os furos ficam com 8, com folga para vedar.
- **Na montagem:**
  - Furo(s) na caixa a 16 mm da base, por fora, ao centro da parede de trás.
  - Vedar à volta da abertura da TR4, entre a caixa e a travessa (folga de 6,5 mm): água que
    entre na travessa desce para os cascos. Por isso os encostos C1 de trás vão ao alto.
  - Bucins com a porca de aperto para dentro da caixa: a caixa só recua 13,5 mm antes de levar
    os encostos da frente, e um bucim normal sai mais do que isso. Confirmar com os bucins reais.
  - Deixar um fio-guia dentro da travessa antes de colar a tampa.
- Conferido no modelo: passagens livres, sem colisões, medidas iguais à lista.
- Documento em vigor: `madeira_corte_4mm/01_Corte_para_o_carpinteiro_R7.pdf`.

#### Decisões de engenharia desta fase, e porquê

**1. Propulsão por fora, motor por dentro.** O problema era meter um conjunto feito para
ficar todo dentro do casco num casco que já existia no papel.
- Alternativa posta de lado: abrir o fundo para a entrada de água do jato.
- Escolha: separar motor e jato na flange e voltar a uni-los através da popa. O fundo fica
  inteiro e o jato troca-se por fora.
- Preço: o acoplador passa a trabalhar dentro de água, com o veio 3 a 12 mm abaixo da linha
  de água calculada. Resolve-se com uma tampa desmontável, e não confiando no rolamento do
  motor como vedante.

**2. A peça real manda no desenho.** O furo de 24 mm estava certo para o motor e errado para
a montagem: atrás dos 5 mm livres há uma camisa de 32 mm. Uma fotografia e uma régua
corrigiram o que o modelo não mostrava, antes de haver madeira cortada. A altura do veio
deixou de vir de uma suposição e passou a vir da camisa: 4 (fundo) + 16 (raio) + 2 (folga)
= 22 mm.

**3. Uma só espessura de material.** Com apenas 4 mm disponíveis, as espessuras de 8 fazem-se
com duas camadas, e só onde é preciso rigidez. As ripas de 8 × 8 deram lugar a chapas: menos
peças, mais fáceis de cortar, e nenhuma com menos de 20 mm.

**4. Plano de corte pensado para a máquina, não para o menor desperdício.** O arranjo mais
apertado que se encontrou gasta 1,75 m² e obriga a muitos cortes diferentes. O escolhido
gasta 1,83 m² (mais 5 %), mas são 9 tiras ao comprido e depois cortes repetidos com o mesmo
batente. Como a placa sobra, vale mais errar menos do que poupar 0,08 m².

**5. Folga onde os erros se somam.** Só a proa leva 3 mm a mais, porque é onde várias faces
inclinadas se encontram e o erro de cada uma se acumula. O resto corta-se à medida final.

**6. Só sinal atravessa a ponte** (arquitetura de 19-07, mantida). Cada casco tem a sua bateria, fusível, chave de corte, ESC
e motor. Entre cascos e caixa passam apenas fios finos, dentro da travessa do meio, que é
oca. Menos cabos à vista, e uma avaria de potência num casco não passa para o outro.

**7. Abertura de 90 × 24 na travessa: conta antes de cortar.** Estimativa pelo lado mau: um
casco inteiro suspenso (metade de 6,3 kg), com 3 g, e a travessa do meio a aguentar tudo
sozinha.

| Grandeza | Valor |
|---|---|
| Força / momento a meio do vão | 93 N / 10,8 N·m |
| Inércia da secção (45 × 40, paredes de 4) | 139 000 mm⁴ sem abertura, 134 400 com (−3,3 %) |
| Tensão de flexão junto à abertura | 1,6 MPa |

  O okoumé aguenta tipicamente mais de 30 MPa em flexão (valor de tabela, não ensaiado). A
  abertura tira pouco porque fica a meio da altura, onde a secção menos trabalha. Não inclui
  as colagens nem o efeito local nos cantos, que por isso são redondos.

**8. Reserva para o futuro.** Alargar uma passagem antes do corte não custa nada, e depois é
refazer a peça. As três passagens de cabos cresceram entre 30 e 55 % em área.

**9. Página 3D: medir antes de mexer.** A primeira versão tinha 3,6 MB e quase não abria. A
medição mostrou 1800 pedaços desenhados sem parar e 60 000 triângulos, a maior parte em
furos de parafuso. A nova junta a malha, simplifica os furos e só desenha quando há
movimento.

| Num processador 4× mais lento | Antes | Depois |
|---|---|---|
| Tamanho | 3,6 MB | 0,26 MB |
| Tempo a abrir | 3,8 s | 0,8 s |
| Imagens por segundo | 7 | 60 |

**Por provar em água ou em bancada:** vedação da tampa do jato e da abertura da travessa,
aspiração de ar pelo jato, fixação do jato à popa e massa real da estrutura.

### 2026-12-25 (câmara, rádio LoRa e corte à distância: desenho e lista de compras)

Sessão de secretária, com assistência de IA. **Nada foi comprado, impresso,
furado ou ligado.**

#### Trabalho realizado
- Desenhada a janela da câmara para a caixa IP66, a antena LoRa e o lugar de um
  relé por casco, nas coordenadas do `SAILSAFE_madeira_v8`:
  `hardware/mechanical/eletronica_v1/`, com gerador em
  `tools/build_eletronica_v1.py`, peças a imprimir e gabarito de furação.
- Escrito `docs/Camara_radio_corte_v1.md` (ligações, regras, ensaios TEST-012 a
  TEST-017) e `docs/Lista_compras_2026-12-25.md` (preços vistos hoje).
- Verificado no modelo: nenhuma peça nova choca com o barco nem com a eletrónica
  nas posições do v6.4; o aro não entra na imagem; o barco tapa cerca de 18 % da
  imagem da câmara Wide, só em baixo, e nada acima do horizonte.

#### Decisões técnicas
- **Sem comando RC.** O barco recebe coordenadas ou direções de uma página no
  telemóvel, por LoRa de 868 MHz. Fecha OPEN-011.
- **Relés dos motores: mínimo 40 A, escolhido um de 80 A.** Os ESCs são de 40 A e
  a hierarquia da v1.12 pede fusível < relé < cabo, com relé de 60–70 A.
- **A rádio fica numa placa própria**, separada do Pi e do ESP32 dos motores.
- **Câmara dentro da caixa**, atrás de uma janela de acrílico, a gravar a bordo.
  Mantém-se a decisão de julho de não a usar no controlo.

#### Problemas / limitações
- **OPEN-020 (nova): o corte à distância passa a depender de firmware do
  projeto.** A v1.12 exigia o contrário. Compensações propostas: placa dedicada,
  watchdog de hardware, relés normalmente abertos, interruptor físico em terra e
  rearme só por ordem explícita. **Falta o Gonçalo confirmar que aceita.**
- **OPEN-021 (nova): altura da junta da tampa da caixa IP66.** A travessa T1 tapa
  os primeiros 34 mm da face de vante, e a janela só cabe se a junta estiver a
  80 mm ou mais do fundo. A medida não está registada em lado nenhum.
- O relé fica depois da XT90-S e passa a ser ele a carregar os condensadores do
  ESC. Pode colar com o tempo; medir a tensão a jusante do relé deteta-o.
- O `main.py` ainda não aceita coordenadas de fora e o rumo continua simulado,
  por isso o `nav_guard` recusa propulsão em NAV.
- A LiPo 5000 aparece neste log como única (25-09); hoje foi dito que são duas.
- A arquitetura v1.13 e o README não foram atualizados.

#### Próximo passo
- Mantém-se a ordem: OPEN-019 e o ensaio dos ESCs primeiro.
- Medir a caixa (OPEN-021), decidir OPEN-020 e só depois encomendar.

### 2026-12-25 (sessão 2 — juntar a eletrónica à madeira R7)

O desenho da câmara e do rádio foi feito no PC, que ainda tinha a madeira de 11-12. A R7
estava só no GitHub. Em vez de misturar as duas madeiras, ficou a R7 e o trabalho novo foi
posto por cima e verificado outra vez.

#### O que mudou
- A caixa IP66 e tudo o que leva dentro descem 2 mm, porque os calços da R7 têm 4 mm. O
  modelo passa a medir tudo a partir do fundo da caixa, para um calço diferente não obrigar
  a mexer em mais nada. As peças a imprimir ficaram com as mesmas medidas.
- A lista de compras da estrutura deixa de pedir ripas maciças e passa a contar com as 100
  peças da R7, os parafusos das tampas do jato e o vedante.

#### Verificado no modelo
| Verificação | Resultado |
|---|---|
| Choques entre a eletrónica e o barco R7 | nenhum |
| Folga do aro da janela sobre a T1 | 1 mm (eram 3) |
| Imagem da câmara Wide tapada pelo barco | 21 % (eram 19 % com o mesmo cálculo), só em baixo |
| Saída dos cabos por trás da caixa | livre do meio para bombordo; fusíveis e ADS1015 a estibordo |

#### Decisões técnicas
- **Não subir já a janela para recuperar os 2 mm.** Subir exige a junta da tampa a 82 mm do
  fundo, e essa medida ainda não existe (OPEN-021). Decide-se com a caixa na mão.
- **Os relés não mudam a regra dos cabos:** só passam mais dois fios finos por casco na
  travessa. A reserva deixada na R7 foi usada dois dias depois.
- **Uma só cópia de referência.** Duas conversas a trabalhar em cópias diferentes deram uma
  lista de compras para uma madeira que já não existia. Antes de começar no PC, atualizar a
  pasta a partir do GitHub.

#### Em aberto
- OPEN-020 e OPEN-021 continuam por fechar. Nada foi montado nem ensaiado.

### 2026-12-25 (sessão 3 — três bucins e um cabo de 6 fios por casco)

Sessão de secretária, com assistência de IA, em cima da R7. **Nada foi comprado, furado ou
ligado.**

#### Decisões técnicas
- **A bateria de 2200 e o seu fusível em linha ficam na caixa IP66** (Gonçalo). Saiu do modelo
  o distribuidor de fusíveis, que não existe.
- **O rasgo de 90 × 24 na TR4 fica como está.** A alternativa era fazer na madeira só três furos
  para os bucins. Quem veda é a caixa; três furos obrigavam a alinhar madeira e caixa ao
  milímetro e não deixavam passar fichas.
- **Três bucins PG9 na face de trás da caixa**, a 16 mm do fundo e a 30 mm uns dos outros. Os
  dos lados levam um cabo de 6 fios por casco; o do meio é reserva.
- **Montados ao contrário**, só com a porca por fora: entre a caixa e a travessa há 6,5 mm e a
  rosca sai 5 mm no modelo.
- **GND comum sem cabo próprio:** pelo fio preto da ficha de cada ESC, como decidido a 19-07.
- **A resistência de 10 kΩ do sense fica no casco** e a de 2 kΩ na caixa, para o fio fino não
  levar a bateria direta.

#### Trabalho realizado
- `build_eletronica_v1.py`: bucins, cabos, fusível em linha, condensador, baterias dos motores e
  fichas. `build_madeira_v8.py`: dois canais na espuma; nenhuma peça de madeira mudou (comparado
  sólido a sólido com o modelo anterior).
- Gabarito com a face de trás, imagens novas, página 3D com a eletrónica e os cabos, e imagens
  do `SAILSAFE_madeira_v8` refeitas para a R7.
- Secção 10 de `docs/Camara_radio_corte_v1.md`: ligação fio a fio, GND, canais e medidas em
  falta. Site atualizado: madeira de 4 mm, saída dos cabos, GND e estado do corte remoto.

#### Verificado no modelo
- Sem choques entre a eletrónica, os cabos e a madeira R7. Os três bucins cabem na abertura de
  90 × 24 (ocupam 82 mm).

#### Problemas / limitações
- As medidas dos bucins são típicas de PG9, não da peça comprada.
- Os canais na espuma e as posições dentro da caixa são indicativos.
- **Os servos dos bocais continuam por decidir** (estão no esquema, não no firmware). Se
  existirem, o cabo tem de ser de 8 fios.
- O interruptor estanque da eletrónica ainda não tem lugar no desenho.
- OPEN-020 e OPEN-021 continuam por fechar.

#### Próximo passo
- Medir a caixa, confirmar a continuidade do fio preto dos ESCs e decidir os servos antes de
  comprar cabo.

### 2026-12-25 (sessão 4 — três furos na TR4, bocais fixos e cabo desenhado fio a fio)

Sessão de secretária, com assistência de IA. **Nada foi comprado, furado ou ligado.**

#### Decisões técnicas
- **Lista de corte R8: a TR4 leva 3 furos de Ø20** em vez da abertura de 90 × 24 (Gonçalo). Na
  sessão 3 tinha ficado a abertura, com o argumento de que os furos tinham de acertar ao
  milímetro. O argumento era fraco: pela madeira só passa o cabo, com cerca de 7 mm de folga
  para cada lado, porque a porca do bucim fica no espaço entre a caixa e a travessa.
- **Bocais dos jatos fixos, sem servos, por agora** (Gonçalo). A manobra é só diferencial. O
  cabo fica com 6 fios e a divergência entre o esquema (SRV_E/SRV_D) e o firmware resolve-se a
  favor do firmware.
- **Cabo de alarme de 6 × 0,22 mm², com manga**, e não fios soltos entrançados: o bucim só veda
  à volta de uma manga redonda.
- **Sem ficha de 6 pinos.** O ESC já traz ficha e o módulo do relé tem bornes.

#### Trabalho realizado
- `lista_corte_4mm.py` em R8, PDF e CSV novos; R7 arquivada em `archive/madeira_4mm_R7/`.
- Modelo e página 3D com os 6 fios nas duas pontas de cada cabo; duas imagens novas.
- Secção 10 de `docs/Camara_radio_corte_v1.md` com cores, montagem passo a passo e bocais.
- Site: a manobra passa a ser descrita como só diferencial.

#### Verificado no modelo
- Só a TR4 com furos mudou na madeira. Sem choques com os cabos nem com os bucins.

#### Em aberto
- **A altura dos furos na madeira depende da caixa real** (OPEN-021). Confirmar antes de mandar
  cortar a TR4.
- Lugar do interruptor da eletrónica. OPEN-020 continua por decidir.

### 2026-12-26 (modelo 3D com cada fio, verificador das ligações e rebaixos da espuma)

Sessão de secretária, com assistência de IA. **Nada foi comprado, impresso, furado ou ligado.** A
placa de contraplacado só está acessível depois do Ano Novo; o que fazer até lá está em
`docs/Tarefas_2026-12-26.md`.

#### Decisões técnicas
- **O modelo da eletrónica passa a provar as ligações, em vez de só as ilustrar.** Na versão
  anterior os cabos entravam nas caixas e desapareciam (Gonçalo). Agora cada componente tem pontos
  de ligação com nome, cada fio começa e acaba num deles, e um programa
  (`tools/confere_eletronica.py`) confirma que nenhum fica solto, que nenhum atravessa outro, a
  madeira ou a espuma, e que nenhuma curva é apertada de mais. Um desenho convence; uma
  verificação que falha obriga a corrigir.
- **A lista de fios sai do mesmo modelo** (`Lista_de_fios.csv`: de onde, para onde, cor, secção e
  comprimento). O comprimento a cortar é o do desenho mais 10 % e 20 mm. Uma só fonte evita uma
  lista escrita à mão que deixa de bater certo com o desenho.
- **Rebaixos da espuma corrigidos.** A verificação mostrou que a tomada XT90-S e a camisa do motor
  batiam no bloco. Entraram dois cortes novos (folga da chave, lugar do motor) e saiu um furo que
  não servia para nada. Nenhuma peça de madeira mudou.
- **Proposto, por aprovar pelo Gonçalo** (não muda nenhuma ligação elétrica):
  - *Tabuleiro* com toda a eletrónica: monta-se e ensaia-se em cima da mesa, e a caixa estanque
    não leva furos no fundo.
  - *Painel do motor* com módulo, relé e ESC: o conjunto mede 150 × 46 mm e a abertura da
    escotilha 155 × 55. Uma avaria resolve-se a trocar o painel, e não de cabeça dentro do casco.
  - *Placa de ligações* com os bornes numerados como os fios do cabo de 6.
  - *Base impressa da chave de corte*: a força de a arrancar vai para o convés e não para a solda.
  - *Interruptor estanque* na face de trás da caixa, por cima da travessa do meio.
- **Página 3D: nitidez parada, rapidez a mexer.** Com madeira, metal e sombras mais realistas, um
  computador sem placa gráfica precisava de 93 a 275 ms por imagem ao rodar. A página mede o
  próprio ritmo: a rodar usa um desenho mais simples com menos pontos, e quando para faz a imagem
  completa. Continua num só ficheiro, sem bibliotecas nem internet.

#### Verificado
| Verificação | Resultado |
|---|---|
| Ligações da eletrónica | 113 fios, 72 componentes, 0 erros |
| Modelo da madeira contra a lista R8 | 27 referências, 100 peças, 0 diferenças |
| Programas do Raspberry Pi e do ESP32 | todos os testes passam; o da trava só na parte que não pede pyserial |
| Página 3D, processador 4× mais lento | abre em 1,2 s, 60 imagens por segundo |
| Página 3D a rodar, sem placa gráfica | 22 a 27 ms por imagem |
| Página 3D num ecrã de telemóvel | sem erros, nada fora do ecrã, medidas da espuma ao tocar |

#### Problemas / limitações
- **O cotovelo de entrada da camisa do motor vem virado para trás** e, medido pela fotografia, acaba
  a cerca de 1,6 mm da madeira da popa: o tubo não cabe. Tem de rodar para cima ou para a frente;
  confirmar na peça se roda sem perder a vedação. No modelo já está rodado.
- Entre o canal da bateria e o encaixe da L1 a parede de espuma tem 1 mm, e deve desfazer-se ao
  cortar. Não segura nada.
- As medidas dos componentes são de anúncio ou de catálogo. As posições dos terminais do relé são
  aproximadas.
- O percurso dos tubos de água é uma hipótese: em bancada ainda não encheram.
- A página não foi vista num telemóvel nem numa placa gráfica reais, só em simulação.
- O README e o site ainda diziam que os motores nunca tinham rodado e davam 5,3 a 10,4 kg. Ficou o
  que é verdade: rodaram a 30 %, sem corrente nem impulso registados, e a conta da madeira de 4 mm
  dá 4,8 a 6,3 kg.

#### Próximo passo
- **Medir antes de o carpinteiro cortar.** Primeiro a caixa estanque (OPEN-021), que manda na altura
  dos furos da TR4. Depois a bateria de 5000 e a tomada XT90-S, que têm de passar na escotilha
  (155 × 55) e no rasgo do convés (16 × 30). São as medidas em falta que podem estragar madeira.
- Decidir OPEN-020 antes de encomendar rádio e relés, e fechar OPEN-019 antes de qualquer ensaio na
  água.

#### Adenda: compras numa só loja
- **Borne de 3,5 mm trocado por 5,0 mm.** O do modelo não acerta na grelha de 2,54 mm da placa
  perfurada; o de 5,0 mm acerta (2 furos, 5,08 mm). O modelo 3D ainda mostra o de 3,5 mm.
- **As duas placas ESP32 têm fichas USB diferentes:** a dos motores é USB-C (Gonçalo), a de rádio é
  micro-USB. São dois cabos diferentes, e ambos têm de levar dados.
- Uma só loja com levantamento grátis (Mauser) em vez de três com portes. Lista em
  `docs/Lista_compras_2026-12-25.md`, secção 5.
- **OPEN-020 fechada: aceite (Gonçalo).** O corte à distância depende de firmware do projeto, numa
  placa de rádio separada do Pi e do ESP32 dos motores. É um recuo consciente face à regra de
  OPEN-008 (corte sem software do projeto), em troca de não haver comando RC. Compensa-se com relés
  normalmente abertos, corte após 3 s sem rádio e watchdog de hardware. Só vale depois de TEST-012 a
  TEST-016 passarem; até lá nada anda solto na água.
- Câmara pela Fnac, com cartão-oferta; o resto pela Mauser. Compra por confirmar.

### 2026-12-26 (sessão 2 — caixa medida, peças para imprimir, lista R9 e site novo)

Sessão de secretária, com assistência de IA, a partir de 21 fotografias e das medidas do Gonçalo.
**Nada foi impresso, furado ou cortado.** O Gonçalo pediu todas as melhorias propostas na sessão
anterior; as cintas da caixa são a única que continua como proposta.

#### Decisões técnicas: caixa e madeira
- **OPEN-021 fechada: a caixa mediu-se por fotografia.** O fundo tem moldada uma grelha de 19 × 27
  quadrados. Serviu de régua para endireitar uma fotografia e tirar dela a posição dos 18 pinos, com
  menos de 1 mm de erro. A parede (4 mm) e a altura dos pinos (8 mm) são do Gonçalo. No total conta-se
  com um erro de 2 a 3 mm.
- **A caixa real não era uma caixa direita.** As paredes abrem 3 a 4 graus e há uma aba saliente a
  65 mm do fundo. A janela desenhada antes, de 60 × 40, batia na aba. Foi esta a razão de não se
  mandar cortar nem imprimir antes de medir.
- **A janela encolheu, e o preço está à vista.** Na parede fica um furo de 20 mm em vez de uma
  abertura de 60 × 40, o que é mais fácil de fazer e de vedar. Mas a lente desceu 7 mm e a travessa da
  frente passou a tapar 37 % da imagem em vez de 21 %, sempre em baixo. O horizonte fica livre e a
  água vê-se a partir de cerca de 40 cm à frente da proa.
- **Cada furo existe num só ficheiro** (`tools/caixa_ip66.py`). O modelo 3D e o gabarito de furação
  leem dali. Mudar um furo num sítio e esquecer o outro deixou de ser possível.
- **A ordem do trabalho absorve o erro das medidas.** Primeiro corta-se a travessa; depois a caixa
  marca-se a lápis através dela. Os furos na madeira têm 14 mm para um cabo de 4,5, os do tabuleiro são
  rasgos, e há 4 a 5 mm de folga à volta. É mais barato do que medir melhor.
- **Lista R9.** Dois furos de 14 mm na TR4 em vez de três de 20, para os dois bucins PG7 que já havia
  (não se compram os PG9), e mais 8 peças C1. São 108 peças, da mesma placa.
- **A caixa prende-se com cintas, e não com parafusos (proposta).** Cada furo na caixa é um sítio por
  onde a água pode entrar. Duas cintas de 20 mm por cima da tampa seguram a caixa e mantêm a tampa
  fechada, e tiram-se à mão.

#### Decisões técnicas: dentro da caixa
- **Tabuleiro, e uma ponte só para os sensores.** O conversor vai por baixo do Raspberry Pi; a rádio, o
  GPS e a bússola por cima. Os espaçadores são de latão, porque o ferro perto do BNO055 desvia o rumo.
- **Peças impressas sem suportes e reguladas pela parede.** A espessura do suporte da câmara calcula-se
  a partir da espessura da parede, para a lente ficar a 1 mm do acrílico. São 7 peças, cerca de 90 g.
- **O casco de bombordo é o espelho do outro, mas as peças compradas não.** O ESC monta-se ao contrário
  a bombordo, para o positivo ficar em cima nos dois lados, e no módulo MOSFET contam os nomes dos
  terminais e não a posição. É o tipo de erro que só aparece com a bateria ligada.

#### Decisões técnicas: site
- **Uma só fonte para o 3D.** O site mostrava ainda o modelo v6.3. Agora o `sailsafe.glb` sai do mesmo
  CAD que faz os desenhos do carpinteiro e a lista de fios (`website/build_model.py`).
- **O mar deixou de ser uma fotografia.** Ondas com a velocidade que a física lhes dá
  (ω² = gk + σk³/ρ), esteira de Kelvin para dois cascos, reflexo do barco e espuma dos jatos, tudo
  calculado na placa gráfica. O site passou de 8,6 para 2,9 MB, porque saíram os panoramas.
- **Mediu-se o custo antes de publicar.** A primeira versão da água era 6 vezes mais pesada do que a
  cena antiga. Ficou 2,4 vezes mais leve sem mudar o aspeto: céu lido de um mapa em vez de recalculado
  em cada ponto, ondas numa passagem só, e resolução que baixa sozinha se o computador não acompanhar.
- **"Projetado" é um estado à parte de "Validado".** O que está desenhado e por montar aparece assim, para
  o site não prometer mais do que existe.

#### Verificado
| Verificação | Resultado |
|---|---|
| Ligações da eletrónica | 114 fios, 79 componentes, 0 erros; com erros metidos de propósito, apanha-os |
| Peças para imprimir | os 6 ficheiros são sólidos fechados, sem suportes |
| Gabarito de furação | escala 1:1 confirmada no PDF |
| Lista R9 contra a R8 | 27 referências, 108 peças; só mudaram a TR4 e a quantidade de C1 |
| Campo de visão da câmara | traçado de raios contra o modelo: 37 % tapado com a Wide |
| Site em computador e telemóvel | cinco capítulos e todas as vistas do modelo, sem erros |
| Site num só ficheiro | abre sem internet e não pede nada a ninguém |

#### Problemas / limitações
- As medidas têm 2 a 3 mm de erro. A primeira peça a imprimir deve ser pequena, e o tabuleiro
  experimenta-se na caixa antes de se aparafusar alguma coisa.
- **A bateria de 5000 continua por medir.** No modelo tem um tamanho estimado pelo peso, e é a única
  medida da madeira nessas condições: a escotilha tem 155 × 55 mm. Experimentar com um cartão recortado
  antes de o carpinteiro cortar.
- Falta ver se a rosca dos bucins passa a parede de 4 mm e ainda agarra a contraporca.
- O GPS por baixo da tampa está por confirmar com `gps_bench`, com a tampa aberta e fechada.
- O site só foi visto num computador sem placa gráfica. Falta vê-lo num telemóvel e num portátil reais.
- O borne de 5,0 mm já está no modelo 3D (era a nota pendente da sessão anterior).

#### Próximo passo
- Encomendar a rádio e os relés, imprimir as peças e mandar a R9 ao carpinteiro.
- OPEN-019 (reinício do ESP32 encravado) foi adiada pelo Gonçalo. Continua obrigatória antes da água.

---

### 2026-12-26 (sessão 3 — os jatos do site passam a deitar água)

#### Problema
- No site só havia espuma à superfície. O bocal está 8 mm abaixo da linha de água, por isso não se via
  água a sair dele. Apontado pelo Gonçalo ao ver o site no telemóvel.

#### Decisão
- Desenhar o jato a partir do centro do bocal, medido no modelo (Ø20 mm, 20 mm acima do fundo), com
  trajetória de água atirada ao ar. A espuma forte começa onde o jato cai.
- A água atrás da popa abre mais com a potência e deixa o bocal a descoberto.
- **É uma ilustração, não um cálculo:** a velocidade da água, a ligeira subida do jato e a cova atrás da
  popa foram escolhidas para se ver bem. O que o barco faz mesmo mede-se na água.

#### Verificado
- Capítulos 0 a 2 em computador e 0 e 1 em telemóvel simulado, sem erros. Sem placa gráfica real.

#### Correção no mesmo dia — os jatos continuavam a não aparecer no telemóvel
- A causa exata não foi confirmada: não há acesso ao telemóvel. Foram tratadas as três hipóteses:
  1. **Ficheiros antigos guardados.** O browser podia juntar a página nova com o código antigo da água.
     Cada ficheiro passa a levar a versão no endereço (`website/versao.mjs`).
  2. **Contas que nem todas as placas gráficas aceitam** (potência de base negativa). Reescritas.
  3. **O visualizador "Modelo 3D" nunca teve jatos**, só o espelho de água por baixo. Passa a tê-los com a
     linha de água ligada.
- No telemóvel, o enquadramento abre para trás, para os jatos caberem na imagem.

---

### 2026-12-26 (sessão 4 — interruptor do relé feito por nós)

#### Decisão (Gonçalo)
- Não pagar cerca de 5 € de portes por um módulo LR7843 de 2 €. O circuito faz-se com peças da Mauser.

#### Desenho
- Rádio → 330 Ω → PC817 → porta do IRFZ44N → bobina do relé de 80 A, com 1N4007 em paralelo.
- O optoacoplador é alimentado pelos 12 V do casco, por isso a porta recebe cerca de 11 V. Com 3,3 V diretos, um
  MOSFET comum como o IRFZ44N não abria de forma segura.
- Contas no pior caso do PC817 (transferência de 50 %): 6,4 mA no LED dão pelo menos 3,2 mA; são precisos 1,1 mA.
- Na bobina passam 167 mA: o MOSFET não aquece nem precisa de dissipador.
- 10 kΩ da porta ao negativo: sem sinal, sem rádio ou com o fio partido, o relé abre.
- **O que não cobre:** um MOSFET em curto deixa o relé fechado. Fica a chave de corte de cada casco.

#### Por verificar
- Nada foi montado. O ensaio está na secção 2 de `docs/Camara_radio_corte_v1.md`.

---

### 2026-12-27 (antena e regresso sem sinal)

- **Antena:** fica a que vem com a placa. A de 19,5 cm do modelo está esgotada. Hipótese a ensaiar: de pé, dentro da
  caixa de plástico, sem furo. Estimativa em água aberta: 350 a 500 m, contra 600 a 700 m com a grande por fora.
  O alcance é dominado pela altura das antenas (cresce com a raiz da altura e só com a raiz quarta do ganho). Não furar já.
- **OPEN-022, aberta:** o Gonçalo quer que o barco volte quando perde o sinal. Isso contraria o corte aos 3 s sem rádio
  (OPEN-020). Proposta de dois modos em `docs/Camara_radio_corte_v1.md`, secção 4. Nada programado.

---

### 2026-12-29 (placas de rádio: primeiro programa)

- Chegaram as peças. A primeira placa arranca com o programa de fábrica e o PC vê-a (CH9102, COM7).
- Novo `software/lora_teste/lora_teste.ino`, igual para as duas placas: mensagem de 2 em 2 s, sinal nos dois sentidos,
  mensagens perdidas e tempo sem ouvir. Não mexe em relés. 869,525 MHz, SF7, 125 kHz, 14 dBm.
- **Compilado para a placa real** (`ttgo-lora32-v21`): 28,6 % da flash, 8,3 % da RAM.
- A RadioLib 8 mudou a forma de arrancar o rádio. A primeira versão, escrita para a 7, não compilava.
- **Posto nas duas placas e a funcionar.** E850 (COM7 no PC, fica no barco) e 804F (COM10, fica em terra). Os dois cabos
  USB antigos passam dados.
- **Ensaio em cima da mesa, 45 s, as duas ligadas ao PC:** ouvem-se nos dois sentidos, −44 a −46 dBm e SNR de 9 a 10 dB.
  Em cerca de 20 mensagens para cada lado perdeu-se uma, e foi a mesma vez nos dois lados: emitiram ao mesmo tempo, e
  quem emite não ouve. **Consequência para o programa a sério:** só a placa de terra toma a iniciativa e o barco
  responde, para uma ordem de corte nunca coincidir com uma emissão do barco.
- **A vigiar:** a esta distância (menos de 1 m, não medida) o cálculo ideal dá cerca de −15 dBm, e leu-se −45. Pode ser
  da antena de origem, da posição ou da própria leitura a sinais fortes. Só o ensaio na rua diz se afeta o alcance, por
  isso os 350 a 500 m continuam a ser estimativa.
- Abrir a porta série reinicia a placa. No barco, o programa do Pi tem de contar com isso.

### 2026-12-29 (corte à distância: programa e ensaio na mesa)

- **`software/radio`:** um só programa para as duas placas; o papel e a chave ficam gravados ao emparelhar. A decisão está em
  `corte.h`, sem Arduino, como no `motor_safety.h`.
- **Decisões:**
  - Só a terra toma a iniciativa. O barco responde, e por isso uma ordem de corte não choca com ele.
  - Cada mensagem leva um código de 64 bits (SipHash) sobre a chave, o número de sequência e a sessão, que muda a cada
    arranque do barco. Gravar e repetir uma mensagem não liga nada.
  - Se a terra deixa de ouvir o barco, deixa também de mandar seguir. Um barco que ouve e não se faz ouvir ficava ligado
    sem ninguém o saber.
  - Uma ordem LIGAR que se atrase no Wi-Fi e chegue depois de um CORTAR é recusada.
  - O interruptor de terra trabalha fechado: um fio partido corta.
  - Rádio, relés e watchdog têm tarefa própria. Ecrã, série e página não atrasam um corte.
  - Perder o telemóvel não corta: a ligação que conta é a da placa de terra.
- **Verificação em PC:** 1416 verificações, com as duas pontas num rádio simulado que perde um terço das mensagens. Desliguei
  as regras uma a uma, dez ao todo: duas passavam despercebidas e ganharam testes próprios.
- **Ensaio nas placas, sem relés:** CORTAR em 0,16 s, uma vez 0,41 s (5 vezes); terra apagada, corta em 1,9 a 2,7 s
  (5 vezes); placa encravada reinicia em 2,0 s com as saídas em baixo; voltar a ter rádio não liga nada. Medido pela linha que
  a placa escreve ao mudar as saídas, e não no pino nem no relé.
- **Página ensaiada pelo Gonçalo no telemóvel**, com as duas placas em modo de bancada: abre, liga e corta, e a luz da placa
  do barco acompanha.
- **Limitações:** falta ensaiar com relés, na rua e com o Pi. O `main.py` ainda não fala com esta placa.

### 2026-12-29 (o Raspberry Pi e o corte à distância)

- **`communication/radio_link.py` e `main.py --radio`:** o Pi diz à placa em que estado está, duas vezes por segundo e logo
  que muda, e ouve dela se os relés estão fechados.
- **Decisões:**
  - Só se arma com os relés fechados. Ao contrário, a placa recusava ligar por encontrar o Pi armado.
  - Relés abertos desarmam. Sem isto, um Pi em NAV continuava a mandar em ESCs sem corrente, e se ela voltasse os motores
    arrancavam.
  - Placa calada conta como relés abertos: "não sei" não é "sim".
  - Com `--radio` pedido e a placa ausente, o programa corre mas não arma.
  - O programa do Pi não sabe a palavra que põe a placa em modo de bancada, e um teste confirma-o.
  - Posição e rumo de simulação não seguem para o telemóvel, onde pareciam medidos.
- **Verificação:** 19 testes novos, quatro voltas seguidas sem falhas, cinco deles com o `main.py` inteiro contra placas
  falsas; os testes anteriores e o `system_bench` continuam a passar. As linhas exatas do Pi foram enviadas do PC à placa
  verdadeira, que as leu bem e recusou um estado inventado.
- **No Raspberry Pi (30-12):** atualizado de `af8e8ed` para `197db4d`. Os 19 testes passam lá. As duas placas têm nomes
  diferentes em `by-id`: a de rádio é `usb-1a86_USB_Single_Serial_595D003916-if00` (ttyACM0) e a dos motores
  `usb-1a86_USB_Serial-if00-port0` (ttyUSB0). Fecha a dúvida da secção 8 de `Camara_radio_corte_v1.md`.
- **Cadeia inteira ensaiada (30-12)**, sem relés, sem motores e sem modo de bancada no barco: Pi verdadeiro, placa BARCO por
  USB, rádio e placa TERRA no PC. Com o `main.py` a correr, LIGAR fecha e o Pi vê "motores com corrente"; CORTAR abre em
  0,2 s e o Pi vê "ordem de terra"; com o programa fechado, o barco recusa LIGAR.
- **Reparado no ensaio:** fechar o `main.py` não abre os relés. É o que está decidido (secção 4: Pi parado, corta-se em
  terra), e a paragem dos motores fica a cargo do failsafe do ESP32, que ainda tem OPEN-019 por fechar.
- **Limitações:** falta ensaiar ARM e corte com o ESP32 dos motores ligado. O estado do Pi muda-se pelo teclado ou pelo FIFO, e não pela página.

### 2026-12-30 (rota pelo telemóvel, e um corte que vinha a mais)

- **O que faz:** no telemóvel marca-se a rota num mapa com o contorno da água, por ordem, e o barco faz os pontos e volta por
  eles. Página, placas e `main.py`; mais `website/mapa.html`, que se usa em casa.
- **Decisões:**
  - **Voltar pelos mesmos pontos** fica de origem. A câmara só grava, não reconhece terra, e o caminho já feito é a única água
    que se sabe que está livre.
  - **Enviar a rota não põe o barco a andar.** Começar é uma ordem à parte, que se segura com o dedo, e quem decide é o
    `main.py`: recusa sem rumo, sem GPS, sem relés ou com pontos longe, e a página diz porquê.
  - A rota tem um nome calculado a partir dos próprios pontos. Se um deles chegar errado, o nome não bate certo e a rota não
    serve. Começar só vale para a rota que está no ecrã.
  - Depois de um corte não continua sozinho: é preciso ligar e mandar continuar, e continua do ponto onde ia.
  - Um ponto por mensagem, à boleia do batimento. Um corte a meio do envio demora o mesmo que sem envio (305 ms no pior caso).
  - O mapa é só o contorno, comprimido: o lago do Campo Grande cabe em 640 letras, com meio metro de desvio. Imagens de
    satélite não cabiam na placa nem na rede dela, que não tem internet.
  - A página avisa que uma linha passa por terra, mas não proíbe. O mapa pode estar errado; quem está a ver a água decide.
- **Defeito encontrado, que já vinha de 29-12:** a terra falava uma vez por segundo e o barco corta aos 2,8 s, por isso
  **duas mensagens seguidas perdidas cortavam os motores**. Com 15 % de perdas eram 82 cortes por hora sem ninguém mandar. Os
  testes antigos provavam que o barco nunca ficava ligado a mais, e não que ficava ligado o suficiente; na mesa não se via,
  porque ali não se perde nada.
  - **Correção:** com os motores ligados a terra fala a cada 0,6 s, e o barco só responde a uma em cada duas. Os 2,8 s
    ficaram. Resultado: 7 por hora com 15 % de perdas, zero com 5 %, e a emissão de cada placa abaixo dos 10 % legais
    (7,7 % e 6,8 %).
  - Alargar os 2,8 s também resolvia, mas à custa do tempo de corte.
- **Como se encontrou:** `software/radio/tests/pc` corre num PC o programa das duas placas, sem o alterar, com o rádio a
  perder mensagens, ligado à página num browser e ao `main.py` verdadeiro. Os testes de cada peça passavam todos.
- **Verificação:** 2044 verificações da lógica do rádio, 282 testes em Python, 38 do mapa com duas margens verdadeiras do
  OpenStreetMap, e a viagem completa na cadeia do PC com 15 % de perdas: cortar, continuar, voltar já e chegar a casa.
- **Limitações:** **não foi gravado nas placas**, e por isso nada disto está provado em rádio verdadeiro. As perdas da simulação
  são ao acaso; na água vêm em rajadas, e o número de cortes pode ser outro. Uma rota só anda em simulação até o `main.py`
  ler o BNO055.
