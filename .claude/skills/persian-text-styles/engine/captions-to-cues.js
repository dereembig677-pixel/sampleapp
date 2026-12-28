// Turn a word-timed transcript into caption cues in a saved text style (default: reel-glow).
// usage: node captions-to-cues.js <words.json> <cues.json> [--style=reel-glow] [--w=1080] [--h=1920]
//                                  [--maxWords=8] [--gap=0.45] [--early=0.07] [--hold=0.35]
// words.json: [{"word":"اگر","start":13.52,"end":13.70}, …]  (also accepts {words:[…]} or Whisper
//   {segments:[{words:[…]}]}). Mark words in the transcript before converting:
//   *word = yellow glow keyword · !word = red neon · put ـ inside a word for the animated kashida («بنظـر»).
// Blocks break on pauses longer than --gap, on . ! ? ؟ … at a word's end, or on a word ending in || ;
// groups longer than --maxWords are cut into equal parts (no orphan words).
// Lines: a word ending in | ends the top line (split by meaning, like the reference). Otherwise blocks of
// up to 3 words are one big line, longer ones split in half (top line gets the smaller half).
const fs=require('fs');
const a=process.argv.slice(2), fl=Object.fromEntries(a.filter(x=>x.startsWith('--')).map(x=>x.slice(2).split('=')));
const [inp,out]=a.filter(x=>!x.startsWith('--'));
const num=(k,d)=>fl[k]!==undefined?+fl[k]:d;
const style=fl.style||'reel-glow', W=num('w',1080), H=num('h',1920), maxW=num('maxWords',8), gap=num('gap',.45), early=num('early',.07), hold=num('hold',.35);
let raw=JSON.parse(fs.readFileSync(inp,'utf8'));
let words=Array.isArray(raw)?raw:raw.words||(raw.segments||[]).flatMap(s=>s.words||[]);
words=words.map(w=>({t:String(w.word??w.text).trim(),s:+w.start,e:+w.end})).filter(w=>w.t);
const groups=[];let cur=[];
words.forEach(w=>{const prev=cur.at(-1);
  if(cur.length&&(w.s-prev.e>gap||/[.!?؟…]$/.test(prev.t)||prev.t.endsWith('||'))){groups.push(cur);cur=[]}
  cur.push(w)});if(cur.length)groups.push(cur);
const blocks=[];for(const g of groups){const parts=Math.ceil(g.length/maxW), size=Math.ceil(g.length/parts);
  for(let i=0;i<g.length;i+=size)blocks.push(g.slice(i,i+size))}
for(const b of blocks)for(const w of b){w.br=/\|$/.test(w.t)&&!w.t.endsWith('||');w.t=w.t.replace(/\|+$/,'')}
const cues=blocks.map((b,bi)=>{const t0=Math.max(0,b[0].s-early), next=blocks[bi+1]?.[0].s;
  let end=b.at(-1).e+hold;if(next!==undefined)end=Math.min(end,next-early-.02);
  const n=b.length, m=b.findIndex(w=>w.br), k=m>=0&&m<n-1?m+1:Math.floor(n/2);
  const L=(m<0&&n<=3)?[b]:[b.slice(0,k),b.slice(k)];
  return{style:'glow-caption',textStyle:style,t:+t0.toFixed(3),dur:+Math.max(.6,end-t0).toFixed(3),
    lines:L.length===1?[{text:L[0].map(w=>w.t).join(' '),big:true}]:L.map(l=>l.map(w=>w.t).join(' ')),
    times:L.map(l=>l.map(w=>+(Math.max(0,w.s-early-t0)).toFixed(3)))}});
fs.writeFileSync(out,JSON.stringify({w:W,h:H,textStyle:style,cues},null,1));
console.log(`wrote ${out}: ${cues.length} caption blocks from ${words.length} words`);
