/* 생성형 AI 활용 전략 · 연구실 해설 공용 스크립트 (흰 배경판) */
(function(){
'use strict';
function $(s,r){return (r||document).querySelector(s)}
function $$(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))}
function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function el(tag,cls,html){var e=document.createElement(tag);if(cls)e.className=cls;if(html!=null)e.innerHTML=html;return e}
function fmtN(n,d){if(!isFinite(n))return '—';return Number(n).toLocaleString('ko-KR',{maximumFractionDigits:d==null?0:d,minimumFractionDigits:0})}
function fmt(v,f){if(f==='won')return fmtN(Math.round(v))+'원';if(f==='man')return fmtN(v,0)+'만 원';if(f==='pct')return fmtN(v*100,1)+'%';if(f==='pct0')return fmtN(v*100,0)+'%';if(f==='x')return fmtN(v,2)+'배';if(f&&f.indexOf('d')===0)return fmtN(v,+f.slice(1));if(f&&f.indexOf('u:')===0)return fmtN(v,1)+f.slice(2);return fmtN(v,0)}
var reduce=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;

/* ---- 캐릭터 그림 ---- */
function sprite(k){var a=(window.SPRITE_ALIAS||{})[k]||k;return (window.SPRITE||{})[a]||''}
$$('img[data-img]').forEach(function(im){var s=sprite(im.getAttribute('data-img'));if(s&&!im.getAttribute('src'))im.src=s});

/* ---- 진행 막대 ---- */
var prog=$('#prog');
function onScroll(){var h=document.documentElement;var m=h.scrollHeight-h.clientHeight;if(prog)prog.style.width=(m>0?h.scrollTop/m*100:0)+'%'}
window.addEventListener('scroll',onScroll,{passive:true});onScroll();

/* ---- 픽셀 그림 보정 (px-fix v1) ---- */
function pxfix(){ $$('img.px').forEach(function(im){ if(!im.naturalWidth)return; var r=im.getBoundingClientRect().width/im.naturalWidth; im.style.imageRendering=(r>=1.9&&Math.abs(r-Math.round(r))<.05)?'pixelated':'auto'; }); }
window.addEventListener('load',pxfix);window.addEventListener('resize',pxfix);

/* ---- 낱말 풀이(점선 밑줄) ---- */
var GL=window.GLOSSARY||{};var tip=el('div',null);tip.id='tip';tip.setAttribute('role','tooltip');document.body.appendChild(tip);
(function(){var terms=Object.keys(GL).sort(function(a,b){return b.length-a.length});if(!terms.length)return;var done={};
  var roots=$$('main p, main li, main td');
  roots.forEach(function(r){ if(r.closest('.say,.quiz,pre,.kgterms,#export,.panel .ctl,button,summary,h2,h3'))return;
    var w=document.createTreeWalker(r,NodeFilter.SHOW_TEXT,null),nodes=[],n;while((n=w.nextNode()))nodes.push(n);
    nodes.forEach(function(t){ if(t.parentNode.closest('.gl,a,b'))return; for(var i=0;i<terms.length;i++){var k=terms[i];if(done[k])continue;var p=t.nodeValue.indexOf(k);if(p<0)continue;
      var after=t.splitText(p);after.splitText(k.length);var s=el('span','gl');s.tabIndex=0;s.textContent=k;s.setAttribute('data-tip',GL[k]);after.parentNode.replaceChild(s,after);done[k]=1;break;} });
  });
})();
function showTip(e){var t=e.target.closest&&e.target.closest('.gl');if(!t){tip.className='';return}tip.textContent=t.getAttribute('data-tip');tip.className='show';var r=t.getBoundingClientRect();var x=Math.min(window.innerWidth-310,Math.max(8,r.left));var y=r.bottom+8;if(y+90>window.innerHeight)y=r.top-tip.offsetHeight-8;tip.style.left=x+'px';tip.style.top=y+'px'}
document.addEventListener('mouseover',showTip);document.addEventListener('focusin',showTip);document.addEventListener('click',function(e){if(e.target.closest&&e.target.closest('.gl'))showTip(e);else tip.className=''});

