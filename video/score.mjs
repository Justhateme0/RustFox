// Original stereo score. All sound comes from oscillators and seeded noise.
import { writeFileSync } from 'node:fs';

export function soundtrack(file, duration) {
  const hz = 48000, len = hz * duration;
  const left = new Float32Array(len), right = new Float32Array(len);
  const tau = 2 * Math.PI, sin = Math.sin;
  let seed = 0xF09;
  const random = () => (seed = Math.imul(seed, 1664525) + 1013904223 >>> 0) / 2147483648 - 1;
  function play(start, seconds, gain, pan, wave) {
    const first = Math.round(start * hz), end = Math.min(len - first, Math.round(seconds * hz));
    const l = gain * Math.sqrt(1 - pan), r = gain * Math.sqrt(1 + pan);
    for (let i=0; i<end; ++i) {
      const t = i/hz, sample = wave(t, t/seconds) * Math.min(1, (end-i)/500);
      left[first+i] += l * sample;
      right[first+i] += r * sample;
    }
  }
  function note(start, midi, level, pan=0, decay=3.2) {
    const omega = tau * 440 * 2 ** ((midi-69)/12);
    play(start, 2.4, level, pan, t => {
      const x = t * omega;
      return Math.min(1,t*120) * Math.exp(-t*decay) * (
        sin(x + .24*sin(x*2.002)*Math.exp(-t*9)) + .29*sin(x*2.001)*Math.exp(-t*5) +
        .12*sin(x*3.003)*Math.exp(-t*8) + .1*sin(x*.997));
    });
  }
  function sweep(time, len=.65) {
    let low = 0, mid = 0;
    play(time-len*.72, len, .08, .14, (t,x) => {
      low += .015*(random()-low);
      mid += (.04+.2*x)*(low-mid);
      return (low-mid)*5*sin(Math.PI*x)**3;
    });
  }
  // 120 BPM, two seconds per bar. The final cadence lands with the fox.
  const chords = [
    [38,57,61,64,66,69], [42,57,61,64,68,73],
    [35,54,59,61,66,69], [33,52,57,61,64,71],
    [38,54,57,61,64,69], [35,54,57,61,66,71],
    [31,55,59,62,66,69], [33,52,57,59,64,69]
  ];
  const order = [0,1,2,3,4,5,6,7,0,1,2,3,4,5,6,7,2,3,0,0];
  const melody = [1,4,2,5,3,2,4,3];
  for(let bar=0;bar<20;bar++){
    const chord = chords[order[bar]], start = bar*2;
    if(bar === 19) break;
    for(let i=1;i<=5;i++){
      const w=tau*440*2**((chord[i]-69)/12);
      play(start+i*.013, 3.2, .029, (i-3)*.33, (t,x)=>
        Math.min(1,t*3.5)*Math.min(1,(1-x)*2.5)*
        (.65*sin(t*w)+.35*sin(t*w*1.003)+.25*sin(2*t*w)));
    }
    const root=tau*440*2**((chord[0]-69)/12);
    play(start, 1.94, .152, 0, t=>Math.min(1,t*38) * Math.exp(-t*1.25)*
      (sin(root*t)+.18*sin(root*2*t)));
    const sequence=bar===18 ? [0,1,2,4] : bar%2 ? [0,2,3,6] : [0,1,3,4,6,7];
    for(const beat of sequence){
      const midi=chord[melody[(beat+bar%2*2)%8]]+(beat%3===0 ? 12 : 0);
      const time=start+beat*.25;
      note(time,midi,beat===0?.104:.065,(beat%3-1)*.34);
      note(time+.375,midi,.019,.55);
    }
    if(bar<2 || bar===18 || bar===5 || bar===6) continue;
    for(let i=0;i<4;i++){
      const at=start+i*.5;
      if(i!==3 || bar%2) play(at,.34,.19,0,t=>Math.min(1,t*320)*
        sin(tau*(49*t+1.6*(1-Math.exp(-45*t))))*Math.exp(-t*13));
      if(i%2){
        let last=0;
        play(at,.22,.043,.1,t=>{
          const n=random(), a=n-last;last=n;
          return (a*.55+.6*sin(1130*t))*Math.exp(-t*22);
        });
      }
      let last=0;
      play(at+.25,.13,.024,i%2?-.4:.4,t=>{
        const n=random(), a=n-last;last=n;return a*Math.exp(-t*45);
      });
    }
  }
  for(const time of [4,7,10,14,20,24,26,31,36])sweep(time);
  for(const time of [16.5,18,19.5,21.5,24]){
    note(time,86,.065,-.25,17);note(time+.04,93,.04,.32,19);
  }
  for(let i=0;i<3;i++)note(36.03+i*.105,[74,81,85][i],.12,(i-1)*.22,1.8);
  const pcm = Buffer.alloc(len*4);
  for(let i=0;i<len;i++){
    const fade = Math.min(1,i/3200,(len-i)/(hz*1.2));
    for(let c=0;c<2;c++){
      const a=c?right:left, b=c?left:right;
      const x=a[i]+.13*(b[i-5903]||0)+.07*(a[i-13823]||0);
      pcm.writeInt16LE(Math.round(29600*fade*Math.tanh(x*1.65)),i*4+c*2);
    }
  }
  writeFileSync(file,pcm);
}
