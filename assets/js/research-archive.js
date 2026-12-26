(function(){
'use strict';
var panel=document.getElementById('er-filter'),search=document.getElementById('er-search'),count=document.getElementById('er-result-count'),empty=document.getElementById('er-no-results');
if(!panel||!search||!count||!empty)return;
var cards=Array.from(document.querySelectorAll('.research-archive-card'));
var buttons=Array.from(panel.querySelectorAll('button[data-tag]'));
var selected='';
function norm(s){return String(s||'').normalize('NFKC').toLowerCase().trim()}
function filter(){
 var q=norm(search.value),visible=0;
 cards.forEach(function(c){var t=c.querySelector('h2'),tags=(c.dataset.tags||'').split('|'),d=c.dataset.date||'';
 var content=norm([t?t.textContent:'',tags.join(' '),d,d.replace(/-/g,'.')].join(' '));
 var show=(!selected||tags.indexOf(selected)!==-1)&&(!q||content.indexOf(q)!==-1);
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