/* ---- 퀴즈 ---- */
var QT=0,QR=0;
$$('.quiz').forEach(function(q){var cfg=JSON.parse(q.querySelector('script').textContent);var box=el('div');
  cfg.forEach(function(it,ix){var d=el('div','qi');d.appendChild(el('p',null,(ix+1)+'. '+esc(it.q)));var o=el('div','opts');var ex=el('div','exp');ex.hidden=true;QT++;
    it.o.forEach(function(t,j){var b=el('button',null,esc(t));b.type='button';b.onclick=function(){if(d.dataset.done)return;d.dataset.done=1;b.className=(j===it.a)?'ok':'no';o.children[it.a].className='ok';if(j===it.a){QR++;}ex.hidden=false;ex.innerHTML=(j===it.a?'<b style="color:var(--ok)">맞았어요.</b> ':'<b style="color:var(--bad)">아쉬워요.</b> ')+esc(it.e);upd()};o.appendChild(b)});
    d.appendChild(o);d.appendChild(ex);box.appendChild(d)});q.appendChild(box)});
function upd(){$$('.qtotal').forEach(function(s){s.textContent=QR+' / '+QT})}upd();

/* ---- 위젯 ---- */
var W={};
function cfgOf(p){var s=p.querySelector('script.wcfg');return s?JSON.parse(s.textContent):{}}
function evalF(expr,v){try{return Function('v','with(v){return ('+expr+')}')(v)}catch(e){console.error(expr,e);return NaN}}

/* 1) 프롬프트 조립기 */
W.assemble=function(p,c){
  var g=el('div','grid2');var L=el('div','toggles'),R=el('div');g.appendChild(L);g.appendChild(R);p.appendChild(g);
  var pre=el('pre','prompt'),mt=el('div','meter','<i></i>'),lab=el('div','mut'),out=el('div','out');
  R.appendChild(el('div',null,'<b>'+esc(c.preLabel||'AI에게 보내는 프롬프트')+'</b>'));R.appendChild(pre);R.appendChild(lab);R.appendChild(mt);R.appendChild(out);
  c.parts.forEach(function(pt,i){var t=el('label','tg');var cb=el('input');cb.type='checkbox';cb.checked=!!pt.on;cb.onchange=draw;t.appendChild(cb);t.appendChild(el('span',null,'<b>'+esc(pt.label)+'</b><small>'+esc(pt.desc||'')+'</small>'));L.appendChild(t);pt._cb=cb;pt._t=t});
  function draw(){var tot=0,got=0,txt=[];if(c.task)txt.push(esc(c.task));
    c.parts.forEach(function(pt){tot+=pt.w;pt._t.classList.toggle('on',pt._cb.checked);if(pt._cb.checked){got+=pt.w;txt.push('<span class="on">'+esc(pt.text)+'</span>')}});
    pre.innerHTML=txt.join('\n');var s=tot?got/tot:0;mt.firstChild.style.width=Math.round(s*100)+'%';lab.textContent=(c.scoreLabel||'설계 완성도')+' '+Math.round(s*100)+'점 / 100';
    var pick=c.outputs[0];c.outputs.forEach(function(o){if(s*100>=o.min)pick=o});
    out.innerHTML='<h5>'+esc(c.outLabel||'예상되는 답의 모습')+' · '+esc(pick.title)+'</h5>'+pick.text};
  draw()};

/* 2) 나란히 비교 */
W.compare=function(p,c){var bar=el('div','ctl'),v=el('div');p.appendChild(bar);p.appendChild(v);var bs=[];
  c.tabs.forEach(function(t,i){var b=el('button','chip',esc(t.label));b.type='button';b.onclick=function(){show(i)};bar.appendChild(b);bs.push(b)});
  function show(i){bs.forEach(function(b,j){b.setAttribute('aria-pressed',i===j)});var t=c.tabs[i];
    v.innerHTML=(t.prompt?'<b>프롬프트</b><pre class="prompt">'+esc(t.prompt)+'</pre>':'')+(t.output?'<div class="out"><h5>'+esc(c.outLabel||'AI 답의 모습(교재 예시를 줄여 옮김)')+'</h5>'+t.output+'</div>':'')+(t.note?'<p class="interp">'+t.note+'</p>':'')+(t.score!=null?'<div class="meter"><i style="width:'+t.score+'%"></i></div><div class="mut">'+esc(c.scoreLabel||'설계 점검 점수')+' '+t.score+' / 100</div>':'')}
  show(c.start||0)};

