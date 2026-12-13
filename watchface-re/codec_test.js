const fs=require('fs');
const html=fs.readFileSync(__dirname+'/index.html','utf8');
const code=html.split('/*CODEC-START*/')[1].split('/*CODEC-END*/')[0];
const {encTile,encBlock,buildDial,decBlock}=new Function(code+';return {encTile,encBlock,buildDial,decBlock}')();
for(const name of [...process.argv.slice(2)]){
  const orig=new Uint8Array(fs.readFileSync(name));
  const a=decBlock(orig,0x100), b=decBlock(orig,(a.end+3)&~3);
  const re=buildDial(a.img,b.img,orig.slice(-2));
  let diff=0,first=-1;for(let i=0;i<Math.max(re.length,orig.length);i++)if(re[i]!==orig[i]){diff++;if(first<0)first=i}
  console.log(name,'orig',orig.length,'rebuilt',re.length,'differing bytes',diff,'first diff at',first>=0?'0x'+first.toString(16):'-');
  // round trip of rebuilt
  const a2=decBlock(re,0x100),b2=decBlock(re,(a2.end+3)&~3);
  console.log('  round-trip pixels equal:', a2.img.every((v,i)=>v===a.img[i]) && b2.img.every((v,i)=>v===b.img[i]));
}
// worst-case tile: all different pixels
const t=encTile(Array.from({length:64},(_,i)=>i*1000));console.log('worst tile bytes',t.length);
