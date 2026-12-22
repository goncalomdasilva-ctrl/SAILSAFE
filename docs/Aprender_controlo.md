# Aprender controlo com o SAILSAFE

Trabalha em `software/raspberry_pi`, sem hardware. Os exercícios usam apenas as classes Python. Não precisas de executar o processo principal nem de abrir portas série.

## 1. Prevê o que o barco vai fazer

Lê por esta ordem e desenha uma seta de cada saída para a entrada seguinte.

1. Em `control/navigation.py`, procura como `WaypointNav.update` transforma duas posições num rumo desejado e numa distância.
2. Em `control/heading.py`, segue `heading_error` e `HeadingController.update`. Explica porque é que, de 359° para 1°, a viragem é de +2°. Depois lê o caso especial dos 180°.
3. Em `control/mixer.py`, calcula os comandos esquerdo e direito. Usa impulso base 20, ganho 2 e limites de 0 a 30, como em `main.py`.
4. Em `control/sources.py`, vê como `SimulatedHeading.update` transforma a diferença entre comandos numa variação do rumo.
5. Volta a `main.py` e lê só `nav_step`. Consegues apontar onde entra a medição do ciclo seguinte?

Antes de veres as respostas, calcula o erro, a correção e os dois comandos para os pares (atual, alvo) de (359°, 1°), (10°, 0°) e (0°, 90°).

<details>
<summary>Conferir as contas</summary>

| Atual → alvo | Erro | Correção limitada | Esquerdo | Direito |
|---|---:|---:|---:|---:|
| 359° → 1° | +2° | +4 | 24 | 16 |
| 10° → 0° | −10° | −20 | 0 | 30 |
| 0° → 90° | +90° | +100 | 30 | 0 |

No último caso o controlador pede 180, limita a 100 e o misturador limita cada motor. O modelo roda 0,4 × (30 − 0) × 0,2 = 2,4° no primeiro ciclo. Com erro de +10° já obténs os mesmos 30 e 0. Chama-se saturação.

</details>

## 2. Escreve a tua primeira experiência

Podes começar por correr `python3 -B -m control.sources` para ver um exemplo. O exemplo usa parâmetros diferentes. Para reproduzir os resultados abaixo, escreve o teu próprio ciclo num ficheiro de treino.

- Importa `HeadingController` e `heading_error` de `control.heading`, `mix` de `control.mixer` e `SimulatedHeading` de `control.sources`.
- Para cada ganho, cria um controlador novo e define o alvo com `set_target(90)`. Cria um novo `SimulatedHeading(heading=0, yaw_gain=0.4)`.
- Repete até 500 vezes. Lê o rumo com `read()`, calcula a correção com `ctrl.update(rumo)`, chama `mix(20, correcao, 0, 30)` e avança o modelo com `barco.update(esquerdo, direito, dt=0.2)`.
- Guarda o tempo, o rumo antes do passo, a correção, os comandos e o rumo depois. Quando o erro absoluto após o passo for menor ou igual a 1°, anota o número de passos executados multiplicado por 0,2 s. Se não chegar, regista esse resultado.

| Ganho | Tempo até entrar pela primeira vez em ±1° |
|---:|---:|
| 0,5 | 13,4 s |
| 1 | 9,6 s |
| 2 | 8,0 s |
| 4 | 7,6 s |

Obtive estes valores no modelo ideal. Os quatro ensaios começaram com 30 e 0. Explica porque é que duplicar o ganho de 2 para 4 só poupa 0,4 s. Repete com alvo de 5° e prevê primeiro se os comandos iniciais continuam iguais.

Depois atrasa a medição dois ciclos, guardando os rumos anteriores. Corre os 500 passos completos. Mede o quanto ultrapassa o alvo e o instante a partir do qual fica dentro de ±1° até ao fim. Compara com a primeira entrada nessa faixa. O modelo original muda a velocidade de rotação instantaneamente e ignora inércia, correntes e ruído. Estes ensaios não escolhem o ganho para o barco real.

## 3. Faz uma revisão que consigas demonstrar

Começa por escrever testes pequenos com fontes fictícias. Muda uma coisa de cada vez.

1. **Rumo no registo.** Em `main.py`, compara o rumo usado por `nav_step` com o que aparece no registo NAV. Num passo de 0° para 90°, esperas ver 0° como medição e 2,4° como resultado simulado. Guarda a medição no resultado do passo e verifica que o registo usa esse valor. Conta quantas vezes o leitor de rumo é chamado, incluindo em `RealBoat.update`.
2. **GPS com rumo sintético.** Em `control/real_position.py`, experimenta `RealBoat` com uma posição fictícia constante e `SimulatedHeading(0, 0.4)`. Depois de `update(30, 0, dt=0.2)`, o rumo continua em 0°. Decide se queres um rumo explicitamente indisponível ou uma simulação que avance. Em ambos os casos, testa que o modo misto não autoriza propulsão física. Vê `nav_guard` e `tests/test_nav_mode.py`. Testa a decisão diretamente, sem executar motores.
3. **Perda de rumo.** Antes de integrar o BNO055, simula um leitor que lança `HeadingUnavailable`. Define e testa a transição para comando zero e desarme, com registo do motivo. Hoje o bloco de navegação só apanha `PositionUnavailable`.
4. **GPS atrasado.** Simula mensagens com horas crescentes que ficaram numa fila durante vários segundos. Verifica a diferença entre a hora da medição e a hora em que `poll` a processa. Começa por `tests/test_gps_home.py`. Rejeitar horas repetidas só cobre parte do problema.

Para repetir os testes Python no WSL, entra em `software/raspberry_pi` e executa em Bash

```bash
for f in tests/test_*.py; do python3 -B "$f" || break; done
```

O comando `unittest discover` sozinho encontrou apenas nove testes nesta versão. Muitos ficheiros têm um executor próprio.

## 4. Liga o controlo à propulsão

No simulador, calcula a média dos comandos e a diferença entre eles. Compara (20, 20), (30, 10) e (30, 0). Qual mantém a mesma velocidade de avanço do primeiro caso enquanto vira? Em `SimulatedBoat.update`, identifica a hipótese que permite esta previsão. Num barco real, comando, rotação e força de propulsão são grandezas diferentes. Uma boa pergunta para a fase de powertrain é como medir a relação entre elas para cada motor.
