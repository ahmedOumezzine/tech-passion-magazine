'use strict';
function initNavigation(){
  const toggle=document.querySelector('.nav-toggle');
  const nav=document.querySelector('#main-nav');
  if(!toggle || !nav)return;
  document.documentElement.classList.add('js');
  function close(){nav.classList.remove('open');toggle.setAttribute('aria-expanded','false');}
  toggle.addEventListener('click',()=>{const open=nav.classList.toggle('open');toggle.setAttribute('aria-expanded',String(open));});
  nav.addEventListener('click',event=>{if(event.target.closest('a'))close();});
  document.addEventListener('keydown',event=>{if(event.key==='Escape' && nav.classList.contains('open')){close();toggle.focus();}});
  const query=window.matchMedia('(min-width:741px)');
  if(query.addEventListener)query.addEventListener('change',close);
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',initNavigation,{once:true});else initNavigation();