/* 3) 단계 넘기기 */
W.stepper=function(p,c){var bar=el('div','stepbar'),v=el('div','stepview'),nav=el('div','ctl');p.appendChild(bar);p.appendChild(v);p.appendChild(nav);var cur=0,bs=[];
  c.steps.forEach(function(s,i){var b=el('button',null,(i+1)+'. '+esc(s.t));b.type='button';b.onclick=function(){go(i)};bar.appendChild(b);bs.push(b)});
  var pv=el('button','btn ghost','← 이전'),nx=el('button','btn','다음 →');pv.type=nx.type='button';pv.onclick=function(){go(cur-1)};nx.onclick=function(){go(cur+1)};nav.appendChild(pv);nav.appendChild(nx);
  function go(i){cur=Math.max(0,Math.min(c.steps.length-1,i));bs.forEach(function(b,j){b.setAttribute('aria-current',j===cur)});v.innerHTML='<h4>'+esc(c.steps[cur].t)+'</h4>'+c.steps[cur].h;pv.disabled=cur===0;nx.disabled=cur===c.steps.length-1}
  go(0)};

/* 4) 골라 담기(분류) */
W.sort=function(p,c){var list=el('div');p.appendChild(list);var res=el('div','verdict mid');var done=0,ok=0;
  c.items.forEach(function(it){var d=el('div','sortitem');d.appendChild(el('span',null,esc(it.t)));var o=el('div','ctl');var opts=it.opts||c.cats;
    opts.forEach(function(ca,j){var b=el('button','chip sm',esc(ca));b.type='button';b.onclick=function(){if(d.dataset.done)return;d.dataset.done=1;done++;var right=(it.c===j);if(right)ok++;d.classList.add(right?'ok':'no');b.setAttribute('aria-pressed','true');var w=el('div','why',(right?'✔ ':'✘ 정답: '+esc(opts[it.c])+' — ')+esc(it.why||''));d.appendChild(w);res.textContent=ok+' / '+done+'개 맞힘'+(done===c.items.length?' · '+(ok===done?'모두 맞았어요!':'틀린 항목의 설명을 읽어 보세요.'):'');};o.appendChild(b)});
    d.appendChild(o);list.appendChild(d)});res.textContent='항목마다 하나를 골라 보세요.';p.appendChild(res)};

/* 5) 계산기(슬라이더) */
W.calc=function(p,c){var box=el('div');p.appendChild(box);var v={};
  c.sliders.forEach(function(s){var r=el('div','sl');var id='s'+Math.random().toString(36).slice(2,8);r.innerHTML='<label for="'+id+'">'+esc(s.label)+'</label>';var i=el('input');i.type='range';i.id=id;i.min=s.min;i.max=s.max;i.step=s.step;i.value=s.v;var o=el('output');r.appendChild(i);r.appendChild(o);box.appendChild(r);s._i=i;s._o=o;i.oninput=draw});
  var res=el('div','res'),vd=el('div'),bars=el('div','bars');p.appendChild(res);if(c.bars)p.appendChild(bars);p.appendChild(vd);
  function draw(){c.sliders.forEach(function(s){v[s.id]=+s._i.value;s._o.textContent=fmt(+s._i.value,s.fmt||'')});
    (c.vars||[]).forEach(function(x){v[x.id]=evalF(x.f,v)});
    res.innerHTML='';c.outs.forEach(function(o){var val=evalF(o.f,v);var cls=o.good?(evalF(o.good,v)?'good':'bad'):'';res.appendChild(el('div',cls,'<b>'+fmt(val,o.fmt)+'</b><span>'+esc(o.label)+'</span>'))});
    if(c.bars){var vals=c.bars.f.map(function(f){return evalF(f,v)});var mx=Math.max.apply(null,vals.map(Math.abs).concat([1e-9]));bars.innerHTML=c.bars.labels.map(function(l,i){return '<div class="row"><span>'+esc(l)+'</span><div class="bar"><i style="width:'+Math.max(0,vals[i]/mx*100)+'%"></i></div><span class="num">'+fmt(vals[i],c.bars.fmt)+'</span></div>'}).join('')}
    vd.innerHTML='';(c.verdict||[]).some(function(x){if(evalF(x['if'],v)){vd.appendChild(el('div','verdict '+(x.cls||'mid'),x.text));return true}})}
  draw()};

