/* 실전 연습장 — 사업장 시뮬레이터 (외부 라이브러리 없음) */
(function(){
'use strict';
function $(s,r){return (r||document).querySelector(s)}
function el(t,c,h){var e=document.createElement(t);if(c)e.className=c;if(h!=null)e.innerHTML=h;return e}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function n0(x){return Math.round(x).toLocaleString('ko-KR')}
function won(x){return n0(x)+'원'}
function man(x){return (Math.round(x/1000)/10).toLocaleString('ko-KR')+'만 원'}
function pct(x,d){return (x*100).toFixed(d==null?1:d)+'%'}
function sprite(k){var a=(window.SPRITE_ALIAS||{})[k]||k;return (window.SPRITE||{})[a]||''}
function ncdf(x){var t=1/(1+0.2316419*Math.abs(x)),d=0.3989423*Math.exp(-x*x/2),p=d*t*(0.3193815+t*(-0.3565638+t*(1.781478+t*(-1.821256+t*1.330274))));return x>0?1-p:p}
function npdf(x,m,s){return Math.exp(-0.5*Math.pow((x-m)/s,2))/(s*Math.sqrt(2*Math.PI))}

/* ---------- 장면 정의 ---------- */
var S={};
S.cafe={name:'☕ 동네 카페',learn:[['5장 ⑤ 카페 손익분기','../05_startup_prompt.html#lv5'],['6장 ⑤ 가격 세 방법','../06_prompt_startup.html#lv5']],
  story:'하루 유동인구가 지나가는 골목의 작은 카페입니다. 라테 한 잔 값을 정해야 합니다. 비싸게 받으면 한 잔에 많이 남지만 손님이 줄고, 싸게 받으면 손님은 늘지만 남는 게 적습니다. 원가와 고정비는 매달 들어갑니다.',
  env:[{id:'foot',label:'하루 유동인구(명)',min:4000,max:20000,step:500,v:12000,f:n0},{id:'cost',label:'한 잔 원가(원)',min:800,max:3000,step:50,v:1500,f:won},{id:'fix',label:'월 고정비(만 원)',min:1000,max:5000,step:100,v:3000,f:function(x){return n0(x)+'만 원'}}],
  dec:[{id:'p',label:'라테 가격(원)',min:2500,max:9500,step:50,v:4500,f:won}],
  model:function(v){var buyers=v.foot*0.08*Math.max(0,1-(v.p-3000)/7000);var rev=buyers*v.p*30;var prof=buyers*(v.p-v.cost)*30-v.fix*10000;return {buyers:buyers,rev:rev,prof:prof}},
  xkey:'p',score:function(v){return this.model(v).prof},
  metrics:function(m,v,o){return [['월 영업이익',won(m.prof),m.prof>0],['하루 구매 손님',n0(m.buyers)+'명',m.buyers>=150],['월 매출',won(m.rev),true],['최적 가격과의 차이',won(Math.abs(v.p-o.x)),Math.abs(v.p-o.x)<=200]]},
  g1:{title:'가격과 하루 손님 수 (수요)',y:function(v,x){var w={};for(var k in v)w[k]=v[k];w.p=x;return S.cafe.model(w).buyers},fy:function(y){return n0(y)+'명'}},
  g2:{title:'가격별 월 영업이익 (●내 선택, ★최적)',extra:{label:'월 매출(점선)',y:function(v,x){var w={};for(var k in v)w[k]=v[k];w.p=x;return S.cafe.model(w).rev}},fy:man},
  talk:function(m,v,o){var d=v.p-o.x;return {doc:Math.abs(d)<=200?'지금 가격이 이익의 꼭대기 근처입니다. 왜 여기인지 말로 설명해 볼까요?':(d>0?'가격을 더 올리면 손님이 너무 빨리 줄어듭니다. 곡선의 꼭대기를 찾아보세요.':'한 잔에 남는 돈이 너무 적습니다. 가격을 조금씩 올려 보세요.'),
    asst:'하루 손님 '+n0(m.buyers)+'명, 월 이익 '+won(m.prof)+'이에요. 손익분기 손님은 하루 '+n0(v.fix*10000/30/Math.max(1,v.p-v.cost))+'명이에요.',
    fly:m.rev>m.prof*3&&m.prof<o.y*0.9?'매출은 큰데 이익은 별로야. 매출 꼭대기랑 이익 꼭대기는 같은 자리야?':'원가가 오르면 최적 가격도 그대로일까? 초록 슬라이더도 움직여 봐.',
    robo:v.p<4000?'싸게 팔아야 손님이 몰려! 손님이 많으면 무조건 이득이지!':'비싸게 받을수록 한 잔에 더 남잖아! 9천 원 가자!'}},
  missions:[{t:'① 최적 가격 찾기 — 월 영업이익이 가장 큰 가격을 ±200원 안으로 맞추세요.',ok:function(v,o,T){return T.dec&&Math.abs(v.p-o.x)<=200}},
    {t:'② 함정 관찰 — 월 매출이 가장 큰 가격 쪽으로 옮겨, 그때 이익이 최적보다 3% 이상 낮은 것을 확인하세요.',ok:function(v,o,T){var best=-1e18,bx=0;for(var x=2500;x<=9500;x+=50){var w=Object.assign({},v,{p:x});var r=S.cafe.model(w).rev;if(r>best){best=r;bx=x}}return T.dec&&Math.abs(v.p-bx)<=150&&S.cafe.model(v).prof<=o.y*0.97}},
    {t:'③ 조건 바꾸기 — 원가를 처음(1,500원)보다 500원 이상 바꾼 뒤, 새 최적 가격을 ±200원 안으로 다시 맞추세요.',ok:function(v,o,T){return Math.abs(v.cost-1500)>=500&&Math.abs(v.p-o.x)<=200}}]};

S.mall={name:'👗 패션 쇼핑몰',learn:[['5장 ④ 패션몰 손익','../05_startup_prompt.html#lv4'],['6장 ④ 목표 역산','../06_prompt_startup.html#lv4']],
  story:'자체 제작 옷을 파는 작은 쇼핑몰입니다. 광고비를 늘리면 방문자가 늘지만, 같은 돈을 더 써도 새로 오는 사람은 점점 줄어듭니다(수확 체감). 반품률과 전환율은 시장 상황입니다. 이번 달 광고비를 정하세요.',
  env:[{id:'cvr',label:'전환율(%)',min:1,max:5,step:0.1,v:3,f:function(x){return x.toFixed(1)+'%'}},{id:'ret',label:'반품률(%)',min:0,max:30,step:1,v:12,f:function(x){return x+'%'}},{id:'aov',label:'객단가(원)',min:30000,max:120000,step:1000,v:60000,f:won}],
  dec:[{id:'ad',label:'월 광고비(만 원)',min:0,max:3000,step:10,v:300,f:function(x){return n0(x)+'만 원'}}],
  model:function(v){var vis=20000+870*Math.sqrt(v.ad);var orders=vis*v.cvr/100;var rev=orders*v.aov*(1-v.ret/100);var prof=rev*(1-0.35-0.15)-v.ad*10000-15000000;return {vis:vis,orders:orders,rev:rev,prof:prof}},
  xkey:'ad',score:function(v){return this.model(v).prof},
  metrics:function(m,v,o){return [['월 영업이익',won(m.prof),m.prof>0],['월 방문자',n0(m.vis)+'명',true],['광고비 대비 매출(ROAS)',v.ad>0?pct(m.rev/(v.ad*10000),0):'—',v.ad===0||m.rev/(v.ad*10000)>=4],['최적 광고비와의 차이',n0(Math.abs(v.ad-o.x))+'만 원',Math.abs(v.ad-o.x)<=60]]},
  g1:{title:'광고비와 월 방문자 (수확 체감)',y:function(v,x){return S.mall.model(Object.assign({},v,{ad:x})).vis},fy:function(y){return n0(y)+'명'}},
  g2:{title:'광고비별 월 영업이익 (●내 선택, ★최적)',fy:man},
  talk:function(m,v,o){var d=v.ad-o.x;return {doc:Math.abs(d)<=60?'광고비 1만 원을 더 써서 늘어나는 이익이 1만 원이 안 되는 지점, 거기가 꼭대기입니다.':(d>0?'광고비를 더 쓰는데 이익은 줄고 있어요. 새로 오는 손님이 점점 적어지기 때문입니다.':'아직 광고비가 이익을 더 늘릴 여지가 있습니다.'),
    asst:'방문자 '+n0(m.vis)+'명, 주문 '+n0(m.orders)+'건, 월 이익 '+won(m.prof)+'이에요.',
    fly:v.ret>=20?'반품이 20%가 넘는데 광고부터 늘려? 새는 데부터 막아야지. 반품률을 낮춰 보고 최적 광고비가 어떻게 바뀌는지 봐.':'반품률을 바꾸면 최적 광고비도 바뀔까? 초록 슬라이더를 움직여 봐.',
    robo:v.ad>=1500?'광고비 두 배면 이익도 두 배! 더 써!':'광고를 아끼면 돈을 버는 거지! 0원이 최고!'}},
  missions:[{t:'① 최적 광고비 찾기 — 이익이 가장 큰 광고비를 ±60만 원 안으로 맞추세요.',ok:function(v,o,T){return T.dec&&Math.abs(v.ad-o.x)<=60}},
    {t:'② 함정 관찰 — 광고비를 최적의 두 배 이상으로 올려, 방문자는 늘었는데 이익은 최적보다 줄어든 것을 확인하세요.',ok:function(v,o,T){return T.dec&&v.ad>=o.x*2&&S.mall.model(v).prof<o.y}},
    {t:'③ 조건 바꾸기 — 반품률을 5%p 이상 바꾼 뒤, 새 최적 광고비를 ±60만 원 안으로 다시 맞추세요.',ok:function(v,o,T){return Math.abs(v.ret-12)>=5&&Math.abs(v.ad-o.x)<=60}}]};

S.sort={name:'📮 메일 분류 센터',learn:[['8장 ⑤ 혼동행렬','../08_data_analysis.html#lv5'],['8장 ② 보류 규칙','../08_data_analysis.html#lv2']],
  story:'하루 메일 1만 통을 AI 점수(0~1)로 스팸과 정상으로 나눕니다. 기준선보다 점수가 높으면 스팸함으로 보냅니다. 스팸을 놓치면(FN) 고객이 피해를 보고, 정상 메일을 막으면(FP) 중요한 연락이 사라집니다. 두 실수의 비용은 다릅니다.',
  env:[{id:'sp',label:'스팸 비율(%)',min:5,max:50,step:1,v:20,f:function(x){return x+'%'}},{id:'cfn',label:'스팸 1통 놓침 비용(원)',min:100,max:5000,step:100,v:500,f:won},{id:'cfp',label:'정상 1통 막음 비용(원)',min:100,max:10000,step:100,v:3000,f:won}],
  dec:[{id:'t',label:'스팸 판정 기준선(점수)',min:0.2,max:0.9,step:0.01,v:0.5,f:function(x){return x.toFixed(2)}}],
  model:function(v){var N=10000,ns=N*v.sp/100,nh=N-ns;var fn=ns*ncdf((v.t-0.68)/0.1),tp=ns-fn,fp=nh*(1-ncdf((v.t-0.4)/0.1)),tn=nh-fp;var cost=fn*v.cfn+fp*v.cfp;return {tp:tp,fn:fn,fp:fp,tn:tn,acc:(tp+tn)/N,rec:tp/ns,pre:(tp+fp)>0?tp/(tp+fp):0,cost:cost}},
  xkey:'t',score:function(v){return -this.model(v).cost},
  metrics:function(m,v,o){return [['하루 실수 비용',won(m.cost),Math.abs(v.t-o.x)<=0.02],['정확도',pct(m.acc),m.acc>=0.93],['재현율(스팸 잡은 비율)',pct(m.rec),m.rec>=0.9],['정밀도(스팸 판정 중 진짜)',pct(m.pre),m.pre>=0.9]]},
  g1:{title:'점수 분포와 기준선 (파랑 정상, 분홍 스팸)',dist:true},
  g2:{title:'기준선별 하루 실수 비용 (●내 선택, ★최소)',neg:true,fy:won,extra:{label:'정확도가 가장 높은 곳(▲)',acc:true}},
  talk:function(m,v,o){var d=v.t-o.x;return {doc:Math.abs(d)<=0.02?'비용이 가장 적은 기준선입니다. 정확도가 가장 높은 곳과 같은 자리인지 확인해 보세요.':(d>0?'기준선이 높아 스팸을 많이 놓치고 있습니다.':'기준선이 낮아 정상 메일을 많이 막고 있습니다.'),
    asst:'놓친 스팸 '+n0(m.fn)+'통, 막은 정상 '+n0(m.fp)+'통, 하루 비용 '+won(m.cost)+'이에요.',
    fly:'정확도만 보고 기준선을 정하면, 비싼 실수를 더 많이 할 수도 있어. 두 비용을 바꿔 봐.',
    robo:m.acc>=0.93?'정확도 '+pct(m.acc)+'! 이 정도면 완벽한 기준선이지!':'정확도를 최대로 올리면 다 해결돼!'}},
  missions:[{t:'① 최소 비용 기준선 찾기 — 하루 실수 비용이 가장 적은 기준선을 ±0.02 안으로 맞추세요.',ok:function(v,o,T){return T.dec&&Math.abs(v.t-o.x)<=0.02}},
    {t:'② 함정 관찰 — 정확도가 가장 높은 기준선(▲) ±0.02로 옮겨, 그때 비용이 최소보다 5% 이상 큰 것을 확인하세요.',ok:function(v,o,T){var a=S.sort.accBest(v);return T.dec&&Math.abs(v.t-a)<=0.02&&S.sort.model(v).cost>=-o.y*1.05}},
    {t:'③ 조건 바꾸기 — 두 비용 중 하나를 처음 값의 두 배 이상(또는 절반 이하)으로 바꾼 뒤, 새 최소 비용 기준선을 ±0.02 안으로 맞추세요.',ok:function(v,o,T){var c=(v.cfn>=1000||v.cfn<=250||v.cfp>=6000||v.cfp<=1500);return c&&Math.abs(v.t-o.x)<=0.02}}],
  accBest:function(v){var b=-1,bx=0.5;for(var x=0.2;x<=0.9001;x+=0.01){var a=this.model(Object.assign({},v,{t:x})).acc;if(a>b){b=a;bx=x}}return bx}};

S.team={name:'🛠 AI 업무팀',learn:[['9장 ③ 유사-하네스','../09_harness_prompting.html#lv3'],['9장 ② 관문 설계','../09_harness_prompting.html#lv2']],
  story:'팀이 매주 AI로 보고서·회의록·리뷰 답글을 만듭니다. 결과물마다 품질 관문(출처 대조, 필수 항목 확인 등)을 몇 개 둘지 정해야 합니다. 관문이 하나 늘 때마다 오류가 30%씩 줄지만, 확인하는 데 사람 시간이 듭니다.',
  env:[{id:'jobs',label:'주간 작업량(건)',min:20,max:300,step:10,v:100,f:function(x){return n0(x)+'건'}},{id:'ce',label:'오류 1건 비용(만 원)',min:1,max:50,step:1,v:10,f:function(x){return x+'만 원'}},{id:'e0',label:'관문 없을 때 오류율(%)',min:5,max:40,step:1,v:20,f:function(x){return x+'%'}}],
  dec:[{id:'g',label:'품질 관문 수(개)',min:0,max:12,step:1,v:1,f:function(x){return x+'개'}}],
  model:function(v){var err=v.e0/100*Math.pow(0.7,v.g);var errs=v.jobs*err;var check=v.jobs*v.g*3/60*2.5;var cost=errs*v.ce+check;return {err:err,errs:errs,check:check,cost:cost}},
  xkey:'g',score:function(v){return -this.model(v).cost},
  metrics:function(m,v,o){return [['주간 총비용',n0(m.cost*10000)+'원',v.g===o.x],['남는 오류',n0(m.errs)+'건',m.errs<=v.jobs*0.05],['오류율',pct(m.err),m.err<=0.05],['확인 비용',n0(m.check*10000)+'원',true]]},
  g1:{title:'관문 수와 오류율 (관문마다 30% 감소)',y:function(v,x){return S.team.model(Object.assign({},v,{g:x})).err},fy:function(y){return pct(y)}},
  g2:{title:'관문 수별 주간 총비용 (●내 선택, ★최소)',neg:true,fy:function(y){return n0(y*10000)+'원'}},
  talk:function(m,v,o){return {doc:v.g===o.x?'오류 비용과 확인 비용의 합이 가장 작은 관문 수입니다. 관문은 많을수록 좋은 게 아니라 알맞은 자리에 알맞은 수만큼입니다.':(v.g>o.x?'관문이 너무 많아 확인 비용이 오류를 줄인 효과보다 커졌습니다.':'관문이 부족해 오류 비용이 큽니다.'),
    asst:'관문 '+v.g+'개: 오류율 '+pct(m.err)+', 남는 오류 '+n0(m.errs)+'건, 주간 총비용 '+n0(m.cost*10000)+'원이에요. (관문 1개 확인에 건당 3분, 시간당 2.5만 원으로 가정)',
    fly:'오류 1건 비용이 커지면 관문을 더 세우는 게 맞을까? 초록 슬라이더로 확인해 봐.',
    robo:v.g<=1?'관문은 귀찮아! 프롬프트만 길게 쓰면 돼!':'관문을 12개 다 세우면 오류 0! 무조건 최대!'}},
  missions:[{t:'① 최소 비용 관문 수 찾기 — 주간 총비용이 가장 작은 관문 수를 정확히 맞추세요.',ok:function(v,o,T){return T.dec&&v.g===o.x}},
    {t:'② 함정 관찰 — 관문을 최적보다 4개 이상 많이 세워, 오류는 더 줄었지만 총비용은 늘어난 것을 확인하세요.',ok:function(v,o,T){return T.dec&&v.g>=o.x+4&&S.team.model(v).cost>-o.y}},
    {t:'③ 조건 바꾸기 — 오류 1건 비용을 처음(10만 원)의 두 배 이상 또는 절반 이하로 바꾼 뒤, 새 최적 관문 수를 맞추세요.',ok:function(v,o,T){return (v.ce>=20||v.ce<=5)&&v.g===o.x}}]};

/* ---------- 공용 그리기 ---------- */
function optimum(sc,v){var d=sc.dec[0],best=-1e30,bx=d.min;for(var x=d.min;x<=d.max+1e-9;x+=d.step){var w=Object.assign({},v);w[sc.xkey]=+x.toFixed(4);var s=sc.score(w);if(s>best){best=s;bx=+x.toFixed(4)}}return {x:bx,y:best}}
function svgLine(pts,W,H,pad,opts){var xs=pts.map(function(p){return p[0]}),ys=pts.map(function(p){return p[1]});var x0=Math.min.apply(null,xs),x1=Math.max.apply(null,xs),y0=Math.min.apply(null,ys.concat(opts.ymin!=null?[opts.ymin]:[])),y1=Math.max.apply(null,ys.concat(opts.ymax!=null?[opts.ymax]:[]));if(y1===y0)y1=y0+1;
  function X(x){return pad+(x-x0)/(x1-x0)*(W-2*pad)}function Y(y){return H-pad-(y-y0)/(y1-y0)*(H-2*pad)}return {X:X,Y:Y,y0:y0,y1:y1,path:pts.map(function(p,i){return (i?'L':'M')+X(p[0]).toFixed(1)+' '+Y(p[1]).toFixed(1)}).join('')}}

function build(key,root){
  var sc=S[key],v={},touched={dec:false,env:false};
  sc.env.concat(sc.dec).forEach(function(s){v[s.id]=s.v});
  root.innerHTML='';
  root.appendChild(el('div','story','<b>상황</b> '+esc(sc.story)));
  var g=el('div','ctlgrid');var e1=el('div','ctlbox env','<h4>🌿 시장 환경 (조건)</h4>'),d1=el('div','ctlbox dec','<h4>🔷 내 결정</h4>');g.appendChild(e1);g.appendChild(d1);root.appendChild(g);
  function slider(s,box,kind){var r=el('div','sl');var id='p'+s.id+Math.random().toString(36).slice(2,6);r.innerHTML='<label for="'+id+'">'+esc(s.label)+'</label>';var i=el('input');i.type='range';i.id=id;i.min=s.min;i.max=s.max;i.step=s.step;i.value=s.v;var o=el('output');o.textContent=s.f(s.v);r.appendChild(i);r.appendChild(o);box.appendChild(r);
    i.oninput=function(){v[s.id]=+i.value;o.textContent=s.f(+i.value);touched[kind]=true;draw()}}
  sc.env.forEach(function(s){slider(s,e1,'env')});sc.dec.forEach(function(s){slider(s,d1,'dec')});
  var card=el('div','res');root.appendChild(card);
  var gg=el('div','graphs');var s1=el('figure','gbox'),s2=el('figure','gbox');gg.appendChild(s1);gg.appendChild(s2);root.appendChild(gg);
  var talk=el('div','dialog');root.appendChild(talk);
  var mis=el('div','missions','<h4>미션</h4>');var ul=el('ul');mis.appendChild(ul);root.appendChild(mis);
  var done=sc.missions.map(function(){return false});
  sc.missions.forEach(function(m){ul.appendChild(el('li',null,'<span class="mk">○</span> '+esc(m.t)))});
  root.appendChild(el('div','learn','<b>배운 곳 다시 보기</b> '+sc.learn.map(function(l){return '<a href="'+l[1]+'">'+esc(l[0])+'</a>'}).join(' · ')));
  function draw(){var o=optimum(sc,v);var m=sc.model(v);
    card.innerHTML=sc.metrics(m,v,o).map(function(x){return '<div class="'+(x[2]?'good':'bad')+'"><b>'+x[1]+'</b><span>'+esc(x[0])+'</span></div>'}).join('');
    var d=sc.dec[0],W=520,H=260,pad=40,pts=[],xs=[];for(var x=d.min;x<=d.max+1e-9;x+=(d.max-d.min)/120)xs.push(+x.toFixed(4));
    // graph1
    if(sc.g1.dist){var p1=[],p2=[];for(var k=0;k<=100;k++){var xx=k/100;p1.push([xx,npdf(xx,0.4,0.1)*(1-v.sp/100)]);p2.push([xx,npdf(xx,0.68,0.1)*v.sp/100])}
      var L1=svgLine(p1.concat(p2),W,H,pad,{ymin:0});var pa=p1.map(function(p,i){return (i?'L':'M')+L1.X(p[0]).toFixed(1)+' '+L1.Y(p[1]).toFixed(1)}).join(''),pb=p2.map(function(p,i){return (i?'L':'M')+L1.X(p[0]).toFixed(1)+' '+L1.Y(p[1]).toFixed(1)}).join('');
      s1.innerHTML='<figcaption>'+esc(sc.g1.title)+'</figcaption><svg viewBox="0 0 '+W+' '+H+'" role="img" aria-label="'+esc(sc.g1.title)+'"><rect width="'+W+'" height="'+H+'" fill="#fff"/><line x1="'+pad+'" y1="'+(H-pad)+'" x2="'+(W-pad)+'" y2="'+(H-pad)+'" stroke="#999"/><path d="'+pa+'" fill="none" stroke="#2f63c9" stroke-width="2.5"/><path d="'+pb+'" fill="none" stroke="#d2457f" stroke-width="2.5"/><line x1="'+L1.X(v.t)+'" y1="'+pad/2+'" x2="'+L1.X(v.t)+'" y2="'+(H-pad)+'" stroke="#1d1f2b" stroke-width="2" stroke-dasharray="6 4"/><text x="'+(L1.X(v.t)+6)+'" y="'+(pad/2+12)+'" font-size="12">기준선 '+v.t.toFixed(2)+'</text><text x="'+pad+'" y="'+(H-12)+'" font-size="12" fill="#5d6175">0</text><text x="'+(W-pad)+'" y="'+(H-12)+'" font-size="12" fill="#5d6175" text-anchor="end">AI 스팸 점수 1</text></svg>'}
    else{xs.forEach(function(x){pts.push([x,sc.g1.y(v,x)])});var L=svgLine(pts,W,H,pad,{ymin:0});var cy=sc.g1.y(v,v[sc.xkey]);
      s1.innerHTML='<figcaption>'+esc(sc.g1.title)+'</figcaption><svg viewBox="0 0 '+W+' '+H+'" role="img" aria-label="'+esc(sc.g1.title)+'"><rect width="'+W+'" height="'+H+'" fill="#fff"/><line x1="'+pad+'" y1="'+(H-pad)+'" x2="'+(W-pad)+'" y2="'+(H-pad)+'" stroke="#999"/><path d="'+L.path+'" fill="none" stroke="#2f63c9" stroke-width="2.5"/><circle cx="'+L.X(v[sc.xkey])+'" cy="'+L.Y(cy)+'" r="7" fill="#1d1f2b"/><text x="'+(L.X(v[sc.xkey])+10)+'" y="'+(L.Y(cy)-8)+'" font-size="12">'+esc(sc.g1.fy(cy))+'</text><text x="'+pad+'" y="'+(H-12)+'" font-size="12" fill="#5d6175">'+esc(d.f(d.min))+'</text><text x="'+(W-pad)+'" y="'+(H-12)+'" font-size="12" fill="#5d6175" text-anchor="end">'+esc(d.f(d.max))+'</text></svg>'}
    // graph2
    var p2=[];xs.forEach(function(x){var w=Object.assign({},v);w[sc.xkey]=x;var s=sc.score(w);p2.push([x,sc.g2.neg?-s:s])});var ex=[];
    if(sc.g2.extra&&sc.g2.extra.y){xs.forEach(function(x){ex.push([x,sc.g2.extra.y(v,x)])})}
    var L2=svgLine(p2.concat(ex),W,H,pad,{});var path2=p2.map(function(p,i){return (i?'L':'M')+L2.X(p[0]).toFixed(1)+' '+L2.Y(p[1]).toFixed(1)}).join('');var pathE=ex.length?ex.map(function(p,i){return (i?'L':'M')+L2.X(p[0]).toFixed(1)+' '+L2.Y(p[1]).toFixed(1)}).join(''):'';
    var my=sc.g2.neg?-sc.score(v):sc.score(v),oy=sc.g2.neg?-o.y:o.y;var zero=(L2.y0<0&&L2.y1>0)?'<line x1="'+pad+'" y1="'+L2.Y(0)+'" x2="'+(W-pad)+'" y2="'+L2.Y(0)+'" stroke="#d4402f" stroke-dasharray="3 3"/><text x="'+(W-pad)+'" y="'+(L2.Y(0)-4)+'" font-size="11" fill="#d4402f" text-anchor="end">0 (손익분기)</text>':'';
    var acc='';if(sc.g2.extra&&sc.g2.extra.acc){var ab=sc.accBest(v),aw=Object.assign({},v,{t:ab}),ay=-sc.score(aw);acc='<path d="M'+L2.X(ab)+' '+(L2.Y(ay)-14)+' l-7 12 h14z" fill="#b9770e"/>'}
    s2.innerHTML='<figcaption>'+esc(sc.g2.title)+(sc.g2.extra&&sc.g2.extra.label?' · '+esc(sc.g2.extra.label):'')+'</figcaption><svg viewBox="0 0 '+W+' '+H+'" role="img" aria-label="'+esc(sc.g2.title)+'"><rect width="'+W+'" height="'+H+'" fill="#fff"/>'+zero+(pathE?'<path d="'+pathE+'" fill="none" stroke="#9aa0b5" stroke-width="2" stroke-dasharray="6 4"/>':'')+'<path d="'+path2+'" fill="none" stroke="#138a55" stroke-width="3"/><text x="'+(L2.X(o.x))+'" y="'+(L2.Y(oy)-10)+'" font-size="18" text-anchor="middle" fill="#b9770e">★</text><circle cx="'+L2.X(v[sc.xkey])+'" cy="'+L2.Y(my)+'" r="7" fill="#1d1f2b"/>'+acc+'<text x="'+pad+'" y="'+(H-12)+'" font-size="12" fill="#5d6175">'+esc(d.f(d.min))+'</text><text x="'+(W-pad)+'" y="'+(H-12)+'" font-size="12" fill="#5d6175" text-anchor="end">'+esc(d.f(d.max))+'</text><text x="'+(L2.X(o.x))+'" y="'+(H-pad+16)+'" font-size="11" text-anchor="middle" fill="#b9770e">최적 '+esc(d.f(o.x))+'</text></svg>';
    var t=sc.talk(m,v,o);var nm={doc:'박사',asst:'조수(하루)',fly:'초파리 연구원',robo:'주판봇'},im={doc:'doc_judge',asst:'asst_report',fly:'fly_magnify',robo:'robo_coin'};
    talk.innerHTML=['doc','asst','fly','robo'].map(function(w){return '<div class="say" data-who="'+w+'"><img class="who" src="'+sprite(im[w])+'" alt="" aria-hidden="true"><div><b class="name">'+nm[w]+'</b><p>'+esc(t[w])+'</p></div></div>'}).join('');
    sc.missions.forEach(function(ms,i){if(!done[i]&&(touched.dec||touched.env)&&ms.ok(v,o,touched)){done[i]=true}var li=ul.children[i];li.className=done[i]?'ok':'';li.querySelector('.mk').textContent=done[i]?'✔':'○'});
  }
  draw();
  return {set:function(id,val){v[id]=val;var inp=root.querySelectorAll('input');sc.env.concat(sc.dec).forEach(function(s,i){if(s.id===id){inp[i].value=val;inp[i].dispatchEvent(new Event('input'))}})},state:function(){return {v:v,done:done,o:optimum(sc,v)}}};
}

/* ---------- 탭 ---------- */
var tabs=$('#tabs'),stage=$('#stage'),APIS={};
var keys=Object.keys(S);
keys.forEach(function(k){var b=el('button','chip',S[k].name);b.type='button';b.setAttribute('data-k',k);b.onclick=function(){show(k);history.replaceState(null,'','#'+k)};tabs.appendChild(b)});
function show(k){if(!S[k])k='cafe';Array.prototype.forEach.call(tabs.children,function(b){b.setAttribute('aria-pressed',b.getAttribute('data-k')===k)});Array.prototype.forEach.call(stage.children,function(c){c.hidden=c.getAttribute('data-k')!==k});}
keys.forEach(function(k){var d=el('section','scene');d.setAttribute('data-k',k);stage.appendChild(d);APIS[k]=build(k,d)});
show((location.hash||'#cafe').slice(1));
window.PRACTICE=APIS;
})();
