// 판단판 화면 배치 시험: 탭 5개·필터 막대(탭별 조절)·접기·스크립트 문법·JS가 찾는 id가 화면에 다 있는지
const fs=require('fs'),assert=require('assert'),vm=require('vm');
const html=fs.readFileSync(__dirname+'/../static/sales.html','utf8');
const js=html.slice(html.indexOf('<script>\n')+9,html.lastIndexOf('</script>'));
new vm.Script(js); // 문법
const ids=new Set([...html.matchAll(/id="([^"]+)"/g)].map(m=>m[1]));
const used=new Set([...js.matchAll(/(?:\$|getElementById)\('([a-zA-Z]+)'\)/g)].map(m=>m[1]));
const missing=[...used].filter(i=>!ids.has(i));
assert.deepStrictEqual(missing,[],'화면에 없는 id: '+missing);
for(const t of ['summary','holiday','explore','coupon','market']){assert(ids.has('tab-'+t)&&ids.has('pane-'+t),'탭 '+t);
  assert(new RegExp('data-on="[^"]*\\b'+t+'\\b').test(html),'필터 막대에 '+t+' 조절 없음');}
assert(ids.has('fbar')&&ids.has('fsum')&&ids.has('applied'),'필터 막대·모바일 조건 버튼·적용 중 줄');
assert(!ids.has('dayTable'),'기간 분석과 겹치는 최근 14일 표는 뺌');
assert((html.match(/<details class="more"/g)||[]).length<=6,'접기 6개 이하');
console.log('ok sales layout');