/* 6) 다음 토큰 뽑기 */
W.nexttoken=function(p,c){var sent=el('pre','prompt'),r=el('div','sl'),bars=el('div','bars'),ctl=el('div','ctl'),info=el('div','mut');
  r.innerHTML='<label>온도(무작위성)</label>';var t=el('input');t.type='range';t.min=.2;t.max=2;t.step=.1;t.value=1;var o=el('output');r.appendChild(t);r.appendChild(o);
  p.appendChild(sent);p.appendChild(r);p.appendChild(bars);p.appendChild(ctl);p.appendChild(info);
  var st=0,text=c.prefix,seed=7;function rnd(){seed=(seed*16807)%2147483647;return seed/2147483647}
  var go=el('button','btn','다음 낱말 하나 뽑기'),rs=el('button','btn ghost','처음으로');go.type=rs.type='button';ctl.appendChild(go);ctl.appendChild(rs);
  function probs(){var cs=c.steps[Math.min(st,c.steps.length-1)].c;var T=+t.value;var e=cs.map(function(x){return Math.exp(x.s/T)});var z=e.reduce(function(a,b){return a+b},0);return cs.map(function(x,i){return {t:x.t,p:e[i]/z}})}
  function draw(pick){o.textContent=(+t.value).toFixed(1);sent.textContent=text+(st<c.steps.length?' ▍':'');if(st>=c.steps.length){bars.innerHTML='<div class="verdict ok">문장이 끝났습니다. 온도를 바꿔 처음부터 다시 뽑아 보세요.</div>';go.disabled=true;return}go.disabled=false;
    var ps=probs();bars.innerHTML=ps.map(function(x){return '<div class="row'+(pick===x.t?' pick':'')+'"><span>'+esc(x.t)+'</span><div class="bar"><i style="width:'+(x.p*100)+'%"></i></div><span class="num">'+(x.p*100).toFixed(1)+'%</span></div>'}).join('');
    info.textContent='후보 '+ps.length+'개의 확률을 모두 더하면 100%입니다. 온도가 낮으면 1등 후보에 몰리고, 높으면 고르게 퍼집니다.'}
  go.onclick=function(){var ps=probs(),u=rnd(),a=0,pk=ps[ps.length-1].t;for(var i=0;i<ps.length;i++){a+=ps[i].p;if(u<=a){pk=ps[i].t;break}}text+=pk;st++;draw(pk)};
  rs.onclick=function(){st=0;text=c.prefix;seed=7;draw()};t.oninput=function(){draw()};draw()};

/* 7) 어텐션 색칠 */
W.attn=function(p,c){var ctl=el('div','ctl'),s=el('div','attn'),leg=el('div','mut');p.appendChild(ctl);p.appendChild(s);p.appendChild(leg);var bs=[];
  c.queries.forEach(function(q,i){var b=el('button','chip',esc(q.label));b.type='button';b.onclick=function(){show(i)};ctl.appendChild(b);bs.push(b)});
  function show(i){bs.forEach(function(b,j){b.setAttribute('aria-pressed',i===j)});var w=c.queries[i].w;var mx=Math.max.apply(null,w);
    s.innerHTML=c.words.map(function(x,k){var a=w[k]/mx;return '<span title="'+(w[k]*100).toFixed(0)+'%" style="background:rgba(214,60,47,'+(a*0.75).toFixed(2)+');color:'+(a>.55?'#fff':'inherit')+'">'+esc(x)+'</span>'}).join(' ');
    leg.innerHTML=esc(c.queries[i].note||'')+' <span class="num">(색이 진할수록 더 많이 봅니다. 낱말에 마우스를 올리면 비중이 보입니다.)</span>'}
  show(0)};

