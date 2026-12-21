// Idioma de «Ciencia en tres»: español si el navegador está en
// español, inglés en cualquier otro caso. El interruptor (matraz
// pequeñito, líquido rojo en ES y azul en EN) guarda la elección.
(function(){
  var guardado=null;
  try{guardado=localStorage.getItem("ciencia-lang");}catch(e){}
  var lang=(guardado==="es"||guardado==="en")?guardado:
    ((navigator.language||"es").toLowerCase().indexOf("es")===0?"es":"en");
  window.CIENCIA_LANG=lang;
  document.documentElement.lang=lang;

  // El matraz va en la misma fila que los enlaces, justo antes de
  // RSS, para que RSS siga en el extremo derecho y el matraz no
  // caiga debajo del termómetro. Sin fila de enlaces (Suscribirse),
  // esquina superior derecha sin desplazar la marca.
  var css=".topbar{position:relative}"+
    ".top-right{flex-wrap:nowrap}"+
    ".top-right form.subscribe{flex:1 1 auto;min-width:0}"+
    ".top-right .termometro{min-width:0}"+
    ".top-right .top-link{flex:none}"+
    "@media(max-width:640px){.top-right{flex-wrap:wrap}"+
    ".top-right form.subscribe{order:2;flex:1 1 100%}"+
    ".top-right .lang-toggle{margin-left:auto}}"+
    ".lang-toggle{flex:none;background:none;border:0;padding:2px;cursor:pointer;line-height:0}"+
    ".lang-toggle.esquina{position:absolute;top:0;right:0;z-index:6}"+
    ".lang-toggle svg{width:40px;height:48px;display:block;transition:transform .25s}"+
    ".lang-toggle:hover svg{transform:rotate(-4deg)}"+
    ".lang-toggle .liquido{fill:#C81E1E;transition:fill .3s}"+
    ".lang-toggle.en .liquido{fill:#1D6FB8}"+
    ".lang-toggle text{font-family:Georgia,serif;font-weight:bold;font-size:17px;fill:#fff}";
  var st=document.createElement("style");st.textContent=css;
  document.head.appendChild(st);

  function matraz(){
    var otro=lang==="es"?"EN":"ES";
    return '<button class="lang-toggle'+(lang==="en"?" en":"")+'" type="button" '+
      'aria-label="'+(lang==="es"?"Switch to English":"Cambiar a español")+'" '+
      'title="'+(lang==="es"?"English":"Español")+'">'+
      '<svg viewBox="0 0 60 72" aria-hidden="true">'+
      '<defs><clipPath id="matraz-clip"><path d="M24 4h12v18l14 34a8 8 0 0 1-7 11H17a8 8 0 0 1-7-11l14-34z"/></clipPath></defs>'+
      '<path class="liquido" clip-path="url(#matraz-clip)" d="M0 44q8-5 15 0t15 0 15 0 15 0v28H0z"/>'+
      '<circle cx="24" cy="56" r="2.4" fill="#fff" opacity=".65"/>'+
      '<circle cx="37" cy="50" r="1.7" fill="#fff" opacity=".65"/>'+
      '<path d="M24 4h12v18l14 34a8 8 0 0 1-7 11H17a8 8 0 0 1-7-11l14-34z" fill="none" stroke="#2E2118" stroke-width="3" stroke-linejoin="round"/>'+
      '<path d="M21 4h18" stroke="#2E2118" stroke-width="4" stroke-linecap="round"/>'+
      '<text x="30" y="63" text-anchor="middle">'+lang.toUpperCase()+'</text>'+
      '</svg></button>';
  }

  function aplicar(){
    document.querySelectorAll("[data-es]").forEach(function(el){
      el.textContent=el.getAttribute("data-"+lang);
    });
    document.querySelectorAll("[data-es-html]").forEach(function(el){
      el.innerHTML=el.getAttribute("data-"+lang+"-html");
    });
    document.querySelectorAll("[data-es-aria]").forEach(function(el){
      el.setAttribute("aria-label",el.getAttribute("data-"+lang+"-aria"));
    });
    var tit=document.querySelector("title[data-es]");
    if(tit)document.title=tit.getAttribute("data-"+lang);
    var meta=document.querySelector('meta[name="description"][data-es]');
    if(meta)meta.setAttribute("content",meta.getAttribute("data-"+lang));
    var fila=document.querySelector(".top-right");
    var destino=fila||document.querySelector(".topbar");
    if(destino&&!document.querySelector(".lang-toggle")){
      var rss=fila?fila.querySelector('a[href="suscribirse.html"]'):null;
      if(rss)rss.insertAdjacentHTML("beforebegin",matraz());
      else destino.insertAdjacentHTML("beforeend",matraz());
      var boton=destino.querySelector(".lang-toggle");
      if(!fila)boton.classList.add("esquina");
      boton.addEventListener("click",function(){
        try{localStorage.setItem("ciencia-lang",lang==="es"?"en":"es");}catch(e){}
        location.reload();
      });
    }
  }
  if(document.readyState==="loading")
    document.addEventListener("DOMContentLoaded",aplicar);
  else aplicar();
})();
