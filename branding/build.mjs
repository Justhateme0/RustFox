import sharp from "sharp";
import { Resvg } from "@resvg/resvg-js";
import ico from "png-to-ico";
import { mkdirSync, readFileSync as read, writeFileSync as write, readdirSync } from "node:fs";
import { fileURLToPath } from "node:url";
process.chdir(fileURLToPath(new URL(".", import.meta.url)));
const dest = process.argv[2] || "../overlay/browser/branding/unofficial";
mkdirSync("out", {recursive: true});
const fox = read("rustfox.svg","utf8");
const privateFox = fox.replace("#ff923b","#da94ff").replace("#f9541c","#9250ed").replace("#bd2915","#4f1f88").replace("#862611","#411679").replace("#fff2d6","#f6e8ff").replace("#381910","#190837");
const wrap = content => '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128">'+content+'</svg>';
const page = wrap('<path fill="#fff5ec" stroke="#a57760" stroke-width="3" d="M16 4H82L112 34V124H16Z"/><path fill="#efb99e" d="M82 4V34H112Z"/><g transform="translate(22 34) scale(.65)">'+fox.slice(fox.indexOf("<defs>"),fox.lastIndexOf("</svg>"))+'</g>');
const badge = kind => fox.replace('</svg>','<circle cx="97" cy="97" r="30" fill="#48231a" stroke="#fff4e8" stroke-width="4"/><path stroke="#fff4e8" fill="none" stroke-width="6" stroke-linecap="round" stroke-linejoin="round" d="'+(kind==="newtab"?"M84 97h26M97 84v26":"M81 86h32v23H81ZM81 94h32")+'"/></svg>');
const render=(svg,n)=>Buffer.from(new Resvg(svg,{fitTo:{mode:"width",value:n},font:{loadSystemFonts:false}}).render().asPng());
const square=(svg,n)=>sharp(render(svg,Math.max(512,n))).resize(n,n).png().toBuffer();
const save=(name,data)=>write(dest+"/"+name,data);
save("content/about-logo.svg",fox);
write("out/about-logo.svg",fox);
for (let name of ["about-wordmark","firefox-wordmark"]) save("content/"+name+".svg",read("wordmark.svg"));
for (const n of [16,22,24,32,48,64,128,256]){
  const buf=await square(fox,n);
  save("default"+n+".png",buf);
  write("out/default"+n+".png",buf);
}
write("out/rustfox-logo-1024.png",render(fox,1024));
write("out/about-logo-transparent.png",await square(fox,256));
for (const [name,svg] of Object.entries({firefox:fox,firefox64:fox,pbmode:privateFox,document:page,newtab:badge("newtab"),newwindow:badge("newwindow")})){
  let sizes=name==="firefox64"?[16,24,32,48,64]:[16,20,24,32,40,48,64,128,256];
  let buf=await ico(await Promise.all(sizes.map(n=>square(svg,n))));
  save(name+".ico",buf);
  if(name.startsWith("firefox")) write("out/"+name+".ico",buf);
}
for (const name of readdirSync(dest,{recursive:true}).map(s=>s.replaceAll("\\","/")).filter(x=>/^(content\/about|VisualElements|PrivateBrowsing|msix\/Assets\/).*\.png$/.test(x))){
  let {width,height}=await sharp(dest+"/"+name).metadata();
  let src=/private/i.test(name)?privateFox:name.includes("Document")?page:fox;
  let n=Math.round(Math.min(width,height)*(/Tile|VisualElements|PrivateBrowsing/.test(name)?.72:1));
  save(name,await sharp({create:{width,height,channels:4,background:"#00000000"}}).composite([{input:await square(src,n)}]).png().toBuffer());
}
for (const [name,w,h,n,x,y] of [["wizHeader",150,57,46,95,5],["wizHeaderRTL",150,57,46,9,5],["wizWatermark",164,314,110,27,83]]){
  const stride=(3*w+3)&~3;
  const buf=Buffer.alloc(54+stride*h);
  buf.write("BM");
  for (const [i,v] of [[2,buf.length],[10,54],[14,40],[18,w],[22,h],[26,1+24*65536],[34,stride*h]])buf.writeUInt32LE(v,i);
  const pix=await sharp({create:{width:w,height:h,channels:3,background:h>60?"#ffede3":"white"}}).composite([{input:await square(fox,n),left:x,top:y}]).removeAlpha().raw().toBuffer();
  for(let row=0;row<h;row++)for(let col=0;col<w;col++)for(let c=0;c<3;c++)buf[54+(h-row-1)*stride+col*3+c]=pix[(row*w+col)*3+2-c];
  save(name+".bmp",buf);
}
await sharp("valley.png").webp({quality:91}).toFile(dest+"/content/rustfox-valley.webp");
await sharp("night.png").webp({quality:91}).toFile(dest+"/content/rustfox-night.webp");
