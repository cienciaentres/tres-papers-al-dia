// Fichas interactivas: empieza con el matraz vacío y tocar pasa 1→2→3
// y al revés 2→1→vacío; cada toque cambia cara y nivel del matraz.
// La información sale en una ventanita que crece desde el matraz como una
// burbuja y tapa píldora y enunciado; una parte cada vez, la página no crece.
const CIENTIFICOS=[
 {id:"chico",nombre:"Científico anime de gafas y pelo loco"},
 {id:"mujer",nombre:"Científica anime de gafas y coleta"},
 {id:"sabio",nombre:"Científico sabio de pelo blanco alborotado"}];
const PARTES=[
 ["Qué han descubierto","que_han_descubierto"],
 ["Cómo llegaron ahí","como_llegaron_ahi"],
 ["Para qué sirve","para_que_sirve"]];
const ESTADOS=["con el matraz vacío, esperando",
 "tranquilo, con el matraz casi vacío y un 1 rojo",
 "curioso, con el matraz medio lleno y un 2 rojo",
 "asombrado, con el matraz lleno de burbujas y un 3 rojo"];
// Sello redondo «gastado de oficina» elegido por Bilma: círculo grueso
// con huecos de tampón, CIENCIA arriba, EN TRES abajo y el 3 en medio.
function selloSVG(i){
  const c="#a52a24";
  return `<svg viewBox="0 0 200 200" aria-hidden="true"><defs>
    <filter id="tinta-sello-${i}" x="-6%" y="-6%" width="112%" height="112%">
      <feTurbulence type="fractalNoise" baseFrequency="0.09" numOctaves="4" seed="21" result="n"/>
      <feDisplacementMap in="SourceGraphic" in2="n" scale="4.6"/>
    </filter>
    <path id="sello-t-${i}" d="M28,100 A72,72 0 0 1 172,100"/>
    <path id="sello-b-${i}" d="M28,100 A72,72 0 0 0 172,100"/>
  </defs><g filter="url(#tinta-sello-${i})" opacity=".78">
    <circle cx="100" cy="100" r="93" fill="none" stroke="${c}" stroke-width="7" stroke-dasharray="290 6 180 10 90 5"/>
    <circle cx="100" cy="100" r="52" fill="none" stroke="${c}" stroke-width="3" stroke-dasharray="200 7 110 5"/>
    <text font-family="Oswald,'Arial Narrow',sans-serif" font-weight="700" font-size="23" letter-spacing="7" fill="${c}"><textPath href="#sello-t-${i}" startOffset="50%" text-anchor="middle">CIENCIA</textPath></text>
    <text font-family="Oswald,'Arial Narrow',sans-serif" font-weight="700" font-size="23" letter-spacing="7" fill="${c}"><textPath href="#sello-b-${i}" startOffset="50%" text-anchor="middle">EN TRES</textPath></text>
    <circle cx="24" cy="100" r="4" fill="${c}"/><circle cx="176" cy="100" r="4" fill="${c}"/>
    <text x="100" y="104" text-anchor="middle" dominant-baseline="central" font-family="Oswald,'Arial Narrow',sans-serif" font-weight="700" font-size="82" fill="${c}">3</text>
  </g></svg>`;
}
function fichaHTML(p,i,esc){
  const c=CIENTIFICOS[i%3];
  const caras=[0,1,2,3].map(n=>
    `<img class="face${n===0?" on":""}" src="cientifico-${c.id}-${n}.svg" alt="${c.nombre}, ${ESTADOS[n]}" aria-hidden="${n!==0}">`).join("");
  const partes=PARTES.map(([titulo,campo],j)=>
    `<section class="part p${j}" aria-hidden="true"><div class="label">${titulo}</div><p>${esc(p[campo])}</p></section>`).join("");
  return `<article class="card card-${c.id}">
    <span class="stamp" aria-hidden="true">${selloSVG(i)}</span>
    <div class="card-head">
      <button class="scientist" type="button" aria-label="Tocar al científico">${caras}</button>
      <div class="card-meta">
        <h2>${esc(p.title_es)}</h2>
        <p class="authors">${esc((p.authors||[]).join(", "))}</p>
      </div>
    </div>
    <div class="window" aria-hidden="true">${partes}</div>
    <p class="source"><a href="${esc(p.source_url)}" target="_blank" rel="noopener">Fuente: ${esc(p.source_name)} ↗</a></p>
  </article>`;
}
// Letra un poco más pequeña hasta que el texto quepa en la ventanita
// sin desplazar; si ni así cabe, queda scroll invisible y suave (CSS).
function ajustarTexto(win,part){
  const p=part.querySelector("p"); if(!p)return;
  p.style.fontSize="";
  let size=parseFloat(getComputedStyle(p).fontSize);
  const min=10.5;
  while(win.scrollHeight>win.clientHeight+1&&size>min){
    size=Math.max(min,size-0.5);
    p.style.fontSize=size+"px";
  }
}
function activarFichas(raiz){
  raiz.querySelectorAll(".card").forEach(card=>{
    const btn=card.querySelector(".scientist");
    const win=card.querySelector(".window");
    const faces=[...btn.querySelectorAll(".face")];
    const parts=[...card.querySelectorAll(".part")];
    let step=0,dir=1;
    const avanzar=()=>{
      if(dir>0&&step===3)dir=-1;
      else if(dir<0&&step===0)dir=1;
      step+=dir;
      faces.forEach((f,j)=>{
        const on=j===step;
        f.classList.toggle("on",on);
        f.setAttribute("aria-hidden",on?"false":"true");
      });
      parts.forEach((part,j)=>{
        const on=j===step-1;
        part.classList.toggle("on",on);
        part.setAttribute("aria-hidden",on?"false":"true");
      });
      card.classList.toggle("open",step>0);
      win.setAttribute("aria-hidden",step>0?"false":"true");
      win.scrollTop=0;
      if(step>0)requestAnimationFrame(()=>ajustarTexto(win,parts[step-1]));
    };
    btn.addEventListener("click",avanzar);
    win.addEventListener("click",avanzar);
  });
}
