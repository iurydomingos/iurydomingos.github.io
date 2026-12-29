(()=>{const D=JSON.parse(document.getElementById('idx').textContent),s=document.getElementById('s'),r=document.getElementById('r'),n=document.getElementById('n');
const f=x=>x.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
s.addEventListener('input',()=>{const w=f(s.value).split(/\s+/).filter(Boolean);r.replaceChildren();n.textContent='';if(!w.length)return;
const h=D.filter(d=>w.every(x=>f(d[0]+' '+d[1]).includes(x)));n.textContent=h.length?h.length+(h.length===1?' result':' results'):'No results.';
h.forEach(d=>{const l=document.createElement('li'),a=document.createElement('a');a.href=d[2];a.textContent=d[0];l.append(a,document.createElement('br'),d[1]);r.append(l)})})})();
