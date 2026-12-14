import os,json
os.environ["WS_NO_BUFFER_UTIL"]=os.environ["WS_NO_UTF_8_VALIDATE"]="1"
from playwright.sync_api import sync_playwright
SVG='<svg viewBox="0 0 600 400" xmlns="http://www.w3.org/2000/svg"><rect width="600" height="400" fill="#1b4332"/><path d="M300 60 l90 150 h-40 l60 90 h-220 l60-90 h-40z" fill="#52b788"/><text x="300" y="360" fill="#fff" font-size="44" text-anchor="middle" font-family="sans-serif" font-weight="700">CEDAR KIDS</text></svg>'
HTML='<!doctype html><html><body style="margin:0;font-family:sans-serif;background:#f1faee;text-align:center;padding:40px"><h1 style="color:#1b4332">Cedar Kids</h1><p>Wear the cedar. Plant a cedar.</p><a style="background:#1b4332;color:#fff;padding:12px 20px;border-radius:8px">Order a T-shirt</a></body></html>'
MOCK="""
window.__ceoMode='change-then-ok';window.__empMode='redo';window.__n=0;window.__fail=false;window.__calls=[];
window.DOMPurify={sanitize:(s)=>s};
window.claude={use:async(cap)=>async(msg,opt)=>{window.__calls.push(msg);await new Promise(r=>setTimeout(r,10));
 if(window.__fail) throw new Error('network down');
 const head=msg.split('Task:')[0];
 if(/Run the kickoff meeting/.test(msg)) return {text:'Kickoff: Cedar Kids sells cedar T-shirts to our school. Nour: a bold simple cedar. Sami: warm words. Omar: one clean page. Lina: honest numbers. Rami: WhatsApp first.'};
 if(/Team meeting\\. Your colleague/.test(msg)) return {text:'Good and clear. I would make the price visible.'};
 if(/Review it as the Creative Director/.test(msg)){ window.__n++; if(window.__ceoMode==='ok') return {text:'OK'}; if(window.__ceoMode==='always-change') return {text:'CHANGE: put the sponsor first'}; return {text: window.__n%2===0?'OK':'CHANGE: make it simpler'} }
 if(/Produce now the version the Director asked for/.test(msg)) return {text:'DIRECTOR VERSION.\\n'+SVGX};
 if(/Build the WHOLE company/.test(msg)) return {text:'Everything alone.'};
 if(/Plan this company into tasks/.test(msg)) return {text:'Art: logo\\nCopy: slogan'};
 if(/Answer exactly "APPROVE"/.test(msg)) return {text:'APPROVE'};
 const dis=window.__empMode==='dis'&&/The Creative Director reviewed it/.test(msg);
 let body;
 if(/Art Director of this agency/.test(head)) body='Shapes: a cedar silhouette; a leaf; a mountain. Chosen: the cedar, our symbol.\\nCOLORS: #1b4332, #52b788, #f1faee (forest green = Lebanon, light green = kids, cream = paper)\\n'+SVGX+'\\nCOST: $250';
 else if(/Copywriter of this agency/.test(head)) body='SLOGAN: Wear the cedar. Plant a cedar.\\nHeadline: One shirt, one tree\\n- Printed at school\\n- $12 each\\n- Every shirt plants a cedar\\nShot 1: ... Shot 5: logo.\\nCOST: $120';
 else if(/Web Developer/.test(head)) body='Pages: Home, Shop, Our trees. Domain + hosting: about $40/year.\\n```html\\n'+HTMLX+'\\n```\\nCOST: $300';
 else if(/Business Strategist/.test(head)) body='Customers: 400 students. Competitors (estimates): school shop, online stores, local printers.\\nStart-up: 50 shirts $300, printing $150, stickers $50 = $500.\\nPrice: $12. Monthly costs $60. Break-even: 5 shirts/month.\\nRisks: ...\\nCOST: $200';
 else if(/Marketing Planner/.test(head)) body='Channels: WhatsApp groups, Instagram, the fair.\\nWeek 1 ... Week 4.\\nBUDGET: $80 for ads\\nCOST: $150';
 else body='Generic work.';
 return {text:dis?'DISAGREE: the board priority says the cedar first\\n'+body:body}}};
""".replace('SVGX',json.dumps(SVG)).replace('HTMLX',json.dumps(HTML))
URL='file://'+os.path.abspath('index.html')
fails=[]
def check(c,m):
    print(('PASS ' if c else 'FAIL ')+m)
    if not c: fails.append(m)