/* 8) 의미 지도(임베딩) */
W.embed=function(p,c){var NS='http://www.w3.org/2000/svg';var sv=document.createElementNS(NS,'svg');sv.setAttribute('viewBox','0 0 600 400');sv.setAttribute('class','svgbox');sv.setAttribute('role','img');sv.setAttribute('aria-label',c.aria||'낱말 좌표 그림');
  var ctl=el('div','ctl'),info=el('div','verdict mid','점 두 개를 차례로 눌러 거리를 재 보세요.');p.appendChild(ctl);p.appendChild(sv);p.appendChild(info);var sel=[],pts=c.pts.map(function(x){return Object.assign({},x)});
  var col={a:'#2f63c9',b:'#d2457f',c:'#138a55',d:'#b9770e',e:'#7b4fd6'};
  function X(x){return 40+x*52}function Y(y){return 370-y*34}
  function draw(){var h='<rect width="600" height="400" fill="#fff"/>';for(var i=0;i<=10;i++){h+='<line x1="'+X(i)+'" y1="30" x2="'+X(i)+'" y2="370" stroke="#eef0f7"/><line x1="40" y1="'+Y(i)+'" x2="560" y2="'+Y(i)+'" stroke="#eef0f7"/>'}
    if(sel.length===2){var A=pts[sel[0]],B=pts[sel[1]];h+='<line x1="'+X(A.x)+'" y1="'+Y(A.y)+'" x2="'+X(B.x)+'" y2="'+Y(B.y)+'" stroke="#1d1f2b" stroke-dasharray="5 4" stroke-width="2"/>'}
    pts.forEach(function(q,i){var on=sel.indexOf(i)>=0;h+='<g data-i="'+i+'" style="cursor:pointer"><circle cx="'+X(q.x)+'" cy="'+Y(q.y)+'" r="'+(on?11:8)+'" fill="'+(col[q.g]||'#555')+'" stroke="#fff" stroke-width="2"/><text x="'+(X(q.x)+12)+'" y="'+(Y(q.y)+5)+'" font-size="15" font-weight="700" fill="#1d1f2b">'+esc(q.t)+'</text></g>'});
    sv.innerHTML=h}
  sv.addEventListener('click',function(e){var g=e.target.closest('g[data-i]');if(!g)return;var i=+g.getAttribute('data-i');if(sel.length===2)sel=[];if(sel.indexOf(i)<0)sel.push(i);
    if(sel.length===2){var A=pts[sel[0]],B=pts[sel[1]];var d=Math.sqrt(Math.pow(A.x-B.x,2)+Math.pow(A.y-B.y,2));info.className='verdict '+(d<2.5?'ok':d<5?'mid':'no');info.textContent='「'+A.t+'」–「'+B.t+'」 거리 '+d.toFixed(1)+' → '+(d<2.5?'가깝다: 비슷한 맥락에서 함께 쓰이는 말':d<5?'중간: 어느 정도 관련':'멀다: 쓰이는 맥락이 다름')+' (가로 차이 '+Math.abs(A.x-B.x).toFixed(1)+', 세로 차이 '+Math.abs(A.y-B.y).toFixed(1)+')'}else{info.className='verdict mid';info.textContent='「'+pts[i].t+'」를 골랐습니다. 하나 더 눌러 보세요.'}draw()});
  (c.ctx||[]).forEach(function(cx,k){var b=el('button','chip',esc(cx.label));b.type='button';b.onclick=function(){$$('button',ctl).forEach(function(z){z.setAttribute('aria-pressed',z===b)});pts.forEach(function(q,i){if(q.t===cx.word){q.x=cx.x;q.y=cx.y}});sel=[];info.className='verdict mid';info.textContent=cx.note;draw()};ctl.appendChild(b)});
  draw()};

