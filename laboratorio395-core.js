'use strict';
/* Private lab algorithms. No network, training targets, or catalog artwork input. */
(function(root){
  const SIZE=32;
  function describe(rgba){
    if(!rgba || rgba.length!==SIZE*SIZE*4)throw Error('Imagen de prueba no válida.');
    const gray=[], hist=Array(24).fill(0), tiles=Array(16).fill(0), edges=Array(16).fill(0);
    for(let i=0;i<SIZE*SIZE;i++){
      const p=i*4,a=rgba[p+3]/255; const rgb=[rgba[p],rgba[p+1],rgba[p+2]].map(x=>x*a+255*(1-a));
      rgb.forEach((v,c)=>hist[c*8+Math.min(7,Math.floor(v/32))]++);
      gray.push((.299*rgb[0]+.587*rgb[1]+.114*rgb[2])/255);
    }
    for(let y=0;y<SIZE;y++)for(let x=0;x<SIZE;x++){
      const i=y*SIZE+x,t=Math.floor(y/8)*4+Math.floor(x/8);
      tiles[t]+=gray[i]/64; edges[t]+=(Math.abs(gray[i]-gray[y*SIZE+Math.min(x+1,SIZE-1)])+Math.abs(gray[i]-gray[Math.min(y+1,SIZE-1)*SIZE+x]))/128;
    }
    return [...hist.map(v=>v/(SIZE*SIZE)),...tiles,...edges];
  }
  function distance(a,b){if(!Array.isArray(a)||!Array.isArray(b)||a.length!==56||b.length!==56||[...a,...b].some(v=>!Number.isFinite(v)))throw Error('Descriptor inválido.');return a.reduce((sum,v,i)=>sum+Math.abs(v-b[i]),0)/56;}
  function match(query,refs){
    if(!Array.isArray(refs)||!refs.length||refs.length>20)throw Error('Añade entre 1 y 20 referencias propias de material de prueba.');
    const ranked=refs.map(x=>{if(typeof x.label!=='string'||!x.label.trim()||x.label.length>80)throw Error('Etiqueta no válida.');return {label:x.label,dist:distance(query,x.descriptor)};}).sort((a,b)=>a.dist-b.dist);
    // A conservative engineering threshold; not a calibrated probability or classifier.
    if(ranked[0].dist>.065 || (ranked.length>1&&ranked[1].dist-ranked[0].dist<.018))return {status:'uncertain',candidates:ranked.slice(0,3).map(x=>x.label)};
    return {status:'reference_similarity',candidates:ranked.slice(0,3).map(x=>x.label)};
  }
  const sources=new Set(['healthkit-demo','health-connect-demo','watch-demo']);
  function normalizeWatch(raw){
    if(!raw||raw.format!=='ritmo-wearable-lab'||raw.version!==1||raw.synthetic!==true||!Array.isArray(raw.sessions)||raw.sessions.length>1000)throw Error('Solo se admite el contrato ficticio del laboratorio.');
    const seen=new Set(),out=[];
    for(const row of raw.sessions){
      if(!row||!sources.has(row.source)||typeof row.id!=='string'||!/^demo-[a-zA-Z0-9_-]{1,60}$/.test(row.id)||typeof row.start!=='string'||typeof row.end!=='string'||!/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{3})?Z$/.test(row.start)||!/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{3})?Z$/.test(row.end))throw Error('Sesión de prueba no válida.');
      const a=Date.parse(row.start),b=Date.parse(row.end);
      if(!Number.isFinite(a)||!Number.isFinite(b)||b<=a||b-a>86400000)throw Error('Intervalo no válido.');
      const key=row.source+':'+row.id;if(seen.has(key))continue;seen.add(key);
      out.push({source:row.source,id:row.id,start:new Date(a).toISOString(),end:new Date(b).toISOString(),seconds:(b-a)/1000});
    }
    return out; // No biometrics, calories, location, raw payload, or account history.
  }
  const api={SIZE,describe,distance,match,normalizeWatch};
  if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.RitmoLab395=api;
})(typeof globalThis!=='undefined'?globalThis:this);
