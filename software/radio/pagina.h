// Pagina do telemovel. Um so ficheiro, sem nada vindo da internet: a rede da
// placa nao tem saida. Pensada para o sol e para um polegar.
//
// O mapa e so a margem, e vem de casa: website/mapa.html tira-a do
// OpenStreetMap e passa-a para aqui no fim do endereco (#m=...). Formato SM1:
//   SM1;lat;lon;raio;<anel>;<anel>...   centro em graus x 1e6, raio em metros
// Cada anel e uma letra (A agua, I ilha, M margem aberta) e os pontos em
// decimetros a partir do centro, cada um como diferenca para o anterior.
#ifndef SAILSAFE_PAGINA_H
#define SAILSAFE_PAGINA_H

static const char PAGINA[] = R"HTML(<!doctype html>
<html lang="pt"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>SAILSAFE</title><link rel="icon" href="data:,">
<style>
:root{--tinta:#0c1b26;--suave:#51626e;--linha:#c9d3d9;--fundo:#eef2f4;--corte:#b3141b;--anda:#0b6b45;--aviso:#8a4b00}
*{box-sizing:border-box;margin:0}
html{-webkit-text-size-adjust:100%}
body{font:17px/1.4 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:var(--tinta);background:var(--fundo);
min-height:100dvh;display:flex;flex-direction:column;max-width:520px;margin:0 auto;-webkit-tap-highlight-color:transparent}
header{display:flex;justify-content:space-between;align-items:baseline;gap:12px;padding:14px 18px 10px}
header b{letter-spacing:.09em}
#lig{font-weight:600;text-align:right}
#lig.mau{color:var(--corte)}
main{flex:1;padding:0 18px 12px}
#estado{padding:20px 18px;border-radius:12px;color:#fff;background:#33444f}
#estado.anda{background:var(--anda)}
#estado h1{font-size:29px;line-height:1.12;text-wrap:balance}
#estado p{margin-top:6px}
#faixa{margin-top:10px;padding:10px 14px;border-radius:10px;background:#fff;border:2px solid var(--aviso);color:var(--aviso);font-weight:600}
[hidden]{display:none!important}
#passos{list-style:none;padding:0;margin:16px 0 12px}
#passos li{display:flex;justify-content:space-between;gap:14px;padding:9px 0;border-bottom:1px solid var(--linha)}
#passos span:last-child{font-weight:600;text-align:right}
#passos .nao span:last-child{color:var(--corte)}
button{font:inherit;font-weight:700;border:0;border-radius:12px;width:100%;touch-action:manipulation;user-select:none;-webkit-user-select:none;cursor:pointer}
button:focus-visible{outline:3px solid var(--tinta);outline-offset:3px}
#ligar,#ir{position:relative;overflow:hidden;min-height:56px;background:#fff;color:var(--anda);border:2px solid var(--anda);touch-action:none}
#ligar i,#ir i{position:absolute;inset:0;background:var(--anda);opacity:.22;transform:scaleX(0);transform-origin:left}
#ligar.preme i,#ir.preme i{transform:scaleX(1);transition:transform 1.2s linear}
#ligar:disabled,#ir:disabled{color:var(--suave);border-color:var(--linha);background:none;cursor:default}
#aviso{min-height:1.4em;margin:8px 0 2px;font-weight:600}
dl{display:grid;grid-template-columns:1fr 1fr;gap:12px 18px;margin-top:10px}
dt{color:var(--suave);font-size:15px}
dd{font-weight:600;font-variant-numeric:tabular-nums}
.largo{grid-column:1/-1}
nav{display:flex;margin:0 18px 12px;border:2px solid var(--tinta);border-radius:12px;overflow:hidden}
nav button{border-radius:0;min-height:44px;background:none;color:var(--tinta)}
nav button[aria-selected=true]{background:var(--tinta);color:#fff}
nav button:focus-visible{outline-offset:-6px}
.vista{flex:1;display:flex;flex-direction:column}
#quadro{position:relative;flex:1;min-height:270px;border-radius:12px;overflow:hidden;background:#dfe6ea}
#mapa{position:absolute;inset:0;width:100%;height:100%;touch-action:none;display:block}
#vazio{position:absolute;inset:auto 16px 16px;padding:10px 14px;border-radius:10px;background:#fff;text-align:center;pointer-events:none}
#zoom{position:absolute;top:10px;right:10px;display:grid;gap:8px}
#zoom button{width:44px;height:44px;background:#fff;color:var(--tinta);font-size:22px;line-height:1;box-shadow:0 1px 3px #0c1b2640}
#rota{margin-top:10px;font-weight:600}
#cuidado{color:var(--corte);font-weight:600}
#cuidado.leve{color:var(--aviso)}
.par{display:flex;gap:10px;margin-top:10px}
.par button,#enviar{min-height:48px;background:#fff;color:var(--tinta);border:2px solid var(--tinta)}
#enviar,#ir{margin-top:10px}
#enviar{min-height:56px;background:var(--tinta);color:#fff}
#enviar:disabled,.par button:disabled{background:none;color:var(--suave);border-color:var(--linha);cursor:default}
#recado{min-height:1.4em;margin-top:8px;font-weight:600}
footer{position:sticky;bottom:0;padding:10px 18px calc(14px + env(safe-area-inset-bottom));background:var(--fundo)}
#cortar{min-height:92px;font-size:30px;letter-spacing:.04em;background:var(--corte);color:#fff;touch-action:none}
#cortar:active{background:#8d0d13}
@media(max-height:640px){#quadro{min-height:190px}#cortar{min-height:68px}nav{margin-bottom:8px}header{padding-bottom:6px}}
</style></head><body>
<header><b>SAILSAFE</b><span id="lig" role="status">A ligar…</span></header>
<nav role="tablist"><button role="tab" id="t1" aria-controls="motores" aria-selected="true">Motores</button><button role="tab" id="t2" aria-controls="viagem" aria-selected="false">Mapa</button></nav>
<main id="viagem" class="vista" role="tabpanel" aria-labelledby="t2" hidden>
<div id="quadro"><canvas id="mapa" aria-label="Mapa da rota"></canvas>
<div id="zoom"><button id="centra" aria-label="Centrar no barco">◎</button><button id="mais" aria-label="Aproximar">+</button><button id="menos" aria-label="Afastar">−</button></div>
<p id="vazio" hidden></p></div>
<p id="rota" role="status"></p><p id="cuidado" hidden></p>
<div id="edita">
<div class="par"><button id="apaga">Apagar último</button><button id="limpa">Limpar</button></div>
<div class="par"><button id="fim" aria-pressed="true"></button></div>
<button id="enviar">Enviar ao barco</button></div>
<button id="ir" hidden><i></i><span></span></button>
<div class="par" id="anda" hidden><button id="para">Parar</button><button id="volta">Voltar já</button><button id="nova">Nova rota</button></div>
<p id="recado" role="alert"></p>
</main>
<main id="motores" role="tabpanel" aria-labelledby="t1">
<section id="estado" aria-live="polite"><h1 id="titulo">À espera da placa</h1><p id="porque"></p></section>
<p id="faixa" hidden></p>
<ul id="passos">
<li id="p1"><span>Interruptor de terra</span><span>–</span></li>
<li id="p2"><span>Barco a responder</span><span>–</span></li>
<li id="p3"><span>Raspberry Pi</span><span>–</span></li>
</ul>
<button id="ligar" disabled><i></i>Segurar para ligar motores</button>
<p id="aviso" role="alert"></p>
<dl>
<div><dt>Sinal, em terra</dt><dd id="s1">–</dd></div><div><dt>Sinal, no barco</dt><dd id="s2">–</dd></div>
<div><dt>Bateria bombordo</dt><dd id="v0">–</dd></div><div><dt>Bateria estibordo</dt><dd id="v1">–</dd></div>
<div><dt>Bateria eletrónica</dt><dd id="v2">–</dd></div><div><dt>Rumo e velocidade</dt><dd id="rv">–</dd></div>
<div class="largo"><dt>Posição</dt><dd id="pos">–</dd></div>
</dl>
</main>
<footer><button id="cortar">CORTAR</button></footer>
<script>
const $=i=>document.getElementById(i)
const MOTIVO=['','A placa do barco acabou de ligar.','Cortados pelo interruptor da placa de terra.','Cortados por ordem de terra.','O barco esteve 3 segundos sem ouvir a terra e cortou.','A placa do barco encravou e reiniciou.']
const RECUSA={2:'O barco recusou: o Raspberry Pi não está a responder.',3:'O barco recusou: o Raspberry Pi está armado. Desarma-o primeiro.',4:'O barco recusou: há um corte ativo.',5:'O barco recusou: uma saída de relé tem defeito. Não uses o barco.'}
const SIMULA='Ensaio: o Raspberry Pi está em simulação. Não usar na água.'
const PI=['calado','desarmado','armado','a navegar']
let e=null,visto=0,aPedir=0,espera=0,falhou='',desde=0,mostrado=''
const put=(i,t)=>{if($(i).textContent!==t)$(i).textContent=t}
function passo(i,ok,t){$(i).className=ok||t==='–'?'':'nao';const s=$(i).lastElementChild;if(s.textContent!==t)s.textContent=t}
function mostra(){
 const vivo=e&&Date.now()-visto<2000,lig=vivo?e.lig:0,ok=lig===2
 put('lig',!vivo?'Telemóvel sem ligação':ok?e.sim?'Barco em simulação':'Ligado ao barco':lig?'A ligar ao barco…':'Sem barco')
 $('lig').className=ok?'':'mau'
 let t,p
 if(!vivo){t='Este telemóvel perdeu a placa';p='Liga-te à rede Wi-Fi SAILSAFE. O interruptor da placa de terra continua a cortar.'}
 else if(!ok){t=lig?'O barco ainda não responde':'Sem ligação ao barco';p='Sem ouvir a terra, o barco corta os motores ao fim de 3 segundos.'}
 else if(e.fechado){t=e.seguir?'Motores com corrente':'A cortar…';p=e.seguir?'Podem arrancar a qualquer momento.':'Ainda sem confirmação do barco.'}
 else{t=e.pend?'A ligar…':'Motores cortados';p=MOTIVO[e.motivo]||''}
 put('titulo',t);put('porque',p);$('estado').className=ok&&e.fechado?'anda':''
 const b=vivo&&(e.banc||e.bancT),x=vivo&&e.erro,q=ok&&e.sim
 $('faixa').hidden=!b&&!x&&!q
 put('faixa',x?'Avaria no rádio da placa de terra ('+e.erro+').':b?'Modo de bancada: '+(e.banc?'o barco não espera pelo Raspberry Pi. ':'')+(e.bancT?'O interruptor de terra está a ser ignorado. ':'')+'Não usar na água.':q?SIMULA:'')
 passo('p1',vivo&&e.chave,!vivo?'–':e.bancT?'ignorado':e.chave?'pode andar':'em corte')
 passo('p2',ok,!vivo?'–':ok?'sim':'não')
 passo('p3',ok&&(e.pi===1||e.banc||e.sim||e.fechado&&e.pi>1),ok?PI[e.pi]||'?':'–')
 const pode=ok&&e.chave&&!e.fechado&&!e.pend
 if($('ligar').disabled===pode){$('ligar').disabled=!pode;if(!pode)larga()}
 if(espera&&vivo){
  if(e.fechado&&e.seguir){espera=0;falhou=''}
  else if(!e.pend&&Date.now()-espera>600){falhou=RECUSA[e.ack]||'O barco não respondeu à ordem. Tenta outra vez.';espera=0}
 }
 if(falhou!==mostrado){mostrado=falhou;desde=Date.now()}
 if(falhou&&vivo&&Date.now()-desde>9000)falhou=mostrado=''
 put('aviso',falhou)
 put('s1',ok?e.rssi+' dBm':'–');put('s2',ok?e.rssiB+' dBm':'–')
 for(let i=0;i<3;i++)put('v'+i,ok&&e.v[i]?(e.v[i]/10).toFixed(1).replace('.',',')+' V':'–')
 put('rv',ok&&(e.rumo>=0||e.vel>=0)?(e.rumo>=0?e.rumo+'°':'–')+' · '+(e.vel>=0?(e.vel/10).toFixed(1).replace('.',',')+' m/s':'–'):'–')
 put('pos',ok&&e.gps?(e.lat/1e7).toFixed(6)+', '+(e.lon/1e7).toFixed(6):'–')
}
function vai(url,m,corpo,ms){const c=new AbortController,t=setTimeout(()=>c.abort(),ms||1500),h={'X-Sailsafe':'1'}
 if(corpo)h['Content-Type']='text/plain'
 return fetch(url,{method:m||'GET',cache:'no-store',headers:h,body:corpo,signal:c.signal}).then(r=>{if(!r.ok)throw 0;return r.text()}).then(t=>m||url==='/estado'?JSON.parse(t):t).finally(()=>clearTimeout(t))}
async function pergunta(){try{e=await vai('/estado');visto=Date.now()}catch(_){}mostra();viagem();setTimeout(pergunta,400)}
async function corta(){
 if(navigator.vibrate)navigator.vibrate(60)
 larga();espera=0;falhou='';const n=++aPedir
 for(let i=0;i<5&&n===aPedir;i++){try{await vai('/cortar','POST');falhou='';mostra();return}catch(_){falhou='O corte não chegou à placa. Usa o interruptor.';mostra();await new Promise(r=>setTimeout(r,200))}}
}
let preme=0
function larga(){clearTimeout(preme);preme=0;$('ligar').classList.remove('preme');$('ir').classList.remove('preme')}
function segurar(b,faz){
 const s=()=>{if(b.disabled||preme)return;b.classList.add('preme');preme=setTimeout(()=>{larga();faz()},1200)}
 b.addEventListener('pointerdown',s)
 for(const n of['pointerup','pointercancel','pointerleave','blur'])b.addEventListener(n,larga)
 b.addEventListener('keydown',v=>{if((v.key===' '||v.key==='Enter')&&!v.repeat){v.preventDefault();s()}})
 b.addEventListener('keyup',larga)}
segurar($('ligar'),async()=>{falhou='';const n=++aPedir
 try{const r=await vai('/ligar?c='+e.cortes,'POST');if(n!==aPedir)return
  if(r.r===0)espera=Date.now();else falhou={2:'O interruptor da placa de terra está em corte.',3:'Houve um corte entretanto. Tenta outra vez.'}[r.r]||'O barco não está a responder.'}
 catch(_){if(n!==aPedir)return;await corta();falhou=falhou||'A ordem não chegou à placa. Ficou cortado.'}mostra()})
$('cortar').addEventListener('pointerdown',corta)
$('cortar').addEventListener('click',v=>{if(v.detail===0)corta()})
document.addEventListener('contextmenu',v=>v.preventDefault())
document.addEventListener('visibilitychange',larga)
for(const[t,o,m,n]of[['t1','t2','motores','viagem'],['t2','t1','viagem','motores']])$(t).onclick=()=>{
 larga();$(t).setAttribute('aria-selected',true);$(o).setAttribute('aria-selected',false);$(m).hidden=false;$(n).hidden=true;pinta()}

// ---------------------------------------------------------------- mapa
const K=111194.93,ALCANCE=300,PERTO=8,SAIDA=15
let O=null,mapa=null,vx=0,vy=0,esc=1.5,pts=[],fim=0,suja=false,sel=-1,minha=0,rasto=[],recado='',recadoEm=0,ordem=0,ordemEm=0,maus=[],pede=0,achado=false
const cosO=()=>Math.cos(O[0]*Math.PI/180)
const M=p=>[(p[1]-O[1])*K*cosO(),(p[0]-O[0])*K]
const G=(x,y)=>[Math.round((O[0]+y/K)*1e7)/1e7,Math.round((O[1]+x/(K*cosO()))*1e7)/1e7]
const barco=()=>e&&e.lig===2&&e.gps?[e.lat/1e7,e.lon/1e7]:null
const casa=()=>e&&e.casa?[e.clat/1e7,e.clon/1e7]:null
const andar=()=>e&&e.lig===2&&e.pi===3
const nome=f=>f?'No fim: parar no último ponto':'No fim: voltar pelos mesmos pontos'
const ABC='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_'
function abre(t){                                  // SM1 -> {o:[lat,lon], r, aneis:[{t,p:[[x,y]]}]}
 const f=t.split(';');if(f[0]!=='SM1'||f.length<5)return null
 const o=[f[1]/1e6,f[2]/1e6],r=+f[3],aneis=[]
 if(!(Math.abs(o[0])<=90&&Math.abs(o[1])<=180&&r>0))return null
 for(const a of f.slice(4)){let i=1,x=0,y=0;const p=[]
  const le=()=>{let v=0,b=0,c;do{c=ABC.indexOf(a[i++]);if(c<0)throw 0;v|=(c&31)<<b;b+=5}while(c&32);return v&1?-(v+1)/2:v/2}
  try{while(i<a.length){x+=le();y+=le();p.push([x/10,y/10])}}catch(_){return null}
  if(p.length>1)aneis.push({t:a[0],p})}
 return aneis.length?{o,r,aneis}:null}
// Lados da margem, sem os que so existem porque o mapa acaba ali.
function lados(m){const l=[],b=v=>Math.abs(Math.abs(v)-m.r)<.3
 for(const a of m.aneis){const p=a.p,n=p.length
  for(let i=0;i<n-(a.t==='M');i++){const q=p[(i+1)%n],u=p[i]
   if(b(u[0])&&b(q[0])&&Math.sign(u[0])===Math.sign(q[0])||b(u[1])&&b(q[1])&&Math.sign(u[1])===Math.sign(q[1]))continue
   l.push([u,q])}}
 return l}
function dentro(q,p){let d=false;for(let i=0,j=p.length-1;i<p.length;j=i++)if((p[i][1]>q[1])!==(p[j][1]>q[1])&&q[0]<(p[j][0]-p[i][0])*(q[1]-p[i][1])/(p[j][1]-p[i][1])+p[i][0])d=!d;return d}
const naAgua=q=>mapa.aneis.some(a=>a.t==='A'&&dentro(q,a.p))&&!mapa.aneis.some(a=>a.t==='I'&&dentro(q,a.p))
function dPS(p,a,b){const x=b[0]-a[0],y=b[1]-a[1],n=x*x+y*y,t=n?Math.max(0,Math.min(1,((p[0]-a[0])*x+(p[1]-a[1])*y)/n)):0;return Math.hypot(p[0]-a[0]-t*x,p[1]-a[1]-t*y)}
const lado=(a,b,c)=>Math.sign((b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]))
function dSS(a,b,c,d){if(lado(a,b,c)*lado(a,b,d)<0&&lado(c,d,a)*lado(c,d,b)<0)return 0;return Math.min(dPS(a,c,d),dPS(b,c,d),dPS(c,a,b),dPS(d,a,b))}
// Cada troco: 2 = passa por terra, 1 = rente a margem, 0 = livre. O primeiro parte
// do barco, e os metros junto a saida nao contam: ai esta sempre em cima da margem.
function confere(){
 maus=[];if(!mapa||!O)return
 const l=mapa.l,b=barco(),t=pts.map(M);let de=b?M(b):null
 t.forEach((p,i)=>{let g=0
  if(de){let a=de;if(!i){const d=Math.hypot(p[0]-a[0],p[1]-a[1]);if(d>SAIDA)a=[a[0]+(p[0]-a[0])*SAIDA/d,a[1]+(p[1]-a[1])*SAIDA/d];else a=p}
   for(const s of l){const d=dSS(a,p,s[0],s[1]);if(d===0){g=2;break}if(d<PERTO)g=1}}
  const fora=Math.max(Math.abs(p[0]),Math.abs(p[1]))>mapa.r
  if(!fora&&mapa.fechado&&!naAgua(p))g=2
  if(fora)g=Math.max(g,1)
  maus.push(g);de=p})}
function comprimento(){let d=0,a=barco();a=a&&M(a);for(const p of pts.map(M)){if(a)d+=Math.hypot(p[0]-a[0],p[1]-a[1]);a=p}return d}
const metros=d=>d<1000?Math.round(d)+' m':(d/1000).toFixed(1).replace('.',',')+' km'
function diz(t){recado=t;recadoEm=Date.now();put('recado',t)}
function viagem(){
 const vivo=e&&Date.now()-visto<2000,ok=vivo&&e.lig===2,b=barco()
 if(!O&&b){O=b;vx=vy=0}
 if(b&&W&&!achado){achado=true;const[x,y]=M(b);if(Math.abs(x-vx)*esc>W/2-30||Math.abs(y-vy)*esc>H/2-30){vx=x;vy=y}}
 if(b&&ok){const u=rasto[rasto.length-1],q=M(b);if(!u||Math.hypot(...[0,1].map(i=>M(u)[i]-q[i]))>1){rasto.push(b);if(rasto.length>3000)rasto.shift()}}
 if(vivo&&e.rota&&e.rota!==minha&&!suja&&!pede){pede=1;vai('/rota').then(t=>{if(suja||!t)return;const f=t.split(';');fim=+f[0];pts=f.slice(1).map(p=>p.split(',').map(v=>v/1e7));minha=e.rota;if(!O)O=pts[0].slice();sel=-1}).catch(()=>{}).finally(()=>{pede=0;viagem()})}
 const n=pts.length,vai1=andar(),la=vivo&&!suja&&n&&e.rota===minha&&e.rotaB===minha,total=comprimento()
 confere()
 let t
 if(vai1&&la)t=e.passo<n?'A caminho do ponto '+(e.passo+1)+' de '+n:e.passo===2*n-1?'A voltar, a caminho de casa':'A voltar, a caminho do ponto '+(2*n-1-e.passo)
 else if(!n)t=O?'Toca no mapa para marcar os pontos, por ordem.':''
 else if(sel>=0)t='Ponto '+(sel+1)+' escolhido. Arrasta para o mudar de sítio.'
 else{t=n+(n>1?' pontos, ':' ponto, ')+metros(total)+' até ao último'
  if(la)t+=e.fim?'. Rota acabada.':e.passo?'. O barco parou a meio.':'. O barco já a tem.'
  else if(!suja&&vivo&&e.rota===minha)t+=!ok?'. À espera do barco.':e.envio<e.n?'. A enviar '+(e.envio+1)+' de '+e.n+'…':'. À espera do Raspberry Pi…'}
 put('rota',t)
 const terra=maus.indexOf(2),rente=maus.indexOf(1),ref=O&&(casa()||b)
 const longe=ref&&n?pts.findIndex(p=>{const a=M(p),c=M(ref);return Math.hypot(a[0]-c[0],a[1]-c[1])>ALCANCE}):-1
 const sitio=i=>(i?'Do ponto '+i+' ao ':'Do barco ao ponto ')+(i+1)
 const c=vai1||!n?'':terra>=0?sitio(terra)+' passa por terra.':longe>=0?'O ponto '+(longe+1)+' fica a mais de '+ALCANCE+' m da partida. O barco recusa.':rente>=0?sitio(rente)+' passa a menos de '+PERTO+' m da margem, ou sai do mapa.':!mapa?'Sem mapa da margem: vê no local se não há terra entre os pontos.':''
 put('cuidado',c);$('cuidado').hidden=!c;$('cuidado').className=terra>=0||longe>=0?'':'leve'
 $('edita').hidden=vai1||la&&sel<0;$('anda').hidden=!(vai1||la&&sel<0);$('nova').hidden=vai1;$('ir').hidden=vai1||!la||sel>=0
 $('para').hidden=!vai1;$('volta').hidden=!vai1&&!(la&&e.passo&&!(e.fim&&!fim));$('volta').disabled=vai1&&e.passo>=n
 put('apaga',sel>=0?'Apagar ponto':'Apagar último');$('apaga').disabled=$('limpa').disabled=!n
 put('fim',nome(fim));$('enviar').disabled=!n||!vivo||!suja
 put('enviar',terra>=0?'Enviar na mesma':'Enviar ao barco')
 $('ir').lastElementChild.textContent=la&&e.passo&&!e.fim?'Segurar para continuar':'Segurar para começar'
 $('ir').disabled=!ok
 if(ordem&&vivo){if(e.ordV===ordem&&e.ordR){if(e.ordR!==1)diz(RESP[e.ordR]||'O barco recusou ('+e.ordR+').');ordem=0}
  else if(Date.now()-ordemEm>8000){ordem=0;diz('A ordem não chegou ao barco. Tenta outra vez.')}}
 if(recado&&Date.now()-recadoEm>9000)diz('')
 const v=!O?'À espera da posição do barco. Com um mapa carregado, podes marcar pontos já.':''
 put('vazio',v);$('vazio').hidden=!v
 pinta()}
const RESP={2:'O Raspberry Pi não tem esta rota. Envia-a outra vez.',3:'O Raspberry Pi ainda não mede o rumo. Por agora só navega em simulação.',4:'Os motores não têm corrente. Liga-os primeiro em Motores.',5:'O Raspberry Pi não está a falar com a placa dos motores.',6:'O barco está sem GPS.',7:'O GPS ainda está a assentar. Espera uns segundos e tenta outra vez.',8:'Há pontos longe de mais do sítio de partida.',9:'A placa dos motores não confirmou. Tenta outra vez.',10:'O barco já vai a caminho.',15:'O Raspberry Pi não respondeu.'}
const ERRO={1:'O barco não está a responder.',3:'Houve um corte entretanto. Tenta outra vez.',4:'O barco ainda não tem esta rota.',5:'O barco vai a caminho. Para-o antes de mudar a rota.'}
async function manda(t){ordem=0;diz('')
 try{const r=await vai('/ordem?t='+t+'&c='+e.cortes,'POST');if(r.r)diz(ERRO[r.r]||'A placa recusou ('+r.r+').');else{ordem=r.id;ordemEm=Date.now()}}
 catch(_){diz('A ordem não chegou à placa.'+(t===3?' Usa o CORTAR.':''))}}
segurar($('ir'),()=>manda(1))
$('volta').onclick=()=>manda(2);$('para').onclick=()=>manda(3)
const mexeu=()=>{suja=true;if(!pts.length)sel=-1;viagem()}
$('apaga').onclick=()=>{pts.splice(sel>=0?sel:-1,1);sel=-1;mexeu()}
$('limpa').onclick=$('nova').onclick=()=>{pts=[];sel=-1;mexeu()}
$('fim').onclick=()=>{fim=fim?0:1;mexeu()}
$('enviar').onclick=async()=>{const t=fim+pts.map(p=>';'+Math.round(p[0]*1e7)+','+Math.round(p[1]*1e7)).join('')
 try{const r=await vai('/rota','POST',t);if(r.r)diz(ERRO[r.r]||'A placa recusou a rota.');else{e.rota=minha=r.id;suja=false;sel=-1;diz('')}}
 catch(_){diz('A rota não chegou à placa. Tenta outra vez.')}viagem()}

const tela=$('mapa'),cx=tela.getContext('2d')
let W=0,H=0
const P=p=>{const m=M(p);return[W/2+(m[0]-vx)*esc,H/2-(m[1]-vy)*esc]}
function pinta(){
 if($('viagem').hidden)return
 const d=Math.min(3,devicePixelRatio||1);W=tela.clientWidth;H=tela.clientHeight
 if(tela.width!==Math.round(W*d)||tela.height!==Math.round(H*d)){tela.width=Math.round(W*d);tela.height=Math.round(H*d)}
 cx.setTransform(d,0,0,d,0,0);cx.fillStyle=mapa?'#d3dade':'#cfe3ec';cx.fillRect(0,0,W,H)
 if(!O)return
 const px=(x,y)=>[W/2+(x-vx)*esc,H/2-(y-vy)*esc]
 if(mapa){const[a,b]=px(-mapa.r,mapa.r),r=2*mapa.r*esc;cx.fillStyle=mapa.fechado?'#ebe6d8':'#cfe3ec';cx.fillRect(a,b,r,r)
  for(const t of'AIM')for(const a of mapa.aneis)if(a.t===t){cx.beginPath();a.p.forEach((q,i)=>cx[i?'lineTo':'moveTo'](...px(q[0],q[1])))
   if(t!=='M'){cx.fillStyle=t==='A'?'#b4d8e7':'#ebe6d8';cx.fill()}else{cx.lineWidth=2;cx.strokeStyle='#4d7488';cx.stroke()}}
  cx.beginPath();for(const s of mapa.l){cx.moveTo(...px(...s[0]));cx.lineTo(...px(...s[1]))}cx.lineWidth=1.5;cx.strokeStyle='#4d7488';cx.stroke()
 }else{let g=10;while(g*esc<45)g*=g/10**Math.floor(Math.log10(g))>=5||String(g)[0]==='2'?2.5:2
  cx.beginPath();for(let x=Math.ceil((vx-W/2/esc)/g)*g;x<vx+W/2/esc;x+=g){const a=px(x,0)[0];cx.moveTo(a,0);cx.lineTo(a,H)}
  for(let y=Math.ceil((vy-H/2/esc)/g)*g;y<vy+H/2/esc;y+=g){const a=px(0,y)[1];cx.moveTo(0,a);cx.lineTo(W,a)}cx.lineWidth=1;cx.strokeStyle='#ffffff90';cx.stroke()}
 const b=barco(),h=casa()
 if(rasto.length>1){cx.beginPath();rasto.forEach((p,i)=>cx[i?'lineTo':'moveTo'](...P(p)));cx.lineWidth=2;cx.strokeStyle='#0b6b45';cx.setLineDash([2,4]);cx.stroke();cx.setLineDash([])}
 if(h){const[x,y]=P(h);cx.beginPath();cx.moveTo(x-11,y);cx.lineTo(x,y-11);cx.lineTo(x+11,y);cx.lineTo(x+7,y);cx.lineTo(x+7,y+10);cx.lineTo(x-7,y+10);cx.lineTo(x-7,y);cx.closePath();cx.fillStyle='#fff';cx.fill();cx.lineWidth=2;cx.strokeStyle='#0c1b26';cx.stroke()}
 const vai1=andar(),q=pts.map(P);let de=!vai1&&b?P(b):null
 q.forEach((p,i)=>{if(de)for(const[w,c]of[[6,'#fff'],[3,maus[i]===2?'#b3141b':maus[i]?'#b86a00':'#0c1b26']]){cx.beginPath();cx.moveTo(...de);cx.lineTo(...p);cx.lineWidth=w;cx.strokeStyle=c;cx.stroke()}de=p})
 const n=pts.length,alvo=vai1&&e.rota===minha&&!suja?e.passo<n?e.passo:2*n-2-e.passo:-9
 if(vai1&&b&&alvo>=-1){const a=alvo<0?h&&P(h):q[alvo];if(a){cx.beginPath();cx.moveTo(...P(b));cx.lineTo(...a);cx.lineWidth=3;cx.strokeStyle='#0b6b45';cx.stroke()}}
 cx.textAlign='center';cx.textBaseline='middle';cx.font='700 14px system-ui,sans-serif'
 q.forEach(([x,y],i)=>{cx.beginPath();cx.arc(x,y,i===sel?17:14,0,7);cx.fillStyle=maus[i]===2?'#b3141b':i===alvo?'#0b6b45':'#0c1b26';cx.fill();cx.lineWidth=i===sel?4:2;cx.strokeStyle='#fff';cx.stroke();cx.fillStyle='#fff';cx.fillText(i+1,x,y+1)})
 if(b){const[x,y]=P(b);cx.save();cx.translate(x,y);cx.beginPath()
  if(e.rumo>=0){cx.rotate(e.rumo*Math.PI/180);cx.moveTo(0,-15);cx.lineTo(10,12);cx.lineTo(0,6);cx.lineTo(-10,12);cx.closePath()}else cx.arc(0,0,9,0,7)
  cx.fillStyle='#f2b705';cx.fill();cx.lineWidth=2.5;cx.strokeStyle='#0c1b26';cx.stroke();cx.restore()}
 let r=1;for(const v of[2,5,10,20,50,100,200,500,1000,2000])if(v*esc<W*.35)r=v
 cx.fillStyle='#0c1b26';cx.fillRect(12,H-14,r*esc,3);cx.textAlign='left';cx.font='600 13px system-ui,sans-serif';cx.lineWidth=3;cx.strokeStyle='#fff';cx.strokeText(r+' m',12,H-25);cx.fillText(r+' m',12,H-25)
 if(mapa){cx.font='11px system-ui,sans-serif';cx.textAlign='right';cx.fillText('© OpenStreetMap',W-8,H-9)}}

const dedos=new Map;let gesto=null
const sitio=v=>{const r=tela.getBoundingClientRect();return[v.clientX-r.left,v.clientY-r.top]}
const chao=([x,y])=>[vx+(x-W/2)/esc,vy-(y-H/2)/esc]
const perto=([x,y])=>{let m=24,k=-1;pts.forEach((p,i)=>{const a=P(p),d=Math.hypot(a[0]-x,a[1]-y);if(d<=m){m=d;k=i}});return k}
function amplia(f,[x,y]){const a=chao([x,y]);esc=Math.max(.05,Math.min(40,esc*f));const b=chao([x,y]);vx+=a[0]-b[0];vy+=a[1]-b[1];pinta()}
tela.addEventListener('pointerdown',v=>{if(!O)return;try{tela.setPointerCapture(v.pointerId)}catch(_){}
 const p=sitio(v);dedos.set(v.pointerId,p)
 gesto=dedos.size>1?{pinca:true}:{de:p,p,k:andar()?-1:perto(p),t:Date.now()}})
tela.addEventListener('pointermove',v=>{const a=dedos.get(v.pointerId);if(!a||!gesto)return;const p=sitio(v)
 if(dedos.size===2){const o=[...dedos].find(([i])=>i!==v.pointerId)[1],d0=Math.hypot(a[0]-o[0],a[1]-o[1]),d1=Math.hypot(p[0]-o[0],p[1]-o[1])
  vx-=(p[0]-a[0])/2/esc;vy+=(p[1]-a[1])/2/esc;dedos.set(v.pointerId,p);if(d0>10)amplia(d1/d0,[(p[0]+o[0])/2,(p[1]+o[1])/2]);return}
 dedos.set(v.pointerId,p);if(gesto.pinca)return
 if(!gesto.mexe&&Math.hypot(p[0]-gesto.de[0],p[1]-gesto.de[1])<9)return
 gesto.mexe=true
 if(gesto.k>=0&&!andar()){pts[gesto.k]=G(...chao(p));sel=gesto.k;suja=true;confere()}else{vx-=(p[0]-gesto.p[0])/esc;vy+=(p[1]-gesto.p[1])/esc}
 gesto.p=p;pinta()})
function solta(v){const g=gesto;if(!dedos.delete(v.pointerId)||dedos.size)return;gesto=null
 if(!g||g.pinca||v.type==='pointercancel')return
 if(!g.mexe&&!andar()&&Date.now()-g.t<700){
  if(g.k>=0)sel=sel===g.k?-1:g.k
  else if(sel>=0)sel=-1
  else if(pts.length>=30)diz('São 30 pontos no máximo.')
  else{pts.push(G(...chao(g.de)));suja=true}}
 viagem()}
tela.addEventListener('pointerup',solta);tela.addEventListener('pointercancel',solta)
tela.addEventListener('wheel',v=>{if(!O)return;v.preventDefault();amplia(v.deltaY<0?1.2:1/1.2,sitio(v))},{passive:false})
$('mais').onclick=()=>amplia(1.5,[W/2,H/2]);$('menos').onclick=()=>amplia(1/1.5,[W/2,H/2])
$('centra').onclick=()=>{const b=barco()||pts[0];if(b){[vx,vy]=M(b)}else vx=vy=0;pinta()}
addEventListener('resize',()=>pinta())

function usa(t){const m=t&&abre(t);if(!m)return false
 m.l=lados(m);m.fechado=m.aneis.some(a=>a.t==='A')&&!m.aneis.some(a=>a.t==='M');mapa=m;O=m.o;vx=vy=0
 esc=Math.max(.05,(tela.clientWidth||320)/(2*Math.min(m.r,250)));return true}
async function arranca(){
 let novo='';const h=location.hash
 if(h.startsWith('#m=')){try{novo=decodeURIComponent(h.slice(3))}catch(_){}history.replaceState(null,'',location.pathname);$('t2').click()}
 if(novo){if(!usa(novo))diz('O mapa chegou estragado. Volta a passá-lo.')
  else try{const r=await vai('/mapa','POST',novo,8000);diz(r.r===6?'Corta os motores antes de mudar o mapa.':r.r?'A placa não conseguiu guardar o mapa ('+r.r+').':'Mapa guardado na placa.')}catch(_){diz('O mapa não chegou à placa. Tenta outra vez.')}}
 for(let i=0;!mapa&&i<3;i++)try{const t=await vai('/mapa',null,null,8000);usa(t);break}catch(_){}
 pergunta()}
setInterval(()=>{mostra();viagem()},500);arranca()
</script></body></html>)HTML";

#endif
