(function(){
'use strict';
var panel=document.getElementById('er-filter'),search=document.getElementById('er-search'),count=document.getElementById('er-result-count'),empty=document.getElementById('er-no-results');
if(!panel||!search||!count||!empty)return;
var cards=Array.from(document.querySelectorAll('.research-archive-card'));
var buttons=Array.from(panel.querySelectorAll('button[data-tag]'));
var selected='';
function norm(s){return String(s||'').normalize('NFKC').toLowerCase().trim()}
function dateQuery(s){
 var m=s.match(/^(?:(\d{4})[-.])?(\d{1,2})[-.](\d{1,2})$/);
 if(!m||+m[2]<1||+m[2]>12||+m[3]<1||+m[3]>31)return null;
 var month=m[2].padStart(2,'0'),day=m[3].padStart(2,'0');
 return m[1]?m[1]+'-'+month+'-'+day:month+'-'+day;
}
function filter(){
 var raw=norm(search.value),date=dateQuery(raw),q=raw.split(/\s+/).filter(Boolean),visible=0;
 cards.forEach(function(c){var t=c.querySelector('h2'),tags=(c.dataset.tags||'').split('|'),d=c.dataset.date||'';
 var facets=(c.dataset.facets||'').split('|').filter(Boolean);
 var content=norm([t?t.textContent:'',tags.join(' '),facets.join(' '),c.dataset.keywords,d,d.replace(/-/g,'.')].join(' '));
 var show=(!selected||facets.indexOf(selected)!==-1)&&(date?(date.length===10?d===date:d.slice(5)===date):q.every(function(term){return content.indexOf(term)!==-1;}));
 c.hidden=!show;if(show)visible++;
 });
 buttons.forEach(function(b){b.setAttribute('aria-pressed',String((b.dataset.tag||'')===selected))});
 count.textContent=visible+' / '+cards.length+' 期';
 empty.hidden=visible!==0;
}
search.addEventListener('input',filter);
buttons.forEach(function(b){b.addEventListener('click',function(){selected=b.dataset.tag||'';filter();})});
panel.hidden=false;filter();
})();
