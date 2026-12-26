# SAILSAFE — site do projeto

Site estático e bilingue (PT/EN) que apresenta o SAILSAFE, uma plataforma autónoma de superfície em catamarã, com um visualizador 3D interativo do modelo CAD.

Sem build, sem dependências de CDN, sem framework. Basta servir a pasta.

---

## Ver o site

### Sem instalar nada — `SAILSAFE.html`

Duplo clique em **`SAILSAFE.html`**. É um ficheiro único e autónomo, com o three.js,
o modelo 3D e todo o código embutidos. Funciona offline, sem servidor, sem CDN.

### Versão para publicar — `index.html`

Esta é a que vai para o GitHub Pages. Usa módulos ES e carrega o `.glb`
separadamente, por isso **tem de ser servida por HTTP** — o browser bloqueia
módulos em `file://`.

**Windows** — duplo clique em `serve.bat`. **macOS / Linux:**

```bash
python3 -m http.server 8000
```

Depois abre <http://localhost:8000>.

### Regenerar o ficheiro único

```bash
npm install esbuild
node build_standalone.mjs
```

---

## Publicar no GitHub Pages

O site vive na pasta `website/` do repositório do projeto e é publicado pelo
workflow `.github/workflows/deploy-site.yml`, **na raiz do repositório** (não
dentro de `website/`). Corre a cada `push` para `main` que toque em `website/**`
e publica a pasta tal como está, sem passo de build.

Condição única, feita uma vez no GitHub: **Settings → Pages → Build and
deployment → Source: GitHub Actions**.

Consequência de não haver build: o que está em `website/` é o que vai para o ar.
O `assets/sailsafe.glb` tem de estar no repositório, e o `SAILSAFE.html` (o
ficheiro único) não vai — está no `.gitignore` e gera-se localmente.

> O ficheiro `.nojekyll` está incluído para que o Jekyll não ignore pastas — não o apagues.

---

## Estrutura

```
.
├── SAILSAFE.html                 ficheiro único autónomo (duplo clique; não vai para o git)
├── index.html                    versão modular, a que é publicada
├── build_standalone.mjs          gera o SAILSAFE.html
├── build_model.py                gera o sailsafe.glb a partir do CAD atual do barco
├── serve.bat                     servidor local para Windows
├── .nojekyll
└── assets/
    ├── sailsafe.glb              modelo 3D (64 peças · 78 mil triângulos · 1,6 MB)
    ├── css/style.css
    ├── img/og.jpg                imagem que aparece quando se partilha o endereço
    ├── js/
    │   ├── app.js                arranque, línguas, construção das secções
    │   ├── journey.js            palco de abertura: a viagem por capítulos
    │   ├── mar.js                céu, ondas, esteira, espuma e reflexos
    │   ├── viewer.js             visualizador interativo
    │   ├── modelo.js             lê o GLB uma vez e reparte-o pelos dois
    │   ├── materials.js          madeira, placas, plásticos e luz de estúdio
    │   ├── data.js               fichas das peças, especificações, subsistemas
    │   └── i18n.js               textos PT / EN
    └── vendor/three/             three.js r169 (licença MIT incluída)
```

---

## O modelo 3D

`assets/sailsafe.glb` sai do mesmo CAD que gera os ficheiros do carpinteiro, a
lista de fios e as peças para imprimir (`hardware/mechanical/tools/`). Não há um
desenho à parte para o site: quando o barco muda, volta-se a gerar.

```bash
python3 build_model.py            # cerca de 15 s; requer cadquery, numpy, pillow
```

Para ser leve, o casco de bombordo é o espelho do de estibordo, quase tudo usa um
só material com uma paleta de 44 cores, e as posições vão em inteiros de 16 bits.
O veio da madeira, as pistas das placas e a espuma não são imagens: calculam-se
na placa gráfica (`materials.js`).

Cada nó chama-se `peça__material`. O nome da peça é a chave da ficha em
`data.js`; se uma peça nova não tiver ficha, aparece no modelo mas não abre nada.

---

## O mar

Não há fotografias nem vídeo. `mar.js` calcula o céu, as ondas e a espuma a cada
imagem:

- **Ondas miúdas**: 48 ondas somadas numa textura, cada comprimento à velocidade
  que a física lhe dá (ω² = gk + σk³/ρ), lida a três escalas para não se ver repetir.
- **Vaga**: seis ondas maiores que mexem a água e também o barco.
- **Esteira**: teoria linear de Kelvin para dois cascos com esta distância.
- **Reflexo e sombra**: o barco é desenhado segunda vez ao espelho.
- **Calado**: 38 mm, o da massa de referência (6,2 kg).

Se o computador não acompanhar, a resolução baixa sozinha em cerca de um segundo.
Fora do ecrã não se desenha nada.

---

## Funcionalidades do visualizador

- Órbita, zoom e enquadramento livre, com rato ou com os dedos
- Ligar e desligar cada um dos cinco subsistemas
- Tocar em qualquer peça para ver a ficha
- Cinco vistas predefinidas (isométrica, topo, lateral, proa, popa)
- Ver o interior dos cascos e da caixa
- Plano de água ao calado de referência de 6,2 kg (o intervalo real, com a estrutura por pesar, é 30 a 39 mm)
- Corte longitudinal pelo casco de bombordo
- Vista explodida contínua
- Cor por material ou por subsistema

---

## Nota sobre os dados

Cada valor apresentado no site está marcado com a sua origem:

| Marca | Significado |
|---|---|
| **Validado** | Medido ou confirmado em bancada |
| **Projetado** | Desenhado e verificado no CAD, por comprar ou montar |
| **Estimado** | Cálculo de arquitetura sobre datasheet, ainda sem medição |
| **Derivado** | Calculado a partir da geometria CAD |
| **Em aberto** | Decisão por tomar |

Os motores já rodaram em bancada a 30 %, mas sem corrente nem impulso registados: nenhum número de desempenho é ainda uma medição, em bancada ou em água. Esta separação é mantida deliberadamente.

### Manter o site em dia

Os textos estão em `assets/js/i18n.js` e os números em `assets/js/data.js` — sempre aos pares PT/EN. A secção «Estado do projeto» tem uma data (`stt.updated`): mudá-la é o último passo de cada atualização, não o primeiro. O log de 13 de setembro explica porquê: um site atualizado por partes contradiz-se com ar de estar em dia.

A contagem de testes aparece em `sw.6.b` e no README da raiz; são dois sítios para o mesmo número.

---

## Créditos

Projeto pessoal de engenharia de **Gonçalo Martins da Silva**
Engenharia Eletrotécnica e de Computadores · Instituto Superior Técnico

Documentação de arquitetura v1.13 · madeira v8, lista de corte R9 · eletrónica v1

[three.js](https://threejs.org) r169 — licença MIT, incluída em `assets/vendor/three/LICENSE`.

## Depois de mexer em `assets/`

Correr `node versao.mjs` antes de guardar. Carimba no `index.html` a versão de cada ficheiro, para o
browser não juntar ficheiros novos com antigos que tinha guardados.