/* 9) 규칙 분류기(산점도) */
W.classify=function(p,c){var NS='http://www.w3.org/2000/svg';var sl=el('div');p.appendChild(sl);var sv=document.createElementNS(NS,'svg');sv.setAttribute('viewBox','0 0 600 380');sv.setAttribute('class','svgbox');sv.setAttribute('role','img');sv.setAttribute('aria-label',c.aria||'산점도');p.appendChild(sv);var res=el('div','res'),vd=el('div');p.appendChild(res);p.appendChild(vd);
  var v={};c.sliders.forEach(function(s){var r=el('div','sl');r.innerHTML='<label>'+esc(s.label)+'</label>';var i=el('input');i.type='range';i.min=s.min;i.max=s.max;i.step=s.step;i.value=s.v;var o=el('output');r.appendChild(i);r.appendChild(o);sl.appendChild(r);s._i=i;s._o=o;i.oninput=draw});
  var xr=c.xr,yr=c.yr;function X(x){return 50+(x-xr[0])/(xr[1]-xr[0])*520}function Y(y){return 340-(y-yr[0])/(yr[1]-yr[0])*310}
  function draw(){c.sliders.forEach(function(s){v[s.id]=+s._i.value;s._o.textContent=s._i.value+(s.unit||'')});var tp=0,n=c.data.length,cm={};
    var h='<rect width="600" height="380" fill="#fff"/>';
    if(c.region){var x0=X(v[c.region.x]),y0=Y(v[c.region.y]);h+='<rect x="'+x0+'" y="30" width="'+(570-x0)+'" height="'+(y0-30)+'" fill="rgba(47,99,201,.08)" stroke="#2f63c9" stroke-dasharray="6 4"/>'}
    if(c.vline){var xv=X(v[c.vline]);h+='<line x1="'+xv+'" y1="30" x2="'+xv+'" y2="340" stroke="#2f63c9" stroke-width="2" stroke-dasharray="6 4"/>'}
    h+='<line x1="50" y1="340" x2="570" y2="340" stroke="#888"/><line x1="50" y1="30" x2="50" y2="340" stroke="#888"/><text x="570" y="376" text-anchor="end" font-size="13" fill="#5d6175">'+esc(c.xlab)+'</text>'+'<text x="50" y="356" font-size="11" fill="#5d6175" text-anchor="middle">'+xr[0]+'</text><text x="570" y="356" font-size="11" fill="#5d6175" text-anchor="middle">'+xr[1]+'</text><text x="44" y="344" font-size="11" fill="#5d6175" text-anchor="end">'+yr[0]+'</text><text x="44" y="36" font-size="11" fill="#5d6175" text-anchor="end">'+yr[1]+'</text>'+'<text x="12" y="24" font-size="13" fill="#5d6175">'+esc(c.ylab)+'</text>';
    var PC=['#2f63c9','#d2457f','#138a55','#b9770e'];
    if(c.lines){c.lines.forEach(function(L){if(L.axis==='x'){var xx=X(v[L.v]);h+='<line x1="'+xx+'" y1="30" x2="'+xx+'" y2="340" stroke="#1d1f2b" stroke-width="2" stroke-dasharray="6 4"/>'}else{var yy=Y(v[L.v]),x0=L.from?X(v[L.from]):50;h+='<line x1="'+x0+'" y1="'+yy+'" x2="570" y2="'+yy+'" stroke="#1d1f2b" stroke-width="2" stroke-dasharray="6 4"/>'}})}
    c.data.forEach(function(d){var r=evalF(c.rule,{x:d[0],y:d[1],v:v,V:v});var pred=c.multi?r:(r?c.labels[0]:c.labels[1]);var ok=pred===d[2];if(ok)tp++;var k=d[2]+'→'+pred;cm[k]=(cm[k]||0)+1;
      h+='<circle cx="'+X(d[0])+'" cy="'+Y(d[1])+'" r="6" fill="'+PC[c.labels.indexOf(d[2])]+'" stroke="'+(ok?'#fff':'#1d1f2b')+'" stroke-width="'+(ok?1.5:2.5)+'"/>'});
    h+='<g font-size="13">'+c.labels.map(function(l,i){var lx=600-90*c.labels.length+i*90;return '<circle cx="'+lx+'" cy="18" r="6" fill="'+PC[i]+'"/><text x="'+(lx+10)+'" y="23">'+esc(l)+'</text>'}).join('')+'</g>';sv.innerHTML=h;
    var acc=tp/n;res.innerHTML='<div class="'+(acc>=c.goal?'good':'bad')+'"><b>'+(acc*100).toFixed(0)+'%</b><span>정확도 ('+tp+' / '+n+' 맞힘)</span></div>'+c.labels.map(function(a){return c.labels.map(function(b){return (a===b||(c.multi&&!cm[a+'→'+b]))?'':'<div><b>'+(cm[a+'→'+b]||0)+'</b><span>'+esc(a)+'를 '+esc(b)+'로 틀림</span></div>'}).join('')}).join('');
    vd.innerHTML=acc>=c.goal?'<div class="verdict ok">'+esc(c.okText)+'</div>':'<div class="verdict mid">'+esc(c.tryText)+'</div>'}
  draw()};

