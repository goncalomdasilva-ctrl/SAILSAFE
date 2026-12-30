// A cadeia toda num PC: pagina, placa TERRA, placa BARCO e main.py, uma viagem inteira
// no lago do Campo Grande com 15 % das mensagens de radio perdidas. Um minuto.
//   PYTHON=python3 node software/radio/tests/pc/cadeia.js [perdas] [numero]
// O numero deixa correr varios ao mesmo tempo.
// Precisa de g++, playwright (com chromium) e pyserial. So em Linux.
const {chromium}=require('playwright'),fs=require('fs'),vm=require('vm'),{spawn}=require('child_process')
const path=require('path'),os=require('os'),R=path.resolve(__dirname,'../../../..'),N=+process.argv[3]||0,PORTA=48080+N,S=fs.mkdtempSync(path.join(os.tmpdir(),'cadeia-')),PLACA=S+'/placa',dorme=ms=>new Promise(r=>setTimeout(r,ms))
require('child_process').execFileSync('g++',['-std=c++17','-g','-fsanitize=address,undefined','-I'+__dirname+'/falsos','-o',PLACA,__dirname+'/placa.cpp','-lpthread'],{stdio:'inherit'})
const casaT=fs.readFileSync(R+'/website/mapa.html','utf8'),placaT=fs.readFileSync(R+'/software/radio/pagina.h','utf8'),f={}
const bl=(t,a,b)=>t.slice(t.indexOf(a),t.indexOf(b,t.indexOf(a)))
vm.runInNewContext(bl(casaT,'const RAIO=','const $=')+';Object.assign(f,{margem,escreve})',{f});vm.runInNewContext(bl(placaT,'const K=','const cosO=')+bl(placaT,'const ABC=','// Cada troco')+';Object.assign(f,{abre,lados,dSS,naAgua:(m,q)=>{mapa=m;return naAgua(q)}})',{f})
const C=[38.7553,-9.1526],T=f.escreve(C,400,f.margem(JSON.parse(fs.readFileSync(R+'/software/radio/tests/dados/campo_grande.json')),C,400)).texto,M=f.abre(T),L=f.lados(M)
let melhor=[0,[0,0]];for(let x=-150;x<=100;x+=3)for(let y=0;y<=200;y+=3)if(f.naAgua(M,[x,y])){const d=Math.min(...L.map(s=>f.dSS([x,y],[x,y],s[0],s[1])));if(d>melhor[0])melhor=[d,[x,y]]}
const [ox,oy]=melhor[1],gr=[C[0]+oy/111194.93,C[1]+ox/(111194.93*Math.cos(C[0]*Math.PI/180))];console.log('barco a',melhor[0].toFixed(0),'m da margem')
let falhas=0;const t0=Date.now(),ve=(c,m,x='')=>{if(!c)falhas++;console.log(((Date.now()-t0)/1000).toFixed(1).padStart(5),c?'OK   ':'FALHA',m,c?'':x)}
let acabou=false;const filhos=[],corre=(c,a,env={})=>{const p=spawn(c,a,{env:{...process.env,...env}});p.txt='';for(const o of[p.stdout,p.stderr])o.on('data',d=>p.txt+=d);p.on('exit',(c,s)=>{if(!acabou)console.log('      ',a[0],'acabou sozinho:',c,s,p.txt.slice(-1500))});filhos.push(p);return p}
;(async()=>{for(const d of['b','t']){fs.mkdirSync(S+'/'+d)}
 const perdas={PERDAS:process.argv[2]||'0.15',RADIO:''+(47000+10*N)},B=corre(PLACA,['BARCO','1',S+'/b'],perdas),TT=corre(PLACA,['TERRA',''+PORTA,S+'/t'],perdas);await dorme(700)
 const P=corre(process.env.PYTHON||'python3',[__dirname+'/pi.py',S+'/b/serie','--sim-motores','--sim-em',gr.map(v=>v.toFixed(7)).join(',')])
 const br=await chromium.launch(),p=await(await br.newContext({viewport:{width:390,height:844},hasTouch:true,isMobile:true})).newPage(),errs=[];p.on('pageerror',e=>errs.push(String(e)))
 const X=i=>p.innerText('#'+i),ate=async(c,ms,m)=>{const f=Date.now()+ms;while(Date.now()<f){if(await c())return ve(1,m);await dorme(50)}ve(0,m,[await X('rota'),await X('recado'),JSON.stringify(await(await fetch(`http://localhost:${PORTA}/estado`)).json())].join(' | '))}
 const seg=async(i,ms)=>{const h=await(await p.$('#'+i)).boundingBox();await p.mouse.move(h.x+60,h.y+20);await p.mouse.down();await dorme(ms);await p.mouse.up()}
 const est=async()=>(await fetch(`http://localhost:${PORTA}/estado`)).json()
 const rel=()=>(B.txt.match(/(\d+) RELES (\d)/g)||[]).map(x=>x.split(' RELES '))
 try{
 await p.goto(`http://localhost:${PORTA}/#m=${T}`);await ate(async()=>fs.existsSync(S+'/t/mapa.txt')&&fs.readFileSync(S+'/t/mapa.txt','utf8')===T,4000,'mapa guardado na placa, igual')
 await p.click('#t2');await ate(async()=>/Ligado ao barco|em simulação/.test(await p.innerText('header')),9000,'barco ligado');await ate(async()=>{const e=await est();return e.gps&&e.sim&&e.pi===1},9000,'posicao simulada chega ao telemovel, marcada')
 await ate(()=>p.evaluate('!!barco()'),3000,'a pagina ja sabe onde esta o barco');await p.click('#centra');for(let i=0;i<4;i++)await p.click('#mais').catch(()=>{});await dorme(300)
 const cx=await(await p.$('#mapa')).boundingBox(),bar=await p.evaluate(()=>{const c=document.getElementById('mapa');return[vx,vy,esc,c.clientWidth,c.clientHeight]});console.log('      escala',bar[2].toFixed(1),'pixeis por metro')
 for(const[a,b]of[[7,0],[7,7],[0,9]]){const q=await p.evaluate(([x,y])=>[W/2+(x-vx)*esc,H/2-(y-vy)*esc],[ox+a,oy+b]);await p.touchscreen.tap(cx.x+q[0],cx.y+q[1]);await dorme(80)}
 ve((await p.evaluate('pts.length'))===3,'tres pontos',await p.evaluate('pts.length'));await p.click('#enviar');await ate(()=>p.isVisible('#ir'),8000,'o barco tem a rota');ve((await est()).pi===1,'e continua parado')
 await seg('ir',1300);await ate(async()=>/não têm corrente/.test(await X('recado')),5000,'sem corrente, recusa e diz porque')
 await p.click('#t1');await seg('ligar',1600);await ate(async()=>(await est()).fechado===1,5000,'LIGAR: reles fechados');await p.click('#t2')
 await seg('ir',1300);await ate(async()=>(await est()).pi===3,5000,'comeca');await ate(async()=>(await est()).passo>=1,40000,'passou o ponto 1')
 ve((await est()).fechado===1,'reles fechados antes do corte');const n=rel().length,tc=Date.now();await p.locator('#cortar').tap();while(rel().length===n&&Date.now()-tc<3000)await dorme(5);ve(rel().length>n&&Date.now()-tc<700,'CORTAR abre os reles',Date.now()-tc);console.log('      ',Date.now()-tc,'ms do dedo aos reles')
 await ate(async()=>(await est()).pi===1,3000,'e o Pi desarma');const passo=(await est()).passo
 await p.click('#t1');await seg('ligar',1600);await ate(async()=>(await est()).fechado===1,5000,'volta a ligar');await dorme(1500);ve((await est()).pi===1,'mas nao anda sozinho');await p.click('#t2')
 ve(/continuar/.test(await X('ir')),'oferece continuar',await X('ir'));await seg('ir',1300);await ate(async()=>{const e=await est();return e.pi===3&&e.passo===passo},5000,'continua onde ficou')
 await ate(async()=>(await est()).passo>=2,40000,'passou o ponto 2');await p.click('#volta');await ate(async()=>(await est()).passo>=3,4000,'Voltar ja: vira para tras');await ate(async()=>/A voltar|casa/.test(await X('rota')),1500,'e a pagina diz')
 await dorme(1200);await ate(async()=>{const e=await est();return e.fim===1&&e.passo===6&&e.pi===1},70000,'passou pelos pontos e chegou a casa, desarmado')
 ve(!errs.length,'pagina sem erros',errs);ve(!/runtime error|Sanitizer/.test(B.txt+TT.txt),'placas sem erros de memoria',(B.txt+TT.txt).slice(-400))
 }catch(e){ve(0,'rebentou',String(e).slice(0,300))}
 if(falhas)console.log(P.txt.split('\n').slice(-12).join('\n'),'\nBARCO',B.txt.slice(-400),'\nTERRA',TT.txt.slice(-1500));console.log(falhas,'falhas');acabou=true;for(const x of filhos)x.kill();await br.close();fs.rmSync(S,{recursive:true,force:true});setTimeout(()=>process.exit(falhas?1:0),500)})()
