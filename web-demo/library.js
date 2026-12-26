import {money} from './shared.js';

export const description={
  pt:'Simulação da API no navegador. Empreste o único exemplar, tente de novo e simule uma devolução com atraso.',
  en:'Browser API simulation. Borrow the only copy, try again, then simulate a late return.'
};

export function mount(panel,pt){
  const format=money(pt);
  let loan;
  let nextId=1;
  panel.innerHTML=`
    <h3>Dom Casmurro · Machado de Assis</h3>
    <p class="stock"></p>
    <form>
      <label>${pt?'Prazo em dias':'Loan period in days'}
        <input type="number" min="1" max="90" required value="14">
      </label>
      <button class="primary">POST /emprestimos</button>
    </form>
    <form>
      <label>${pt?'Dias de atraso':'Days overdue'}
        <input type="number" min="0" max="365" required value="3">
      </label>
      <button disabled>${pt?'Devolver':'Return'}</button>
    </form>
    <p class="message" role="status"></p>
    <pre hidden></pre>`;
  const [borrow,back]=panel.querySelectorAll('form');
  const output=panel.querySelector('pre');
  const status=panel.querySelector('.message');

  function respond(route,code,result){
    panel.querySelector('.stock').textContent=(pt?'Exemplares disponíveis · ':'Available copies · ')+(loan?0:1);
    back.querySelector('button').disabled=!loan;
    output.hidden=false;
    output.textContent='POST '+route+'\nHTTP '+code+'\n'+JSON.stringify(result,null,2);
  }

  borrow.onsubmit=event=>{
    event.preventDefault();
    const route='/emprestimos';
    if(loan){
      status.textContent=pt?'Livro indisponível para empréstimo.':'Book unavailable.';
      respond(route,400,{detail:'Livro indisponível para empréstimo'});
      return;
    }
    const now=Date.now();
    const due=now+borrow.querySelector('input').valueAsNumber*86400000;
    loan={
      id:nextId++,usuario_id:1,livro_id:1,
      data_emprestimo:new Date(now).toISOString(),
      data_devolucao_prevista:new Date(due).toISOString(),
      data_devolucao:null,multa:0,atrasado:false
    };
    status.textContent=pt?'Empréstimo registrado.':'Loan created.';
    respond(route,201,loan);
  };

  back.onsubmit=event=>{
    event.preventDefault();
    if(!loan) return;
    const days=back.querySelector('input').valueAsNumber;
    const returned=new Date(Date.parse(loan.data_devolucao_prevista)+days*86400000);
    const result={...loan,data_devolucao:returned.toISOString(),multa:days*2};
    loan=null;
    status.textContent=(pt?'Multa · ':'Fine · ')+format(result.multa);
    respond('/emprestimos/'+result.id+'/devolver',200,result);
  };
  panel.querySelector('.stock').textContent=pt?'Exemplares disponíveis · 1':'Available copies · 1';
}
