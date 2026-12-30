// Independent check of the highly symmetric FTO cases, with Node.js 18+.
// Run 'node check-symmetric.cjs symmetric.tsv'. No dependencies or network access.
// Without an input file the program runs just the independent census.
// Use the original data from Arhan Chaudhary's Omelettehedron repository
// https://github.com/ArhanChaudhary/omelettehedron/blob/0d21ebcbcc91afa020ac945a67f459eb34fdffd4/bench/symmetric.tsv
// Expected Git blob ID 28569b96115a11ae98a2df0729e53df0e3ee7aea.
// This checks coverage and lengths up to 23. It does not prove optimality
// for a specific case or address the 33-move bound on the whole FTO.
'use strict';
const fs = require('node:fs'), assert = require('node:assert/strict');
const range = n => Array.from({length:n}, (_,i) => i);
const prod = a => a.reduce((x,y) => x*y,1);
const dot = (a,b) => a.reduce((s,x,i) => s+x*b[i],0);
const by = (a,b) => a.map((x,i) => x*b[i]);
const compose = (p,q) => q.map(i=>p[i]);
const inv = p => p.map((_,i)=>p.indexOf(i));
const index = a => { const m=new Map(a.map((x,i)=>[String(x),i])); return x=>m.get(String(x)); };
const names = ['U','R','F','L','B','BL','D','BR'];
const faces = [[1,1,1],[1,-1,1],[-1,-1,1],[-1,1,1],[1,1,-1],[-1,1,-1],[-1,-1,-1],[1,-1,-1]];
const faceIndex = index(faces);
// Centres of triangular stickers on |x|+|y|+|z| = 9. The first two axes
// of a face are its outer left and right corners, its third points inward
// in the drawing. The front and back are viewed from +z and -z.
const bary = [[7,1,1],[5,2,2],[4,4,1],[2,5,2],[1,7,1],[4,1,4],[2,2,5],[1,4,4],[1,1,7]];
const places = faces.flatMap((f,i)=>bary.map(([a,b,c])=>by(f,(i%2===0)===(i<4)?[b,a,c]:[a,b,c])));
const slot = index(places);
const corners = range(72).filter(j=>places[j].some(x=>Math.abs(x)===7));
const centres = range(72).filter(j=>places[j].some(x=>Math.abs(x)===5));
const solved = range(72).map(j=>Math.floor(j/9));
const show = s => s.map(c=>'WRGPBOYA'[c]).join('').match(/.{9}/g).join(' ');
const moves = {};
for(const [i,n] of faces.entries()){
  const move = places.map(p=>{
    if(dot(p,n)<=3) return slot(p);
    const [x,y,z] = by(p,n);
    return slot(by(prod(n)===1 ? [y,z,x] : [z,x,y],n));
  });
  assert.deepEqual(compose(move,move),inv(move));
  moves[names[i]] = inv(move);  // source slot at each destination
  moves[names[i]+"'"] = move;
}
const play = (s,words) => words.reduce((p,m)=>compose(p,moves[m]),s);
const undo = words => words.slice().reverse().map(m=>m.endsWith("'") ? m.slice(0,-1):m+"'");
assert.equal(show(play(solved,"R U' BL F D B' R L' BR U F' D".split(' '))),
  'OOGAAGGOG BYRPBYRPR AWAWGOGWA RPBBPRPPY RBYYYPRBB GOWWWAGGW PYYRYRBBP OAAOWOAWO');

// Every symmetry is a signed permutation of the three coordinates.
const sym = [];
for (const [i,perm] of [[0,1,2],[2,0,1],[1,2,0],[1,0,2],[2,1,0],[0,2,1]].entries()){
  for(const signs of faces){
    const act = v=>by(compose(v,perm),signs);
    const f=faces.map(n=>faceIndex(act(n))), p=places.map(v=>slot(act(v)));
    sym.push({f,fi:inv(f),p,pi:inv(p),offset:(i<3?1:-1)*prod(signs)===1?0:64});
  }
}
// Forget orientation by holding the U/R/F/L corner with white up and
// red to the right. For each colour relabelling h, one spatial map k
// of the same handedness gives this hold. Then y[k(j)] = h(x[j]).
function frames(x){
  const lookup = [];
  for (const [i,k] of sym.entries())
    lookup[k.offset+8*x[k.pi[8]]+x[k.pi[17]]] = i;
  return sym.map(h=>lookup[h.offset+8*h.fi[0]+h.fi[1]]);
}
const normalize = x => compose(x,sym[frames(x)[0]].pi);
const keyOf = x=>String.fromCharCode(...x);
function orbit(x){
  const ks=frames(x), images = new Set();
  for (const [i,h] of sym.entries()){
    const pull = sym[ks[i]].pi;
    const y = new Array(72);
    for(let j=0;j<72;j++) y[j]=h.f[x[pull[j]]];
    images.add(keyOf(y));
  }
  const key = [...images].sort()[0];
  return {key,order:48/images.size};
}

