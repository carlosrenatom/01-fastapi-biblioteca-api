import {description,mount} from './library.js';

const views=document.querySelectorAll('[data-view]');
const language=document.querySelector('#language');
const app=document.querySelector('#demo-app');
const code=document.querySelector('code');
const titles=["API de Biblioteca","Library API"];
let session;

function showView(){
  const view=location.hash==='#code'?'code':'test';
  views.forEach(button=>button.setAttribute('aria-pressed',button.dataset.view===view));
  document.querySelector('#demo-test').hidden=view!=='test';
  document.querySelector('#demo-code').hidden=view!=='code';
}

async function start(pt){
  session?.abort();
  session=new AbortController();
  const {signal}=session;
  document.documentElement.lang=pt?'pt-BR':'en';
  document.querySelector('h1').textContent=titles[pt?0:1];
  language.textContent=pt?'EN':'PT';
  views[0].textContent=pt?'Testar':'Try';
  views[1].textContent=pt?'Código':'Code';
  document.querySelector('.demo-note').textContent=description[pt?'pt':'en'];
  const panel=document.createElement('div');
  app.replaceChildren(panel);
  try{
    await mount(panel,pt,signal);
  }catch{
    if(!signal.aborted) panel.textContent=pt?'Falha ao carregar a demonstração.':'Unable to load the demo.';
  }
}

views.forEach(button=>button.onclick=()=>location.hash=button.dataset.view);
window.addEventListener('hashchange',showView);
language.onclick=()=>start(document.documentElement.lang==='en');
showView();
start(!new URLSearchParams(location.search).has('en'));
fetch('source.txt').then(response=>{
  if(!response.ok) throw new Error(response.status);
  return response.text();
}).then(text=>code.textContent=text).catch(()=>code.textContent='GitHub ↗');
