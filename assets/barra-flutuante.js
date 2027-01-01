/* Barra flutuante Funcionaldog — arquivo compartilhado único (01/01/2027, pelo LAO).
   Home, Busca (lupa), Vídeo (/videos/), WhatsApp, Instagram.
   Desliza junto, esconde ao descer, volta ao subir. Remover este arquivo e a
   inclusão dele desfaz tudo, sem tocar no conteúdo das páginas. */
(function(){
if(document.getElementById('fd-barra'))return;
var css='#fd-barra{position:fixed;left:50%;transform:translateX(-50%);bottom:calc(10px + env(safe-area-inset-bottom));z-index:9999;display:flex;gap:2px;background:rgba(255,247,238,.97);border:1px solid #e5c9a8;border-radius:999px;padding:6px 8px;box-shadow:0 8px 28px rgba(53,15,17,.28);transition:transform .35s ease,opacity .35s ease;max-width:96vw;font-family:Arial,sans-serif}'
+'#fd-barra.fd-escondida{transform:translateX(-50%) translateY(140%);opacity:0;pointer-events:none}'
+'#fd-barra a{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;min-width:58px;min-height:54px;padding:6px 8px;border-radius:999px;text-decoration:none;color:#350F11;font-size:11px;font-weight:bold}'
+'#fd-barra a:active,#fd-barra a:focus-visible{background:#FFD9B4;outline:2px solid #F1AA1D}'
+'#fd-barra svg{width:26px;height:26px;fill:none;stroke:#350F11;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}'
+'#fd-barra a.fd-zap svg{stroke:#1d7a3a}#fd-barra a.fd-insta svg{stroke:#b03a6b}'
+'@media(min-width:900px){#fd-barra a{min-width:76px;font-size:12px}}'
+'@media(max-width:380px){#fd-barra a{min-width:52px;padding:6px 4px}}';
var st=document.createElement('style');st.id='fd-barra-style';st.textContent=css;document.head.appendChild(st);
function icone(p){return '<svg viewBox="0 0 24 24" aria-hidden="true">'+p+'</svg>'}
var nav=document.createElement('nav');nav.id='fd-barra';nav.setAttribute('aria-label','Navegação rápida');
nav.innerHTML=
'<a href="/" aria-label="Início — página inicial">'+icone('<path d="M3 11 12 3l9 8"/><path d="M5 10v10h14V10"/>')+'Home</a>'
+'<a href="/#temas" aria-label="Busca pelo problema">'+icone('<circle cx="10.5" cy="10.5" r="7"/><path d="m21 21-5.2-5.2"/>')+'Busca</a>'
+'<a href="/videos/" aria-label="Vídeos e depoimentos">'+icone('<rect x="2.5" y="5" width="19" height="14" rx="4"/><path d="m10 9.5 5 2.5-5 2.5z" fill="currentColor"/>')+'Vídeo</a>'
+'<a class="fd-zap" href="https://wa.me/5561983186653?text=Ol%C3%A1%21%20Vi%20o%20site%20da%20Funcionaldog%20e%20quero%20ajuda%20com%20o%20meu%20c%C3%A3o." target="_blank" rel="noopener" aria-label="Conversar no WhatsApp">'+icone('<path d="M12 3a9 9 0 0 0-7.8 13.5L3 21l4.6-1.2A9 9 0 1 0 12 3z"/><path d="M9 9.5c0 3 2.5 5.5 5.5 5.5l1-1.5-2.5-1-1 .8a6.5 6.5 0 0 1-1.7-1.7l.8-1-1-2.5z"/>')+'WhatsApp</a>'
+'<a class="fd-insta" href="https://www.instagram.com/funcional_dog/" target="_blank" rel="noopener" aria-label="Instagram @funcional_dog">'+icone('<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.2" cy="6.8" r=".6" fill="currentColor"/>')+'Instagram</a>';
document.body.appendChild(nav);
document.body.style.paddingBottom='110px';
/* Não duplicar botão WhatsApp flutuante antigo da página: esconde só o que é fixo e aponta para wa.me fora da barra. */
document.querySelectorAll('a[href*="wa.me"]').forEach(function(a){
 if(nav.contains(a))return;
 var el=a;
 for(var i=0;i<4&&el;i++){
  if(window.getComputedStyle(el).position==='fixed'){el.style.display='none';return}
  el=el.parentElement;
 }
});
var ultimo=window.scrollY,tick=false;
function aoRolar(){var y=window.scrollY;
 if(y>140&&y>ultimo+6){nav.classList.add('fd-escondida')}
 else if(y<ultimo-6||y<=140){nav.classList.remove('fd-escondida')}
 ultimo=y;tick=false}
window.addEventListener('scroll',function(){if(!tick){requestAnimationFrame(aoRolar);tick=true}},{passive:true});
/* Busca: na home, foca o campo da busca pelo problema. */
nav.querySelector('a[href="/#temas"]').addEventListener('click',function(){
 var i=document.querySelector('.search input');
 if(i){setTimeout(function(){i.focus({preventScroll:true})},450)}
});
})();
