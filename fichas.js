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
function fichaHTML(p,i,esc){
  const c=CIENTIFICOS[i%3];
  const caras=[0,1,2,3].map(n=>
    `<img class="face${n===0?" on":""}" src="cientifico-${c.id}-${n}.svg" alt="${c.nombre}, ${ESTADOS[n]}" aria-hidden="${n!==0}">`).join("");
  const partes=PARTES.map(([titulo,campo],j)=>
    `<section class="part p${j}" aria-hidden="true"><div class="label">${titulo}</div><p>${esc(p[campo])}</p></section>`).join("");
  return `<article class="card card-${c.id}">
    <span class="stamp" aria-hidden="true">Ciencia en tres</span>
    <div class="card-head">
      <button class="scientist" type="button" aria-label="Tocar al científico">${caras}</button>
      <div class="card-meta">
        <div class="card-top"><span class="pill">${esc(p.area)}</span></div>
        <h2>${esc(p.title_es)}</h2>
        <p class="authors">${esc((p.authors||[]).join(", "))}</p>
      </div>
    </div>
    <div class="window" aria-hidden="true">${partes}</div>
    <p class="source"><a href="${esc(p.source_url)}" target="_blank" rel="noopener">Fuente: ${esc(p.source_name)} ↗</a></p>
  </article>`;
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
    };
    btn.addEventListener("click",avanzar);
    win.addEventListener("click",avanzar);
  });
}
