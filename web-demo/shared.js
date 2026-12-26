export async function load(file,signal){
  const response=await fetch(new URL(file,import.meta.url),{signal});
  if(!response.ok) throw new Error(response.status);
  return file.endsWith('.json')?response.json():response.text();
}

export function money(pt){
  return new Intl.NumberFormat(pt?'pt-BR':'en-US',{style:'currency',currency:'BRL'}).format;
}

export function escapeText(text){
  const span=document.createElement('span');
  span.textContent=text;
  return span.innerHTML;
}

export function metrics(items){
  return '<div class="metrics">'+items.map(([label,value])=>
    `<div><small>${label}</small><strong>${value}</strong></div>`
  ).join('')+'</div>';
}
