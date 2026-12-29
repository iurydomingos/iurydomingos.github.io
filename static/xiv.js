(()=>{const $=s=>document.querySelector(s),f=['q','month','subject','type','human','stars'],E=[...document.querySelectorAll('.e')];
const P=new URLSearchParams(location.search);f.forEach(k=>{const el=$('#'+k);if(P.has(k))el.value=P.get(k);el.addEventListener('input',run)});
function run(){const v=Object.fromEntries(f.map(k=>[k,$('#'+k).value]));let n=0;
const words=v.q.toLowerCase().split(/\s+/).filter(Boolean);
E.forEach(e=>{const d=e.dataset,ok=words.every(w=>e.textContent.toLowerCase().includes(w))&&(!v.month||d.month===v.month)&&(!v.subject||d.subjects.split('|').includes(v.subject))&&(!v.type||d.type===v.type)&&(!v.human||d.human===v.human)&&(!v.stars||+d.stars>=+v.stars);e.hidden=!ok;n+=ok});
document.querySelectorAll('.group').forEach(g=>g.hidden=![...g.querySelectorAll('.e')].some(e=>!e.hidden));
$('#count').textContent=n+(n===1?' entry':' entries');
const p=new URLSearchParams(Object.entries(v).filter(x=>x[1]));try{history.replaceState(null,'',p.size?'?'+p:location.pathname)}catch{}}run()})();
