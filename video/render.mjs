// RustFox 0.2.1 / 120 BPM. Render in seconds so stills and the film share the same timeline.
import { createCanvas, loadImage, GlobalFonts } from '@napi-rs/canvas';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { fileURLToPath } from 'node:url';
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { soundtrack } from './score.mjs';

process.chdir(fileURLToPath(new URL('.',import.meta.url)));
mkdirSync('output',{recursive:true});
for (const w of [500,700,800]) {
  for(const lang of ['latin','cyrillic']) {
    const font = './node_modules/@fontsource/manrope/files/manrope-'+lang+'-'+w+'-normal.woff2';
    if(!GlobalFonts.registerFromPath(font,lang+w)) throw Error(font);
  }
}
const W=1920,H=1080,rate=30,duration=40;
const canvas=createCanvas(W,H), c=canvas.getContext('2d');
const pi=Math.PI, sin=Math.sin, cos=Math.cos;
const logo = await loadImage(Buffer.from(readFileSync('../branding/rustfox.svg','utf8')
  .replace('width="128" height="128"','width="768" height="768"')));
const wordmark=await loadImage(Buffer.from(readFileSync('../branding/wordmark.svg','utf8')
  .replace('viewBox=', 'width="1062" height="240" viewBox=').replace('context-fill #361f19','#3b211c')));