/* 10) 직선 맞추기(회귀) */
W.regress=function(p,c){var NS='http://www.w3.org/2000/svg';var sl=el('div');p.appendChild(sl);var sv=document.createElementNS(NS,'svg');sv.setAttribute('viewBox','0 0 600 380');sv.setAttribute('class','svgbox');sv.setAttribute('role','img');sv.setAttribute('aria-label',c.aria||'산점도와 직선');p.appendChild(sv);var ctl=el('div','ctl'),res=el('div','res');p.appendChild(ctl);p.appendChild(res);
  var ss=[{id:'a',label:'기울기 a ('+c.ylab+' / '+c.xlab+')',min:c.a[0],max:c.a[1],step:c.a[2],v:c.a[3]},{id:'b',label:'절편 b',min:c.b[0],max:c.b[1],step:c.b[2],v:c.b[3]}];
  ss.forEach(function(s){var r=el('div','sl');r.innerHTML='<label>'+esc(s.label)+'</label>';var i=el('input');i.type='range';i.min=s.min;i.max=s.max;i.step=s.step;i.value=s.v;var o=el('output');r.appendChild(i);r.appendChild(o);sl.appendChild(r);s._i=i;s._o=o;i.oninput=draw});
  var n=c.data.length,mx=0,my=0;c.data.forEach(function(d){mx+=d[0];my+=d[1]});mx/=n;my/=n;var sxy=0,sxx=0;c.data.forEach(function(d){sxy+=(d[0]-mx)*(d[1]-my);sxx+=(d[0]-mx)*(d[0]-mx)});var A=sxy/sxx,B=my-A*mx;
  var bt=el('button','btn','AI처럼 가장 잘 맞는 직선 찾기');bt.type='button';bt.onclick=function(){ss[0]._i.value=A;ss[1]._i.value=B;draw(true)};ctl.appendChild(bt);
  var xr=c.xr,yr=c.yr;function X(x){return 50+(x-xr[0])/(xr[1]-xr[0])*520}function Y(y){return 340-(y-yr[0])/(yr[1]-yr[0])*310}
  function draw(best){var a=+ss[0]._i.value,b=+ss[1]._i.value;ss[0]._o.textContent=a.toFixed(2);ss[1]._o.textContent=b.toFixed(1);var e=0;
    var h='<rect width="600" height="380" fill="#fff"/><line x1="50" y1="340" x2="570" y2="340" stroke="#888"/><line x1="50" y1="30" x2="50" y2="340" stroke="#888"/><text x="570" y="376" text-anchor="end" font-size="13" fill="#5d6175">'+esc(c.xlab)+'</text>'+'<text x="50" y="356" font-size="11" fill="#5d6175" text-anchor="middle">'+xr[0]+'</text><text x="570" y="356" font-size="11" fill="#5d6175" text-anchor="middle">'+xr[1]+'</text><text x="44" y="344" font-size="11" fill="#5d6175" text-anchor="end">'+yr[0]+'</text><text x="44" y="36" font-size="11" fill="#5d6175" text-anchor="end">'+yr[1]+'</text>'+'<text x="12" y="24" font-size="13" fill="#5d6175">'+esc(c.ylab)+'</text>';
    c.data.forEach(function(d){var py=a*d[0]+b;e+=Math.abs(d[1]-py);h+='<line x1="'+X(d[0])+'" y1="'+Y(d[1])+'" x2="'+X(d[0])+'" y2="'+Y(py)+'" stroke="#d4402f" stroke-opacity=".45"/><circle cx="'+X(d[0])+'" cy="'+Y(d[1])+'" r="5.5" fill="#2f63c9"/>'});
    h+='<line x1="'+X(xr[0])+'" y1="'+Y(a*xr[0]+b)+'" x2="'+X(xr[1])+'" y2="'+Y(a*xr[1]+b)+'" stroke="#138a55" stroke-width="3"/>';sv.innerHTML=h;
    var mae=e/n,q=c.query;res.innerHTML='<div class="'+(mae<=c.goal?'good':'bad')+'"><b>'+fmtN(mae,1)+c.unit+'</b><span>평균 빗나감(빨간 선 길이의 평균)</span></div><div><b>'+fmtN(a*q+b,0)+c.unit+'</b><span>'+esc(c.qlabel)+'</span></div><div><b>'+fmtN(A,2)+' / '+fmtN(B,1)+'</b><span>가장 잘 맞는 기울기 / 절편</span></div>'}
  draw()};

