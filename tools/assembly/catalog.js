// The model's visibility groups and the purchasing sheet serve different
// purposes. A CSV line can be a pack, offcut, or allowance for many meshes.
const style = `
#tray.with-tabs{padding:0;overflow:hidden;max-width:100vw}
#tray .tray-bar{display:flex;align-items:center;padding:12px 12px 10px;gap:6px;border-bottom:1px solid var(--line)}
#tray [role=tablist]{flex:1;display:flex;background:#edeae1;padding:3px;border-radius:7px}
#tray [role=tab]{flex:1;padding:7px 5px;font-size:12px;font-weight:bold}
#tray [role=tab][aria-selected=true]{background:var(--teal);color:white}
#tray #close{padding:8px}
#tray [role=tabpanel]{display:flex;flex-direction:column;min-height:0;flex:1}
#tray [role=tabpanel][hidden]{display:none}
#layers,#purchases .results{overflow-y:auto;overscroll-behavior:contain;scrollbar-width:thin}
#layers{padding:8px 16px 16px}
#layers .heading #all{padding-right:4px}
#purchases{font-size:12px;font-variant-numeric:tabular-nums}
#purchases .filters{padding:12px 14px 8px;border-bottom:1px solid var(--line)}
#purchases input{width:100%;border:1px solid #bbb7aa;border-radius:5px;padding:8px;cursor:text;background:white;font-size:13px;margin:0 0 8px}
#purchases .pair{display:flex;justify-content:space-between;align-items:baseline;gap:5px}
#purchases .pair b{color:var(--teal)}
#purchases .results{padding:0 14px 14px}
#purchases details{border-bottom:1px solid var(--line)}
#purchases summary{cursor:pointer;list-style:none;display:flex;align-items:baseline;gap:6px;padding:13px 0;font-weight:600}
#purchases summary::-webkit-details-marker{display:none}
#purchases summary::before{content:'+';color:var(--teal);font-size:14px}
#purchases details[open] summary::before{content:'−'}
#purchases summary b{margin-left:auto;color:var(--teal);font-size:11px}
#purchases summary:focus-visible{outline:2px solid #e58524;outline-offset:1px}
#purchases article{padding:10px 0;border-top:1px solid #e8e5dc;overflow-wrap:anywhere}
#purchases article .pair{margin:4px 0;font-family:ui-monospace,monospace;font-size:11px}
#purchases p{color:#525650;margin:5px 0}
#purchases small{display:block;color:var(--accent);font-size:10px;text-transform:uppercase;letter-spacing:.06em;margin-bottom:3px}
#purchases a{color:var(--teal);text-underline-offset:2px}
#purchases .locate{display:block;font-size:12px;color:var(--teal);font-weight:600;padding:6px 9px;margin:8px 0;border:1px solid #b7c9be}
#purchases .hint{font-size:11px;margin-top:13px}
@media(max-width:900px){#tray.with-tabs{width:min(312px,100vw)}#purchases input{font-size:16px}}
@media(max-height:420px){#tray .tray-bar{padding-block:4px}#purchases .filters{padding-block:5px}}
`;

const usd = new Intl.NumberFormat('en-US', {style:'currency',currency:'USD'});
const total = rows => usd.format(rows.reduce((sum,r)=>sum+Math.round(100*Number(r['USD extended'])),0)/100);

function add(parent,tag,text,css){
  const element=document.createElement(tag);
  if(text) element.textContent=text;
  if(css) element.className=css;
  parent.append(element);
  return element;
}

function item(parent,row,locate){
  const card=add(parent,'article');
  add(card,'small',row.Budget);
  add(card,'strong',row.Part);
  const line=add(card,'div',null,'pair');
  add(line,'span',row.Buy+' × '+usd.format(row['USD each']));
  add(line,'b',usd.format(row['USD extended']));
  if(row.Notes) add(card,'p',row.Notes);
  const view=locate(row);
  if(view){
    const button=add(card,'button','View in 3D','locate');
    button.setAttribute('aria-label','View '+row.Part+' in 3D');
    button.onclick=view;
  }
  if(row.Listing?.startsWith('https://')){
    const link=add(card,'a','Supplier listing ↗');
    link.href=row.Listing;
    link.target='_blank';
    link.rel='noopener noreferrer';
    link.setAttribute('aria-label','Supplier listing for '+row.Part);
  }
}