const images={};
for(const name of ['light','dark','private','balanced','performance','eco','unloaded','restored']){
  images[name] = await loadImage(['light','dark','private'].includes(name)
    ? '../assets/'+name+'.png' : 'frames/'+name+'.png');
}
const clamp=v=>Math.min(1,Math.max(v,0));
const mix=(a,b,t)=>a+(b-a)*t;
const ease=p=>p*p*p*(10+p*(6*p-15));
const go=(t,a,b)=>ease(clamp((t-a)/(b-a)));
const out=(t,a,b)=>1-(1-clamp((t-a)/(b-a)))**4;
function group(fn){ c.save(); fn(); c.restore(); }
function alpha(a,fn){if(a>0)group(()=>{c.globalAlpha*=clamp(a);fn()})}
function box(x,y,w,h,r,fill) {
  c.beginPath();c.roundRect(x,y,w,h,Math.min(w/2,h/2,r));c.fillStyle=fill;c.fill();
}
function disk(x,y,r,color) {
  if(r<=0)return;
  c.beginPath();c.arc(x,y,r,0,2*pi);c.fillStyle=color;c.fill();
}
function line(x1,y1,x2,y2,width,color) {
  c.beginPath();c.moveTo(x1,y1);c.lineTo(x2,y2);c.strokeStyle=color;
  c.lineWidth=width;c.lineCap='round';c.stroke();
}
function font(size,weight=800) {c.font=size+'px cyrillic'+weight+', latin'+weight;}
function text(label,x,y,size,color,weight=800,align='left',tracking=0) {
  font(size,weight);c.fillStyle=color;c.textAlign=align;
  c.letterSpacing=tracking+'px';c.textBaseline='alphabetic';c.fillText(label,x,y);c.letterSpacing='0px';
}
function gradient(top,bottom) {
  let g=c.createLinearGradient(0,0,0,H);g.addColorStop(0,top);g.addColorStop(1,bottom);
  c.fillStyle=g;c.fillRect(0,0,W,H);
}
function orb(x,y,r,rgb,depth) {
  const g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,'rgba('+rgb+','+depth+')');
  g.addColorStop(1,'rgba('+rgb+',0)');c.fillStyle=g;c.fillRect(x-r,y-r,2*r,2*r);
}
function spark(x,y,r,color,rot=0) {
  group(()=>{
    c.translate(x,y);c.rotate(rot);
    c.beginPath();c.moveTo(0,-r);
    for (const [x0,y0,u,v,x1,y1] of [
      [0,-.28,.27,0,1,0],[.27,0,0,.28,0,1],
      [0,.28,-.27,0,-1,0],[-.27,0,0,-.28,0,-1]
    ])c.bezierCurveTo(x0*r,y0*r,u*r,v*r,x1*r,y1*r)
    c.fillStyle=color;c.fill();
  });
}
function pine(x,y,h,color) {
  group(()=>{
    c.translate(x,y);c.scale(h/140,h/140);c.fillStyle=color;
    c.fillRect(-3,-90,6,96);
    for(let n=0;n<5;n++) {
      const w=17+6*n,b=-108+21*n;
      c.beginPath();c.moveTo(0,b-32-n*4);c.quadraticCurveTo(-w*.4,b-4,-w,b);
      c.quadraticCurveTo(-w*.2,b+11,w,b);c.quadraticCurveTo(w*.4,b-3,0,b-32-n*4);c.fill();
    }
  })
}
const ink='#3b211c',cream='#fff4e8',peach='#ffac70',orange='#fa6428';
function horizon(t,night=false,shift=0) {
  gradient(night?'#181623':'#fff9ef',night?'#5d3130':'#ffb17a');
  const sunX=1475+t*4, sunY=770-115*out(t,0,3)+shift;
  orb(sunX,sunY,520,night?'255,175,97':'255,255,191',.25);
  disk(sunX,sunY,118,night?'#ffd18c':'#ff8b43');
  if(night)disk(sunX-46,sunY-42,128,'#392431');
  for(let i=0;i<34;i++){
    const x=(i*127+13*t)%1980,y=54+(i*193)%800-25*t;
    alpha(.28+.19*sin(i+2*t),()=>spark(x,y,3+(i%6),'#fff7dd',t*.13));
  }
  for(let i=0;i<4;i++){
    const color=(night?['#713b39','#512d31','#39202a','#221927']:
      ['#f7955b','#e8753d','#ab4121','#712719'])[i];
    function ground(x){
      const a=x+t*(8+i*8);
      return 763+i*94-180*(Math.abs(x-940)/1030)**2 + (54+i*4)*sin(a/294+2*i)
        + 19*sin(a/91+i)+10*cos(a/53+i)+shift;
    }
    c.fillStyle=color;c.beginPath();c.moveTo(0,H);
    for(let x=0;x<=W;x+=6)c.lineTo(x,ground(x));
    c.lineTo(W,H);c.fill();
    if(i>1)for(let k=0;k<11;k++) {
      const x=(k<6? k*61-70 : 1680+(k-6)*74)-t*(i*8+8);
      pine(x,ground(x)+9,(i===3?200:96)*(1+.4*sin(21*k+i)),color);
    }
  }
  for(let i=0;i<3;i++){
    const x=230+t*44+64*i,y=580+29*sin(i*3+.4*t)-12*t,wing=12+6*sin(4*t+i*.4);
    c.strokeStyle=night?peach:'#9f3f25';c.lineWidth=4;c.lineCap='round';
    c.beginPath();c.moveTo(x-23,y-wing);c.quadraticCurveTo(x-7,y-wing*.85,x,y);
    c.quadraticCurveTo(x+7,y-wing*.85,x+23,y-wing);c.stroke();
  }
}
function mark(t,closing=false){
  const a=out(t,0,.96),b=go(t,.34,1.22),f=go(t,.78,1.47);
  const x=mix(960,589,b),y=391+(1-a)*138;
  group(()=>{
    c.translate(x,y);
    const z=(.44+.56*a)*(1+.072*sin(pi*go(t,.08,.91)));
    c.scale(z,z);c.rotate(-.27*(1-a));c.drawImage(logo,-141,-141,282,282);
  });
  group(()=>{
    c.beginPath();c.rect(754,290,710*b,218);c.clip();
    c.drawImage(wordmark,754-90*(1-b),321,645,146);
  });
  alpha(f,()=>{
    text(closing?'Windows x64     /     #liquidated':'Версия 0.2.1     /     Windows x64',960,606+(1-f)*32,38,ink,700,'center',.35);
  });
  if(closing)alpha(go(t,1.15,1.9),()=>{
    box(629,690,662,91,46,ink);
    text('github.com/Justhateme0/RustFox',960,748,32,cream,700,'center',-.35);
  });
}
function header(t,number,title,sub,night=true) {
  const a=out(t,0,.82);
  alpha(a,()=>{
    const x=110-35*(1-a),col=night?cream:ink,focus=night?peach:'#a6390f';
    text(number,x,106,28,focus,800,'left',1);
    line(x+59,95,x+122,95,3,focus);
    text(title,x+156,116,61,col,800,'left',-1.6);
    text(sub,1810,106,31,night?'#dfc9c4':'#714537',700,'right',-.2);
  });
}
function windowFrame(name,x,y,width,screen) {
  const height=width*840/1360;
  group(()=>{
    c.shadowColor='#220b0c45';c.shadowBlur=44;c.shadowOffsetY=19;
    box(x,y,width,height,23,'#281e20');
  });
  group(()=>{
    c.beginPath();c.roundRect(x,y,width,height,23);c.clip();
    c.translate(x,y);c.scale(width/1360,width/1360);
    c.drawImage(images[name],0,0);screen?.();
  });
  c.beginPath();c.roundRect(x,y,width,height,23);c.strokeStyle='#ffffff45';c.lineWidth=1.5;c.stroke();
}
function arrow(x,y,tap=0) {
  group(()=>{
    c.translate(x,y);c.rotate(-.17);
    const k=1-.18*sin(pi*clamp(tap*2));c.scale(k,k);
    if(tap>0&&tap<1)alpha(1-tap,()=>{
      c.beginPath();c.arc(0,0,10+38*tap,0,2*pi);c.lineWidth=3;c.strokeStyle=peach;c.stroke();
    });
    c.shadowBlur=4;c.shadowColor='#0009';c.shadowOffsetY=2;
    c.beginPath();c.moveTo(0,0);c.lineTo(3,30);c.lineTo(10,23);c.lineTo(15,35);
    c.lineTo(21,32);c.lineTo(16,21);c.lineTo(27,20);c.closePath();
    c.fillStyle='white';c.fill();c.strokeStyle='#18141a';c.lineWidth=2;c.lineJoin='round';c.stroke();
  })
}
function cursor(t,points,taps) {
  let [time,x,y]=points[0];
  for(const [stamp,u,v] of points.slice(1)) {
    if(t<=stamp){
      const f=go(t,time,stamp);
      x=mix(x,u,f);y=mix(y,v,f)+sin(pi*f)*(v-y)*.16;
      break;
    }
    time=stamp;x=u;y=v;
  }
  const tap=taps.filter(s=>t>=s).at(-1)??-10;
  arrow(x,y,(t-tap)/.5);
}
function home(t) {
  const d=go(t,2.4,3.54),z=go(t,0,6);
  gradient('#fff6ec','#f9b484');
  alpha(d,()=>gradient('#171622','#603433'));
  orb(340,840,850,'246,103,34',.26);
  header(t,'01',d<.5?'Светлая тема':'Тёмная тема','Новая вкладка',d>.5);
  const w=1304+74*z;
  const x=(W-w)*.5,y=185+110*(1-out(t,0,.98))-15*z;
  windowFrame('light',x,y,w,()=>{
    if(d>0){
      const k=1520*(1-d)-80;
      group(()=>{
        c.beginPath();c.moveTo(k+76,0);c.lineTo(1360,0);c.lineTo(1360,840);
        c.lineTo(k-76,840);c.clip();c.drawImage(images.dark,0,0);
      });
      if(d<1)line(k+76,0,k-76,840,3,'#ffb17a');
    }
  });
  const a=go(t,0,.76);
  group(()=>{
    c.translate(1755,433+26*sin(t*1.6));c.rotate(t*.06);
    alpha((1-d)*a,()=>{
      disk(0,0,52,'#f87828');
      for(let i=0;i<12;i++){
        c.rotate(pi/6);line(76,0,92,0,7,'#f87828');
      }
    });
    alpha(d,()=>{
      c.beginPath();c.moveTo(15,-71);c.bezierCurveTo(-88,-68,-82,94,37,62);
      c.bezierCurveTo(68,53,80,31,81,18);c.bezierCurveTo(21,62,-41,-19,15,-71);
      c.fillStyle='#ffcb81';c.fill();
      spark(59,-46,17,'#ffe7b0',.18*t);spark(94,-13,10,peach);
    });
  });
  alpha(a,()=>{
    for(let i=0;i<4;i++)spark(122+42*(i%2),406+80*i+12*sin(t+i),10+5*i,d>.5?peach:'#e46830',t*.2);
  });
}
function privateScene(t) {
  gradient('#1b182b','#412961');orb(1420,420,870,'138,106,237',.5);
  for(let i=0;i<32;i++)alpha(.24+.2*sin(t*2+i),()=>spark((131*i)%1920,60+(i*83)%980-t*9,4+i%8,'#eedaff',t*.21));
  const a=out(t,0,.82);
  alpha(a,()=>{
    const x=94-(1-a)*58;
    group(()=>{
      c.translate(x+53,277);c.scale(1.3,1.3);
      c.beginPath();c.moveTo(-36,-20);c.bezierCurveTo(-14,-16,14,-16,36,-20);
      c.lineTo(30,8);c.quadraticCurveTo(23,31,0,9);c.quadraticCurveTo(-23,31,-30,8);
      c.closePath();c.strokeStyle='#cbb1ff';c.lineWidth=4;c.stroke();
      line(-20,-3,-12,0,4,'#cbb1ff');line(20,-3,12,0,4,'#cbb1ff');
    });
    text('Приватное',x,437,86,cream,800,'left',-2.2);
    text('окно',x,533,86,'#c9a7ff',800,'left',-2.2);
    text('История посещений',x,643,38,'#eadff7',500);
    text('не сохраняется.',x,697,38,'#eadff7',500);
    for(const [i,s] of ['Ctrl','Shift','P'].entries()){
      const x0=x+[0,139,302][i],w=[102,125,70][i];
      const p=out(t,.85+i*.16,1.22+i*.16);
      alpha(p,()=>{
        box(x0,780+18*(1-p),w,66,14,'#dbc7ff');
        text(s,x0+w/2,824+18*(1-p),29,'#341d51',800,'center');
        if(i<2)text('+',x0+w+18,823,28,'#dbc7ff',700,'center');
      });
    }
  });
  const x=667+340*(1-a)-46*go(t,0,4);
  windowFrame('private',x,158-24*go(t,0,4),1240);
}
function manager(t) {
  const detail=t>=6;
  gradient('#201c26','#382528');
  orb(1300,740,940,'242,100,35',.19);
  const restored=t>=10;
  if(!detail)header(t,'02','Три режима памяти','about:unloads');
  else header(t-6,'03',restored?'Вкладка снова открыта':'Выгрузка вручную',restored?'rust-lang.org':'about:unloads');
  // Keyframe the camera in browser coordinates so pointer and target stay attached.
  let a=go(t,1.02,1.98)*(1-go(t,5.63,6.58));
  let b=go(t,7.88,9.37)*(1-go(t,10.06,10.9));
  const w=1360+1360*a+592*b;
  const x=280-1140*a-306*b;
  const y=178+104*(1-out(t,0,.9))-234*a+18*b;
  const img = t>=10?'restored': t>=7.5?'unloaded' : t>=5.5?'balanced':t>=4?'performance':t>=2.5?'eco':'balanced';
  group(()=>{
    c.beginPath();c.rect(0,156,W,H-156);c.clip();
    windowFrame(img,x,y,w,()=>{
      alpha(a*.93,()=>{
        c.beginPath();c.rect(0,0,1360,840);c.roundRect(795,226,418,172,26);
        c.fillStyle='#141118';c.fill('evenodd');
      });
      alpha(go(t,.65,1.1)*(1-go(t,10.2,10.65)),()=>cursor(t,
        [[0,704,614],[.68,704,614],[2.5,1140,306],[3.1,1140,306],[4,915,307],
        [4.67,915,307],[5.5,1040,306],[6.36,1040,306],[7.5,1179,476],
        [8.04,1179,476],[10,361,23],[10.27,361,23],[11.4,674,452]],
        [2.5,4,5.5,7.5,10]));
    });
  });
  alpha(a,()=>{
    const active=t>=5.5?'balanced':t>=4?'performance':t>=2.5?'eco':'balanced';
    const copy={
      performance:['Performance','Вкладки остаются','в памяти дольше.'],
      balanced:['Balanced','Режим по умолчанию','для обычной работы.'],
      eco:['Eco','Фоновые вкладки','выгружаются раньше.']
    }[active];
    text(copy[0],110,452,46,peach,800);
    text(copy[1],110,557,50,cream,700,'left',-1);
    text(copy[2],110,625,50,cream,700,'left',-1);
  });
}
function graph(t,eco=false) {
  const a=out(t,.06,.85),col=eco?peach:'#aa3f16',fg=eco?cream:ink;
  if(eco)gradient('#221d27','#42272a');else gradient('#fff9f0','#ffdebf');
  orb(1700,800,860,eco?'248,112,38':'255,160,79',.18);
  header(t,eco?'05':'04',eco?'Пять минут в Eco':'Пять открытых сайтов',eco?'RustFox 0.2.1':'Balanced',eco);
  const data=eco?[665.5,330.3]:[546.6,489.6];
  const labels=eco?['До простоя','После простоя']:['RustFox 0.2.0','RustFox 0.2.1'];
  const desc=eco?'Четыре из пяти вкладок выгрузились и восстановились при выборе.':
    'Все пять сайтов остались загружены. Число процессов снизилось с 12 до 11.';
  alpha(a,()=>text(desc,110,220+(1-a)*24,38,fg,500));
  const pct=(1-data[1]/data[0])*100;
  const growth=go(t,1.44,2.53);
  const big='−'+pct.toFixed(1).replace('.',',')+'%';
  alpha(growth,()=>{
    text(big,1778,518+(1-growth)*70,163,col,800,'right',-7);
    text('физической памяти',1776,596,40,fg,700,'right',-.6);
  });
  for(const [i,n] of data.entries()){
    const x=112,y=362+i*226;
    const p=out(t,.32+i*.62,1.54+i*.62);
    alpha(p,()=>{
      text(labels[i],x,y,40,fg,700,'left',-.7);
      text(n.toFixed(1).replace('.',',')+' МиБ',1095,y,43,fg,800,'right',-.7);
      box(x,y+47,983,74,38,eco?'#ffffff14':'#79321213');
      box(x,y+47,983*n/data[0]*p,74,38,i===0?(eco?'#b39d9e':'#ac8170'):orange);
    });
  }
  alpha(go(t,.38,1.05),()=>{
    line(110,837,1810,837,2,eco?'#fff5ed36':'#6d31152d');
    const caption=eco?'Локальный тест  ·  5 страниц по 64 МиБ данных':'Публичные сайты  ·  чистый профиль';
    text(caption,110,920,34,fg,700);
    text('Windows x64  /  Headless',1810,920,31,col,700,'right');
    text('Working Set – Private   ·   Результат одного прогона',110,982,30,fg,500);
  });
}
function shutter(t) {
  const p=go(t,-.4,.4);
  if(p<=0||p>=1)return;
  group(()=>{
    c.translate(W*(1-p)*3.1-W*1.68,0);c.transform(1,0,-.23,1,0,0);
    c.fillStyle='#ff8d49';c.fillRect(0,0,1.65*W,H);
    c.fillStyle='#f95721';c.fillRect(0,0,1.28*W,H);
    c.fillStyle='#ffbb7a';c.fillRect(0,0,156,H);
  })
}
function draw(t) {
  if(t<4){horizon(t);mark(t)}
  else if(t<10)home(t-4);
  else if(t<14)privateScene(t-10);
  else if(t<26)manager(t-14);
  else if(t<31)graph(t-26);
  else if(t<36)graph(t-31,true);
  else {horizon(t-36,false,60);mark(t-36,true)}
  for(const time of [4,10,14,26,31,36])shutter(t-time);
}