with sync_playwright() as pw:
    b=pw.chromium.launch();pg=b.new_page(viewport={'width':1200,'height':900});errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m: m.type=='error' and 'TUNNEL' not in m.text and errs.append(m.text))
    pg.add_init_script(MOCK)
    S=lambda: pg.evaluate("()=>JSON.parse(localStorage.getItem('eca-v2'))")
    settle=lambda: pg.wait_for_function("()=>{const s=JSON.parse(localStorage.getItem('eca-v2'));return s.tasks.length>0&&!s.tasks.some(t=>['doing','ceo','meet'].includes(t.status))&&!document.getElementById('askceo').disabled}",timeout=30000)
    pg.goto(URL);pg.evaluate("()=>localStorage.clear()");pg.reload()
    pg.fill('#chair','Ali');pg.fill('#cname','Cedar Kids');pg.fill('#cwhat','T-shirts and stickers about the Lebanese cedar');pg.click('details summary');pg.fill('#caud','students and parents');pg.fill('#cbud','500');pg.fill('#cbrief','Sold at the school fair. Profits plant cedars.');pg.fill('#cprio','the cedar must be in the logo');pg.click('#savebrief')
    s=S();check(s['client']['what'].startswith('T-shirts') and all(s['client']['want'].values()),'company saved with wants')
    pg.goto(URL+'#team');pg.click('#hireall');check(len(S()['team'])==6 and 'Business Strategist' in pg.inner_text('#org'),'6 agents incl. Strategist')
    pg.goto(URL+'#tasks');pg.click('#askceo');settle()
    s=S();check(s['kick'].startswith('Kickoff') and 'kickoff' in pg.inner_text('#kickoff').lower(),'kickoff shown')
    roles=[t['role'] for t in s['tasks']];check(roles==['Art','Copy','Web','Strategist','Marketing'],'5 tasks from wants: %s'%roles)
    t0=s['tasks'][0];ops=[m for m in t0['chat'] if m.get('op')]
    check(len(ops)==4 and all(m['who'] in ['Copy','Web','Strategist','Marketing'] for m in ops),'4 opinions on the logo from the other agents')
    check(all(t['status']=='done' and t['by']=='team' for t in s['tasks']),'all team-agreed')
    calls=80-s['coins'];check(calls==1+5*(1+4+3),'coins: kickoff 1 + 5×(1 work + 4 opinions + 3 review/redo/review) = %d'%calls)
    check(pg.locator('#tasks .m.op').count()==20,'opinion bubbles rendered (20)')
    pg.goto(URL+'#campaign');sh=pg.inner_text('#sheet')
    check('Wear the cedar' in sh and pg.locator('#sheet .logo svg').count()==1,'kit: slogan + logo')
    check(pg.locator('#sheet .sw').count()==3,'3 colour swatches')
    check(pg.locator('#sheet iframe').count()==1,'website iframe')
    check('$250' in sh and '$120' in sh and '$300' in sh and '$200' in sh and '$150' in sh,'per-deliverable costs')
    fee=calls*10;total=250+120+300+200+150+fee;check(('$%s'%format(total,','))in sh,'total quote $%d'%total)
    check('$80' in sh and 'founder has $500' in sh,'ad budget + founder money')
    check('KICKOFF BY MAYA' in sh.upper() and '20\nopinions' in sh and '<!doctype' not in sh,'kickoff + opinions count on kit, code hidden')
    pg.screenshot(path='/tmp/kit.png',full_page=True)
    # disagreement with opinions off
    pg.goto(URL+'#tasks');pg.select_option('#opin','off');pg.evaluate("()=>{window.__empMode='dis';window.__ceoMode='always-change'}")
    pg.select_option('#tto','Art');pg.fill('#ttext','Second logo idea');pg.click('#assign');pg.wait_for_timeout(50);settle()
    t=S()['tasks'][-1];check(t['status']=='escalate' and t['alt'] and not any(m.get('op') for m in t['chat']),'opinions off: no opinions, disagreement escalated with 2 versions')
    pg.fill('[data-note="6"]','Cedar first');pg.click('[data-pick="B"][data-id="6"]');check(S()['tasks'][-1]['status']=='done','board chose B')
    # max rounds, side with agent / director
    pg.evaluate("()=>{window.__empMode='redo';window.__ceoMode='always-change'}")
    pg.select_option('#tto','Marketing');pg.fill('#ttext','Plan v2');pg.click('#assign');pg.wait_for_timeout(50);settle()
    t=S()['tasks'][-1];check(t['status']=='escalate' and not t.get('alt') and pg.locator('[data-side="agent"]').count()==1,'max rounds: side buttons shown')
    pg.click('[data-side="director"][data-id="%d"]'%t['id']);pg.wait_for_timeout(50);settle();t=S()['tasks'][-1];check(t['rounds']==2 and 'sides with the Director' in t['fb'],'side with director reruns with her note')
    pg.click('[data-side="agent"][data-id="%d"]'%t['id']);t=S()['tasks'][-1];check(t['status']=='done' and 'sided with' in t['note'] and S()['log'][-1]['kind']=='decision','side with agent approves')
    # second start blocked, wants subset on new company
    pg.click('#askceo');pg.wait_for_timeout(100);check('already in progress' in pg.inner_text('#amsg'),'second start blocked')
    pg.goto(URL+'#agency');pg.click('#newclient');s=S();check(len(s['gallery'])==1 and s['kick']=='' and s['coins']==80,'archived; kick cleared')
    pg.fill('#cname','Bake Club');pg.fill('#cwhat','cookies');pg.uncheck('#wants input[data-w="website"]');pg.uncheck('#wants input[data-w="study"]');pg.click('#savebrief')
    pg.goto(URL+'#tasks');pg.evaluate("()=>{window.__ceoMode='ok';window.__empMode='redo'}");pg.click('#askceo');settle()
    roles=[t['role'] for t in S()['tasks']];check(roles==['Art','Copy','Marketing'],'subset wants: %s'%roles)
    pg.goto(URL+'#gallery');check(pg.locator('#gal .c').count()==1 and 'T-shirts' in pg.inner_text('#gal'),'gallery shows archived company')
    pg.click('#gal .c');pg.wait_for_timeout(100);check('Cedar Kids' in pg.inner_text('#sheet'),'archived kit opens');pg.click('#backcur');check('Bake Club' in pg.inner_text('#sheet'),'back to current')
    pg.goto(URL+'#board');bs=pg.inner_text('#bstats');check('Opinions' in bs and pg.locator('#record .rec').count()>=3,'decision record rendered')
    pg.goto(URL+'#experiment');pg.click('#runA');pg.wait_for_function("()=>JSON.parse(localStorage.getItem('eca-v2')).exp.length==1",timeout=5000);pg.click('#runB');pg.wait_for_function("()=>JSON.parse(localStorage.getItem('eca-v2')).exp.length==2",timeout=8000);pg.click('#recC');check(len(S()['exp'])==3,'A/B/C recorded')
    pg.reload();check(pg.input_value('#opin')=='off','opin setting persists')
    print('page errors:',errs);check(not errs,'no page errors')
    b.close()
print('FAILS:',fails)