// A count independent of the solutions. Enumerate all subgroups of order
// >= 3 in the 48-element symmetry group, including conjugate subgroups.
const symIndex = index(sym.map(g=>g.f));
const mult = sym.map(a=>sym.map(b=>symIndex(compose(a.f,b.f))));
const groups = [[0]], seen = new Set(['0']);
for (const g of groups) for (let t=1;t<48;t++){
  if(g.includes(t)) continue;
  const closure = new Set([...g,t]);
  for (const i of closure) for(const j of closure) closure.add(mult[i][j]);
  const a=[...closure].sort((i,j)=>i-j);
  if(!seen.has(String(a))) { seen.add(String(a)); groups.push(a); }
}
const selected=groups.filter(g=>g.length>=3).sort((a,b)=>b.length-a.length);
// Breadth-first search on just the corners. A state is represented by
// one sample reachable puzzle. Only corner stickers are used for the key.
// 960 x (12!/2) x (12!/(3!)^4)^2 gives the usual FTO position count.
const catalogue = new Map();
const ckey = x=>keyOf(corners.map(i=>x[i]));
catalogue.set(ckey(solved),solved);
for(const x of catalogue.values()) for(const m of Object.values(moves)){
  const y=normalize(compose(x,m));
  if(!catalogue.has(ckey(y))) catalogue.set(ckey(y),y);
}
assert.equal(catalogue.size,960);
const records = Array.from(catalogue.values(),x=>{
  const ks = frames(x);
  return ks.map((k,h)=>corners.every(j=>x[sym[k].p[j]]===sym[h].f[x[j]])?k:-1);
});
const edges = faces.flatMap((v,i)=>faces.flatMap((w,j)=>i<j&&dot(v,w)===1?[[i,j]]:[]));
const edgeIndex = index(edges);
for(const h of sym) h.e = edges.map(pair=>edgeIndex(compose(h.f,pair).sort()));
const even = a => {
  let p=0;
  for(let j=0;j<a.length;j++) for(let k=0;k<j;k++) p^=Number(a[k]>a[j]);
  return 1-p;
};
// For each orbit of sites, assigning one label forces the entire orbit.
// Reject a conflict with a stabilizer or insufficient copies of a label.
function assignments(sites,choices,capacity,rows,check){
  const unused=new Set(sites), all=[];
  while(unused.size){
    const site=unused.values().next().value, opts=[];
    for (const [permutation] of rows) unused.delete(permutation[site]);
    for(const label of choices(site)){
      const forced=new Map();
      let ok=true;
      for(const [p,f] of rows){
        const j=p[site], l=f[label];
        if(forced.has(j)&&forced.get(j)!==l){ok=false;break;}
        forced.set(j,l);
      }
      if(ok) opts.push([...forced]);
    }
    if(!opts.length) return 0;
    all.push(opts);
  }
  const state=[];
  function visit(d){
    if(d===all.length) return check(state);
    let count=0;
    for(const forced of all[d]){
      let ok=true;
      for(const [j,l] of forced){ state[j]=l; if(--capacity[l]<0) ok=false; }
      if(ok) count+=visit(d+1);
      for(const [,l] of forced) capacity[l]++;
    }
    return count;
  }
  return visit(0);
}
const centreOptions = j=>range(8).filter(i=>prod(faces[i])===prod(faces[solved[j]]));
// For any corner state fixed by H, count permissible edges and centres
// independently. Products give the counts fixed by H, including positions
// with additional symmetries. Subtract strictly larger stabilizers.
const totals = new Map();
for(const g of selected){
  let fixed=0;
  for(const ks of records){
    if(g.some(i=>ks[i]<0)) continue;
    const actions=g.map(i=>[sym[ks[i]],sym[i]]);
    const ne=assignments(range(12),()=>range(12),Array(12).fill(1),actions.map(([k,h])=>[k.e,h.e]),even);
    if(!ne)continue;
    const nc=assignments(centres,centreOptions,Array(8).fill(3),actions.map(([k,h])=>[k.p,h.f]),()=>1);
    fixed+=ne*nc;
  }
  g.exact=fixed-selected.reduce((n,t)=>n+(t.length>g.length&&g.every(i=>t.includes(i))?t.exact:0),0);
  assert(g.exact>=0 && Number.isSafeInteger(g.exact));
  totals.set(g.length,(totals.get(g.length)||0)+g.exact);
}
let expected=0,positions=0;
for(const [order,n] of totals){
  const count=n*order/48;
  console.log(order+' symmetries: '+n+' positions in '+count+' classes');
  if(order>=6) { expected+=count; positions+=n; }
}
console.log('At least 6 symmetries: '+positions+' positions in '+expected+' classes.');
if(process.argv[2]){
  // Invert every solution from solved. This avoids depending on the
  // original program's numbering, enumeration or choice of representative.
  const lines=fs.readFileSync(process.argv[2],'utf8').split(/\r?\n/);
  const covered=new Map();
  for(const line of lines){
    if(!line || line.startsWith('#')) continue;
    const [id,,upper,solution] = line.split('\t');
    const words=solution?solution.trim().split(/\s+/):[];
    assert.equal(words.length,Number(upper));
    assert(words.length<=23&&words.every(m=>Object.hasOwn(moves,m)));
    const {key,order}=orbit(play(solved,undo(words)));
    assert(order>=6,'Insufficient symmetry at '+id);
    assert(!covered.has(key),'Duplicate at '+id);
    covered.set(key,id);
  }
  assert.equal(covered.size,expected);
  console.log('Verified. All '+covered.size+' classes have a solution in at most 23 moves.');
}
