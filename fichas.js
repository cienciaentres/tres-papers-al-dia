// Fichas interactivas: tocar al científico pasa 1→2→3 y al revés 2→1.
// Se ve UNA parte cada vez, sustituyendo a la anterior en el mismo hueco,
// así la página no crece al pulsar.
const CIENTIFICOS=[
 {id:"chico",nombre:"Científico anime de gafas y pelo loco"},
 {id:"mujer",nombre:"Científica anime de gafas y coleta"},
 {id:"sabio",nombre:"Científico sabio de pelo blanco alborotado"}];
const PARTES=[
 ["Qué han descubierto","que_han_descubierto"],
 ["Cómo llegaron ahí","como_llegaron_ahi"],
 ["Para qué sirve","para_que_sirve"]];
const ESTADOS=["tranquilo, con el matraz casi vacío y un 1 rojo",
 "curioso, con el matraz medio lleno y un 2 rojo",
 "asombrado, con el matraz lleno de burbujas y un 3 rojo"];
function fichaHTML(p,i,esc){
  const c=CIENTIFICOS[i%3];
  const caras=[1,2,3].map(n=>
    `<img class="face${n===1?" on":""}" src="cientifico-${c.id}-${n}.svg" alt="${c.nombre}, ${ESTADOS[n-1]}" aria-hidden="${n!==1}">`).join("");
  const partes=PARTES.map(([titulo,campo],j)=>
    `<section class="part p${j}${j===0?" on":""}" aria-hidden="${j!==0}"><div class="label"><span class="num">${j+1}</span>${titulo}</div><p>${esc(p[campo])}</p></section>`).join("");
  return `<article class="card">
    <div class="card-head">
      <button class="scientist" type="button" aria-label="Tocar al científico">${caras}</button>
      <div class="card-meta">
        <div class="card-top"><span class="pill">${esc(p.area)}</span></div>
        <h2>${esc(p.title_es)}</h2>
        <p class="authors">${esc((p.authors||[]).join(", "))}</p>
      </div>
    </div>
    <div class="info">${partes}</div>
    <p class="source">Fuente original: <a href="${esc(p.source_url)}" target="_blank" rel="noopener">${esc(p.source_name)}</a>
    · ${esc(p.title_original)}</p>
  </article>`;
}
function activarFichas(raiz){
  raiz.querySelectorAll(".card").forEach(card=>{
    const btn=card.querySelector(".scientist");
    const faces=[...btn.querySelectorAll(".face")];
    const parts=[...card.querySelectorAll(".part")];
    let step=1,dir=1;
    btn.addEventListener("click",()=>{
      if(dir>0&&step===3)dir=-1;
      else if(dir<0&&step===1)dir=1;
      step+=dir;
      faces.forEach((f,j)=>{
        const on=j===step-1;
        f.classList.toggle("on",on);
        f.setAttribute("aria-hidden",on?"false":"true");
      });
      parts.forEach((part,j)=>{
        const on=j===step-1;
        part.classList.toggle("on",on);
        part.setAttribute("aria-hidden",on?"false":"true");
      });
    });
  });
}
