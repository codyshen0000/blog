'use strict';
const assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs'),path=require('node:path');
const root=path.join(__dirname,'..');
const meta=JSON.parse(fs.readFileSync(path.join(root,'_data/research_index.json'),'utf8'));
const code=fs.readFileSync(path.join(root,'assets/js/research-archive.js'),'utf8');
const records=Object.keys(meta.issues).sort().map(date=>{
  const post=fs.readFileSync(path.join(root,'_posts',date+'-generative-models-daily.md'),'utf8').split('---')[1];
  const tags=post.match(/^tags: \[(.*)\]/m)[1].split(',').map(s=>s.trim());
  const title=post.match(/^title: "(.*)"/m)[1];
  return {date,tags,title};
});
function mock(){return {hidden:false,value:'',textContent:'',events:{},addEventListener(k,f){this.events[k]=f},setAttribute(k,v){this[k]=v}}}
const cards=records.map(r=>{
  const item=meta.issues[r.date];
  const facets=meta.topics.filter(t=>t.aliases.some(a=>r.tags.includes(a))||(item.topics||[]).includes(t.label)).map(t=>t.label);
  return {...mock(),dataset:{tags:r.tags.join('|'),facets:facets.join('|'),date:r.date,keywords:item.papers.join(' ')},querySelector(){return{textContent:r.title}}};
});
const buttons=['',...meta.topics.map(t=>t.label)].map(tag=>({...mock(),dataset:{tag}}));
const search=mock(),count=mock(),empty=mock(),panel={...mock(),querySelectorAll(){return buttons}};
const document={getElementById(id){return {'er-filter':panel,'er-search':search,'er-result-count':count,'er-no-results':empty}[id]},querySelectorAll(){return cards}};
vm.runInNewContext(code,{document});
const visible=()=>cards.filter(c=>!c.hidden).map(c=>c.dataset.date);
function query(q){search.value=q;search.events.input()}
function select(tag){buttons.find(b=>b.dataset.tag===tag).events.click()}
function expect(q,dates){query(q);assert.deepEqual(visible(),dates,q);}
assert.equal(visible().length,9);
expect('PixRenderer',['2026-12-27']);expect('VidScribe v4',['2026-12-27']);expect('2612.41443',['2026-12-27']);
expect('DRAFT',['2026-12-26']);expect('DaCapo',['2026-12-26']);expect('EditPace',['2026-12-25']);
expect('１２.２７',['2026-12-27']);expect('2026-12-27',['2026-12-27']);expect('2026.12.27',['2026-12-27']);expect('12-27',['2026-12-27']);expect('12.18',['2026-12-18']);expect('2612.27231',['2026-12-18']);
expect('PixRenderer 2612.41443',['2026-12-27']);expect('PixRenderer DaCapo',[]);assert.equal(empty.hidden,false);
query('');select('视频生成');assert.deepEqual(visible(),['2026-12-21','2026-12-24','2026-12-25','2026-12-26','2026-12-27']);expect('DaCapo',['2026-12-26']);
query('');select('少步蒸馏');assert.ok(visible().includes('2026-12-26'));assert.ok(visible().includes('2026-12-21'));
select('');assert.equal(visible().length,9);assert.equal(empty.hidden,true);
console.log('PASS archive search: aliases, IDs, date, NFKC, combined facet, reset, empty results, multi-token queries');
console.log('Facet counts:',Object.fromEntries(meta.topics.map(t=>[t.label,cards.filter(c=>c.dataset.facets.split('|').includes(t.label)).length])));