/* 11) 점검표 */
W.checklist=function(p,c){var box=el('div','chk'),vd=el('div');p.appendChild(box);p.appendChild(vd);var cbs=[];
  c.items.forEach(function(t){var l=el('label');var i=el('input');i.type='checkbox';i.onchange=draw;l.appendChild(i);l.appendChild(el('span',null,esc(t)));box.appendChild(l);cbs.push(i)});
  function draw(){var n=cbs.filter(function(i){return i.checked}).length;var pick=c.verdict[0];c.verdict.forEach(function(x){if(n>=x.min)pick=x});vd.innerHTML='<div class="verdict '+(pick.cls||'mid')+'">'+n+' / '+cbs.length+' · '+esc(pick.text)+'</div>'}
  draw()};

/* 12) 막대 비교(정적) */
W.barview=function(p,c){var ctl=el('div','ctl'),bars=el('div','bars'),note=el('div','mut');p.appendChild(ctl);p.appendChild(bars);p.appendChild(note);var bs=[];
  c.sets.forEach(function(s,i){var b=el('button','chip',esc(s.label));b.type='button';b.onclick=function(){show(i)};ctl.appendChild(b);bs.push(b)});
  function show(i){bs.forEach(function(b,j){b.setAttribute('aria-pressed',i===j)});var s=c.sets[i];var mx=c.max||Math.max.apply(null,s.v);bars.innerHTML=c.labels.map(function(l,k){return '<div class="row"><span>'+esc(l)+'</span><div class="bar"><i style="width:'+(s.v[k]/mx*100)+'%;background:'+(s.color||'var(--info)')+'"></i></div><span class="num">'+fmtN(s.v[k],c.d||0)+(c.unit||'')+'</span></div>'}).join('');note.innerHTML=s.note||''}
  show(0)};

$$('[data-w]').forEach(function(p){var t=p.getAttribute('data-w');try{if(W[t])W[t](p,cfgOf(p));else console.error('no widget',t)}catch(e){console.error('widget',t,e)}});

/* ---- 꾸러미 내려받기 ---- */
function dl(name,txt,type){var b=new Blob([txt],{type:type||'application/json'});var a=document.createElement('a');a.href=URL.createObjectURL(b);a.download=name;document.body.appendChild(a);a.click();setTimeout(function(){URL.revokeObjectURL(a.href);a.remove()},500)}
$$('[data-dl]').forEach(function(b){b.addEventListener('click',function(){var k=b.getAttribute('data-dl');var src=document.getElementById(k);if(!src)return;var t=src.textContent;var nm=b.getAttribute('data-name');dl(nm,t,b.getAttribute('data-type'))})});
$$('[data-copy]').forEach(function(b){b.addEventListener('click',function(){var t=document.getElementById(b.getAttribute('data-copy')).textContent;if(navigator.clipboard)navigator.clipboard.writeText(t).then(function(){b.textContent='복사했어요'})})});
})();
