// Estrattore di bigrammi per la rete semantica di Not Yet.
// Uso: incollare tutto il file in javascript_tool sulla pagina dell'articolo.
// Prima di incollare, impostare window.__U = {"id-notizia":"url", ...} con gli articoli
// dello STESSO sito della pagina aperta (il primo può essere la pagina stessa).
// Restituisce un array di stringhe "id#n<TAB>parole|paragrafi|bigramma:conteggio;..." spezzate a 950 caratteri:
// riunire i pezzi con lo stesso id nell'ordine di n.
window.__an=function(D){const SW=new Set(`a an the of to in on for and or by with from at as is are was were be been being its it this that these those into over after before about than more who which what when where how up out has have had will would can could may might also not but if so such their his her our your they them we you he she per via first two three one new said says say according year years million billion percent here there da di il lo la gli le un uno una del della dei degli delle al alla ai agli alle dal dalla dai dagli dalle nel nella nei negli nelle sul sulla sui sugli sulle con su tra fra che chi non come più anche già sono è ha hanno essere stato stata questo questa questi queste quello quella loro suo sua suoi sue ma se né ogni tutto tutti tutte dopo prima entro oltre molto due tre anni anno milioni miliardi qui nell dell all sull dall cui os as um uma do dos das em no na nos nas por para com mais ao aos à às foi ser são cada sobre entre que`.split(/\s+/));
const BP=/subscribe|newsletter|cookie|sign up|log in|iscriviti|abbonat|pubblicit|advertis|read more|leggi anche|copyright|all rights|privacy|terms of|follow us|seguici/i;
const pick=r=>[...r.querySelectorAll('p')].map(p=>(p.innerText||p.textContent||'').trim()).filter(t=>t.length>60&&!BP.test(t));
const root=D.querySelector('article')||D.querySelector('main')||D.body;let ps=pick(root);if(ps.join(' ').length<800)ps=pick(D);
if(ps.join(' ').length<800){const el=D.querySelector('.entry-content')||D.querySelector('article')||D.querySelector('main')||D.body;ps=(el.innerText||el.textContent).split('\n').map(t=>t.trim()).filter(t=>t.length>60&&!BP.test(t))}
const sent=ps.join('\n').toLowerCase().replace(/[’']/g,' ').split(/[.!?;:\n()\[\]"“”«»,]+/);const bc={};let nw=0;
for(const s of sent){const w=s.split(/[^\p{L}\p{N}\-]+/u).filter(Boolean);nw+=w.length;for(let i=0;i<w.length-1;i++){const a=w[i],b=w[i+1];if(a.length<3||b.length<3||SW.has(a)||SW.has(b)||/^[\d\-]+$/.test(a)||/^[\d\-]+$/.test(b))continue;const k=a+' '+b;bc[k]=(bc[k]||0)+1}}
return nw+'|'+ps.length+'|'+Object.entries(bc).sort((x,y)=>y[1]-x[1]).slice(0,60).map(x=>x[0]+':'+x[1]).join(';')};
(async()=>{const R={};const U=window.__U||{};for(const [id,u] of Object.entries(U)){try{const D=(u===location.href)?document:new DOMParser().parseFromString(await fetch(u,{credentials:'include'}).then(r=>r.text()),'text/html');R[id]=__an(D)}catch(e){R[id]='ERR '+e}}
const parts=[];for(const [id,v] of Object.entries(R)){for(let i=0;i<v.length;i+=950)parts.push(id+'#'+(i/950)+'\t'+v.slice(i,i+950))}return parts})()