const filename = '../dist/RustFox-0.2.1-tour.mp4';
if(process.argv.includes('--stills')){
  for (const t of [0.6,2.7,4,5.8,7.1,9,12.4,15,17,18.6,20.8,21.8,23.5,25.4,29,34,39]){
    draw(t);writeFileSync('output/'+t+'.png',canvas.toBuffer('image/png'));
  }
} else {
  mkdirSync('../dist',{recursive:true});
  soundtrack('output/music.pcm',duration);
  const ff=spawn('ffmpeg',['-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgba',
    '-s','1920x1080','-r',String(rate),'-i','pipe:0','-f','s16le','-ar','48000','-ac','2','-i','output/music.pcm',
    '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709',
    '-color_trc','bt709','-color_primaries','bt709','-c:v','libx264','-preset','veryfast','-crf','16',
    '-threads','6','-c:a','aac','-b:a','192k','-af','loudnorm=I=-16:TP=-1.5:LRA=9','-ar','48000',
    '-metadata','title=RustFox 0.2.1','-metadata','artist=#liquidated','-movflags','+faststart',filename],
    {stdio:['pipe','inherit','inherit'],windowsHide:true});
  const done=once(ff,'close');
  for(let f=0;f<duration*rate;f++){
    draw(f/rate);
    // Copy before reusing the surface on the next frame.
    if(!ff.stdin.write(Buffer.from(canvas.data())))await once(ff.stdin,'drain');
    if(f%120===0)console.log(f+'/'+duration*rate);
  }
  ff.stdin.end();
  const [code]=await done;
  if(code)throw Error('ffmpeg exited '+code);
  console.log('Wrote '+filename);
}
