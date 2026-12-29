const fs=require('fs'),ac=require('acorn'),{minify}=require('terser');
const file=fs.readFileSync(process.argv[2],'utf8'),mask=JSON.parse(fs.readFileSync('mask.json'));
const i0=file.indexOf('<script>')+8,i1=file.lastIndexOf('</script>');
let js=file.slice(i0,i1).replace(/'(#version 300 es\\n[^']*)'/,'`$1`');
const word=/[\w$]/;
// ---- cut into the smallest pieces that may stand apart. t text, sp: needs a gap before it, stick: must stay on the line of the piece before
const out=[];const push=(t,sp,stick)=>out.push({t,sp,stick:!!stick});
const glsl=(s,first)=>{let m,gap=false;const re=/(\/\/[^\n]*|\s+)|(#version 300 es(?:\\n|\n))|((?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?u?)|([A-Za-z_]\w*)|(<<|>>|\+\+|--|[-+*\/<>=!]=|&&|\|\||.)/ys;
 while(re.lastIndex<s.length&&(m=re.exec(s))){if(m[1]){gap=true;continue}
  if(m[2]){push('#version 300 es\\n',false,true);gap=false;continue}
  const t=m[0],p=out[out.length-1].t;push(t,(word.test(p.at(-1))||p.at(-1)==='.')&&(word.test(t[0])||t[0]==='.')&&gap||gap&&/[-+*\/<>=!&|]$/.test(p)&&/^[-+*\/<>=!&|]/.test(t),first);first=false;gap=false}};
const toks=[...ac.tokenizer(js,{ecmaVersion:2022,sourceType:'script',allowAwaitOutsideFunction:true})];let prev=null;
for(const t of toks){const s=js.slice(t.start,t.end),n=t.type.label;if(n==='template'){glsl(s,false);prev=t;continue}
 const p=out.length?out[out.length-1].t:'',gap=prev&&t.start>prev.end;
 const stick=n==='=>'||n==='++/--'||/^(return|break|continue|throw|async)$/.test(p);
 push(s,gap&&(word.test(p.at(-1)||'')&&word.test(s[0])||/[-+\/<>=]$/.test(p)&&/^[-+\/<>=]/.test(s)),stick);prev=t}
// ---- groups that stay together
const G=[];for(const o of out){if(o.stick&&G.length)G[G.length-1].t+=(o.sp?' ':'')+o.t;else G.push({t:o.t,sp:o.sp})}
let seed=7;const rnd=()=>(seed=seed*16807%2147483647)/2147483647;
let k=0;const lines=[];
const fill=n=>n<4?' '.repeat(n):'/*'+'~'.repeat(n-4)+'*/';
let inT=false; // both languages take /* */
for(const row of mask.rows){if(k>=G.length)break;let L='';let y=lines.length;
 for(const[a,b]of row){if(k>=G.length)break;const w=b-a;L=L.padEnd(a);const parts=[];let len=0;
  while(k<G.length){const g=G[k],s=(parts.length&&g.sp?1:0);if(len+s+g.t.length>w)break;parts.push([s?' ':'',g.t]);len+=s+g.t.length;k++}
  let left=w-len;if(!parts.length){L+=fill(w);continue}
  if(left>=9){parts.push(['',fill(left)]);left=0}
  while(left>0&&parts.length>1){parts[1+Math.floor(rnd()*(parts.length-1))][0]+=' ';left--}
  L+=parts.map(p=>p.join('')).join('')}
 lines.push(L.trimEnd())}
if(k<G.length)throw'did not fit '+(G.length-k);
const art=lines.join('\n');
const page=file.slice(0,i0)+'\n'+art+'\n'+file.slice(i1);fs.writeFileSync('out.html',page);fs.writeFileSync('art.txt',art);
// ---- same program? strip both by terser, and compare the shader text piece by piece
(async()=>{const o={compress:false,mangle:false,format:{comments:false}},norm=async s=>{const c=(await minify(s,o)).code;return c.replace(/`[^`]*`/g,m=>'`'+m.replace(/\\n/g,'\n').replace(/\/\*[\s\S]*?\*\/|\/\/[^\n]*/g,' ').replace(/#version 300 es\s/,' VERSION ').match(/\d[\w.]*|\.\d\w*|\w+|[^\s\w]/g).join('\u0001')+'`')};
 const A=await norm(js),B=await norm(art);console.log('same program:',A===B,A.length,'pieces',G.length,'lines',lines.length,'chars',art.replace(/\s/g,'').length,'longest',Math.max(...G.map(g=>g.t.length)));
 if(A!==B){let i=0;while(A[i]===B[i])i++;console.log(JSON.stringify(A.slice(i-60,i+60)),'\n',JSON.stringify(B.slice(i-60,i+60)))}})();
