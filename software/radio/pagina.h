// Pagina do telemovel. Um so ficheiro, sem nada vindo da internet: a rede da
// placa nao tem saida. Pensada para o sol e para um polegar.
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
#ligar{position:relative;overflow:hidden;min-height:56px;background:#fff;color:var(--anda);border:2px solid var(--anda);touch-action:none}
#ligar i{position:absolute;inset:0;background:var(--anda);opacity:.22;transform:scaleX(0);transform-origin:left}
#ligar.preme i{transform:scaleX(1);transition:transform 1.2s linear}
#ligar:disabled{color:var(--suave);border-color:var(--linha);background:none;cursor:default}
#aviso{min-height:1.4em;margin:8px 0 2px;font-weight:600}
dl{display:grid;grid-template-columns:1fr 1fr;gap:12px 18px;margin-top:10px}
dt{color:var(--suave);font-size:15px}
dd{font-weight:600;font-variant-numeric:tabular-nums}
.largo{grid-column:1/-1}
footer{position:sticky;bottom:0;padding:10px 18px calc(14px + env(safe-area-inset-bottom));background:var(--fundo)}
#cortar{min-height:92px;font-size:30px;letter-spacing:.04em;background:var(--corte);color:#fff;touch-action:none}
#cortar:active{background:#8d0d13}
</style></head><body>
<header><b>SAILSAFE</b><span id="lig" role="status">A ligar…</span></header>
<main>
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
const PI=['calado','desarmado','armado','a navegar']
let e=null,visto=0,aPedir=0,espera=0,falhou='',desde=0,mostrado=''
const put=(i,t)=>{if($(i).textContent!==t)$(i).textContent=t}
function passo(i,ok,t){$(i).className=ok||t==='–'?'':'nao';const s=$(i).lastElementChild;if(s.textContent!==t)s.textContent=t}
function mostra(){
 const vivo=e&&Date.now()-visto<2000,lig=vivo?e.lig:0,ok=lig===2
 put('lig',!vivo?'Telemóvel sem ligação':ok?'Ligado ao barco':lig?'A ligar ao barco…':'Sem barco')
 $('lig').className=ok?'':'mau'
 let t,p
 if(!vivo){t='Este telemóvel perdeu a placa';p='Liga-te à rede Wi-Fi SAILSAFE. O interruptor da placa de terra continua a cortar.'}
 else if(!ok){t=lig?'O barco ainda não responde':'Sem ligação ao barco';p='Sem ouvir a terra, o barco corta os motores ao fim de 3 segundos.'}
 else if(e.fechado){t=e.seguir?'Motores com corrente':'A cortar…';p=e.seguir?'Podem arrancar a qualquer momento.':'Ainda sem confirmação do barco.'}
 else{t=e.pend?'A ligar…':'Motores cortados';p=MOTIVO[e.motivo]||''}
 put('titulo',t);put('porque',p);$('estado').className=ok&&e.fechado?'anda':''
 const b=vivo&&(e.banc||e.bancT),x=vivo&&e.erro
 $('faixa').hidden=!b&&!x
 put('faixa',x?'Avaria no rádio da placa de terra ('+e.erro+').':b?'Modo de bancada: '+(e.banc?'o barco não espera pelo Raspberry Pi. ':'')+(e.bancT?'O interruptor de terra está a ser ignorado. ':'')+'Não usar na água.':'')
 passo('p1',vivo&&e.chave,!vivo?'–':e.bancT?'ignorado':e.chave?'pode andar':'em corte')
 passo('p2',ok,!vivo?'–':ok?'sim':'não')
 passo('p3',ok&&(e.pi===1||e.banc||e.fechado&&e.pi>1),ok?PI[e.pi]||'?':'–')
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
function vai(url,m){const c=new AbortController,t=setTimeout(()=>c.abort(),1500)
 return fetch(url,{method:m||'GET',cache:'no-store',headers:{'X-Sailsafe':'1'},signal:c.signal}).then(r=>{if(!r.ok)throw 0;return r.json()}).finally(()=>clearTimeout(t))}
async function pergunta(){try{e=await vai('/estado');visto=Date.now()}catch(_){}mostra();setTimeout(pergunta,400)}
async function corta(){
 if(navigator.vibrate)navigator.vibrate(60)
 larga();espera=0;falhou='';const n=++aPedir
 for(let i=0;i<5&&n===aPedir;i++){try{await vai('/cortar','POST');falhou='';mostra();return}catch(_){falhou='O corte não chegou à placa. Usa o interruptor.';mostra();await new Promise(r=>setTimeout(r,200))}}
}
let preme=0
function larga(){clearTimeout(preme);preme=0;$('ligar').classList.remove('preme')}
function segura(){if($('ligar').disabled||preme)return
 $('ligar').classList.add('preme')
 preme=setTimeout(async()=>{larga();falhou='';const n=++aPedir
  try{const r=await vai('/ligar?c='+e.cortes,'POST');if(n!==aPedir)return
   if(r.r===0)espera=Date.now();else falhou={2:'O interruptor da placa de terra está em corte.',3:'Houve um corte entretanto. Tenta outra vez.'}[r.r]||'O barco não está a responder.'}
  catch(_){if(n!==aPedir)return;await corta();falhou=falhou||'A ordem não chegou à placa. Ficou cortado.'}mostra()},1200)}
$('cortar').addEventListener('pointerdown',corta)
$('cortar').addEventListener('click',v=>{if(v.detail===0)corta()})
const L=$('ligar')
L.addEventListener('pointerdown',segura)
for(const n of['pointerup','pointercancel','pointerleave','blur'])L.addEventListener(n,larga)
L.addEventListener('keydown',v=>{if((v.key===' '||v.key==='Enter')&&!v.repeat){v.preventDefault();segura()}})
L.addEventListener('keyup',larga)
document.addEventListener('contextmenu',v=>v.preventDefault())
document.addEventListener('visibilitychange',larga)
setInterval(mostra,500);pergunta()
</script></body></html>)HTML";

#endif
