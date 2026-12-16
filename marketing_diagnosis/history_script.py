SCRIPT = """
const tabs=[...document.querySelectorAll('button[data-view]')];
function select(key){
  tabs.forEach(t=>{
    t.setAttribute('aria-pressed',t.dataset.view===key);
    document.getElementById(t.dataset.view).hidden=t.dataset.view!==key;
  });
  document.getElementById('back').href='report.html?channel='+key;
}
for(const t of tabs)t.onclick=()=>{select(t.dataset.view);history.replaceState(null,'','?channel='+t.dataset.view);};
for(const panel of document.querySelectorAll('.panel')){
  const filterBtns=[...panel.querySelectorAll('.filter-btn')];
  const toggleBtn=panel.querySelector('.toggle-all-btn');
  const groups=[...panel.querySelectorAll('.group-card')];
  const empty=panel.querySelector('.filter-empty');
  function syncToggle(){
    const visible=groups.flatMap(g=>[...g.querySelectorAll('details.item-row:not([hidden])')]);
    const expanded=visible.length>0 && visible.every(d=>d.open);
    toggleBtn.disabled=!visible.length;
    toggleBtn.dataset.toggle=expanded?'collapse':'expand';
    toggleBtn.textContent=expanded?'全部收起':'全部展开';
  }
  panel.addEventListener('toggle',syncToggle,true);
  panel.addEventListener('click',event=>{
    const link=event.target.closest('a[href^="#"]');
    if(!link)return;
    const target=document.getElementById(link.hash.slice(1));
    if(!target || !panel.contains(target))return;
    if(target.closest('[hidden]'))applyFilter('all');
    if(target.matches('details'))target.open=true;
    target.scrollIntoView({block:'start'});
  });
  function applyFilter(mode){
    filterBtns.forEach(b=>b.setAttribute('aria-pressed',b.dataset.filter===mode));
    let visibleItems=0;
    for(const g of groups){
      let groupVisible=0;
      for(const d of g.querySelectorAll('details.item-row')){
        const st=d.dataset.state;
        const show=mode==='all'||(mode==='down'?st==='down':st!=='flat');
        d.hidden=!show;
        if(show){groupVisible++;visibleItems++;}
      }
      g.hidden=mode!=='all'&&groupVisible===0;
    }
    syncToggle();
    if(empty)empty.hidden=mode==='all'||visibleItems>0;
  }
  filterBtns.forEach(b=>b.onclick=()=>applyFilter(b.dataset.filter));
  if(toggleBtn){
    toggleBtn.onclick=()=>{
      const expand=toggleBtn.dataset.toggle==='expand';
      for(const d of panel.querySelectorAll('details.item-row')){if(!d.hidden)d.open=expand;}
      syncToggle();
    };
  }
}
const key=location.hash.slice(1).split('-')[0]||new URLSearchParams(location.search).get('channel');
select(tabs.some(t=>t.dataset.view===key)?key:tabs[0].dataset.view);
"""