function renderList(panel,rows,locate){
  const filters=add(panel,'div',null,'filters');
  const search=add(filters,'input');
  search.type='search';
  search.placeholder='Search names or specs';
  search.setAttribute('aria-label','Search parts list');
  const totals=add(filters,'div');
  totals.setAttribute('role','status');
  const results=add(panel,'div',null,'results');
  function subtotal(label,items){
    const pair=add(totals,'div',null,'pair');
    add(pair,'span',label);
    add(pair,'b',total(items));
  }
  function render(){
    const query=search.value.toLowerCase().trim();
    const terms=query.split(/\s+/);
    const matches=rows.filter(row=>{
      const text=[row.Group,row.Budget,row.Part,row.Notes].join(' ').toLowerCase();
      return terms.every(word=>text.includes(word));
    });
    totals.replaceChildren();
    if(!query) subtotal('Without options',rows.filter(row=>row.Budget!=='Optional'));
    subtotal(query ? matches.length+' of '+rows.length+' items' : 'All '+rows.length+' items',matches);
    results.replaceChildren();
    const groups=new Map();
    for(const row of matches){
      if(!groups.has(row.Group)) groups.set(row.Group,[]);
      groups.get(row.Group).push(row);
    }
    for(const [name,items] of groups){
      const group=add(results,'details');
      group.open=!!query;
      const heading=add(group,'summary');
      add(heading,'span',name);
      add(heading,'b',total(items));
      for(const row of items) item(group,row,locate);
    }
    if(!matches.length) add(results,'p','No matching parts. Try a shorter name or part number.');
    add(results,'p','Estimates in USD from Parts.csv. Quantities include packs, spares and supplies. Some items are external to the model.','hint');
    results.scrollTop=0;
  }
  search.addEventListener('input',render);
  render();
}

export function setupCatalog(tray,locate){
  const rows=JSON.parse(document.getElementById('catalog').textContent);
  add(document.head,'style',style);
  tray.classList.add('with-tabs');
  const layers=document.createElement('div');
  layers.id='layers';
  layers.append(...tray.children);
  layers.querySelector('.heading strong').textContent='Layers';
  const bar=add(tray,'div',null,'tray-bar');
  const tabs=add(bar,'div');
  tabs.setAttribute('role','tablist');
  tabs.setAttribute('aria-label','Parts');
  bar.append(layers.querySelector('#close'));
  tray.append(layers);
  const purchases=add(tray,'div');
  purchases.id='purchases';
  const panels=[layers,purchases];
  const buttons=panels.map((panel,i)=>{
    const button=add(tabs,'button',i?'Parts list':'Visible parts');
    button.id=panel.id+'-tab';
    button.setAttribute('role','tab');
    button.setAttribute('aria-controls',panel.id);
    panel.setAttribute('role','tabpanel');
    panel.setAttribute('aria-labelledby',button.id);
    button.onclick=()=>select(i);
    return button;
  });
  function select(index){
    buttons.forEach((button,i)=>{
      button.setAttribute('aria-selected',String(i===index));
      button.tabIndex=i===index ? 0 : -1;
      panels[i].hidden=i!==index;
    });
  }
  tabs.addEventListener('keydown',e=>{
    const current=buttons.indexOf(e.target);
    if(current<0) return;
    const next={Home:0,End:1,ArrowLeft:1-current,ArrowRight:1-current}[e.key];
    if(next===undefined) return;
    e.preventDefault();
    select(next);
    buttons[next].focus();
  });
  // Let the native disclosure controls handle Space without playing the tape.
  purchases.addEventListener('keydown',e=>e.stopPropagation());
  select(0);
  renderList(purchases,rows,locate);
}
