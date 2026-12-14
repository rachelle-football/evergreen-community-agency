import os,json,sys
os.environ["WS_NO_BUFFER_UTIL"]=os.environ["WS_NO_UTF_8_VALIDATE"]="1"
from playwright.sync_api import sync_playwright
SVG='<svg viewBox="0 0 600 400" xmlns="http://www.w3.org/2000/svg"><rect width="600" height="400" fill="#1b4332"/><circle cx="300" cy="170" r="90" fill="#52b788"/><text x="300" y="360" fill="#fff" font-size="44" text-anchor="middle" font-family="sans-serif" font-weight="700">ABOU GEORGES</text></svg>'
HTML='<!doctype html><html><body style="margin:0;font-family:sans-serif;background:#1b4332;color:#fff;text-align:center;padding:40px"><h1>Abou Georges</h1><p>Hot from the oven.</p></body></html>'
MOCK="""
window.__revMode='ok';window.__empMode='redo';window.__n=0;window.__fail=false;window.__calls=[];
window.DOMPurify={sanitize:(s)=>s};
window.claude={use:async(cap)=>async(msg,opt)=>{window.__calls.push(msg);await new Promise(r=>setTimeout(r,5));
 if(window.__fail) throw new Error('network down');
 const head=msg.split('\\n\\nTask:')[0];const task=(msg.split('Task:')[1]||'');
 if(/Propose our price list/.test(msg)) return {text:'copy | slogan, headline, 3 lines, caption | $150\\nlogo | logo study + SVG + colours | $300\\nwebsite | one-page site | $400\\nposter | A3 poster | $200\\nvideo | 20 s script | $100\\nstudy | business study | $250\\nmarketing | 4-week plan | $180\\nprint | printing plan | $70\\nWe price by the hours each service takes. Logos cost more because of the study.'};
 if(/Write the proposal summary/.test(msg)) return {text:'We will deliver the words, the logo and the home page for Abou Georges, for Evergreen families, in 12 days.'};
 if(/Write the terms of this quotation/.test(msg)) return {text:'50% to start, 50% on delivery.\\n2 revisions included.\\nThe client owns the work after payment.\\nValid 14 days.'};
 if(/Run the kickoff meeting/.test(msg)) return {text:'Kickoff: Abou Georges brand. Sami writes first, Nour designs with his words, Omar builds with the colours.'};
 if(/Plan the work\\. Deliverables/.test(msg)) return {text:'copy | copy | 2\\nlogo | art | 4\\nwebsite | dev | 5'};
 if(/Department meeting\\. Your colleague/.test(msg)) return {text:'Good. One change: bigger name.'};
 if(/Review it as /.test(msg)){ window.__n++; if(window.__revMode==='ok') return {text:'OK'}; if(window.__revMode==='always-change') return {text:'CHANGE: sponsor first'}; return {text: window.__n%2===0?'OK':'CHANGE: make it simpler'} }
 if(/Design studio discussion/.test(msg)) return {text:'The sun by Rita is strongest; I would make the name bigger.'};
 if(/Creative department proposed/.test(msg)) return {text:'The sun design reaches families best: warm and simple.'};
 if(/Design studio decision/.test(msg)) return {text:'PICK: 2 because the sun is clearer for families'};
 if(/Produce now the version/.test(msg)) return {text:'REVIEWER VERSION.\\n'+SVGX};
 const dis=window.__empMode==='dis'&&/reviewed it and asked/.test(msg);
 let body;
 if(/You are (Nour|Dana|Rita), (Art Director|Designer)/.test(head)) body='Shapes: oven; wheat; sun. Chosen: the sun.\\nCOLORS: #1b4332, #52b788, #f1faee\\n'+SVGX;
 else if(/You are Sami, Copywriter/.test(head)) body='SLOGAN: Hot from the oven.\\nHeadline: Abou Georges\\n- Fresh every morning\\n- Near the school\\n- Family prices\\nCaption: Come taste! #AbouGeorges #Man2oushe #Evergreen';
 else if(/You are Omar, Lead Developer/.test(head)) body='Pages: Home, Menu. Hosting: $40/year.\\n```html\\n'+HTMLX+'\\n```';
 else body='Generic work.';
 return {text:dis?'DISAGREE: the owner priority says simple first\\n'+body:body}}};
""".replace('SVGX',json.dumps(SVG)).replace('HTMLX',json.dumps(HTML))
URL='file://'+os.path.abspath('/home/claude/company/index.html')
fails=[]
def check(c,m):
    print(('PASS ' if c else 'FAIL ')+m)
    if not c: fails.append(m)
with sync_playwright() as pw:
    b=pw.chromium.launch();pg=b.new_page(viewport={'width':1200,'height':900});errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m: m.type=='error' and 'TUNNEL' not in m.text and 'ERR_' not in m.text and errs.append(m.text))
    pg.add_init_script(MOCK)
    pg.goto(URL+'#home');pg.wait_for_timeout(400)
    check(pg.locator('.dept').count()==5,'5 departments on home')
    check('head of department' in pg.locator('#depts').inner_text(),'heads shown')
    check(pg.locator('#hstats').inner_text().count('13')>=1,'13 employees stat')
    # add employee
    pg.click('[data-add="creative"]');pg.fill('#e_name','Rita');pg.fill('#e_role','Designer');pg.click('#e_save');pg.wait_for_timeout(200)
    check('Rita' in pg.locator('#depts').inner_text(),'Rita hired into Creative')
    check('hired Rita' in pg.locator('#feed').inner_text(),'feed shows hire')
    # price list
    pg.goto(URL+'#prices');pg.wait_for_timeout(200);pg.click('#pl_ask');pg.wait_for_timeout(600)
    rows=pg.locator('#pl_rows tr').count();check(rows==8,f'price list 8 rows ({rows})')
    check(pg.locator('[data-pp="1"]').input_value()=='300','logo price from Finance = 300')
    check('waiting for the owner' in pg.locator('#pl_msg').inner_text().lower() or 'approve' in pg.locator('#pl_msg').inner_text().lower(),'price list awaits owner')
    pg.fill('[data-pp="1"]','280');pg.click('#pl_save');pg.wait_for_timeout(200)
    check('approved' in pg.locator('#pl_msg').inner_text().lower(),'price list approved')
    # settings owner
    pg.goto(URL+'#settings');pg.wait_for_timeout(200);pg.fill('#s_owner','Ali');pg.click('#s_save');pg.wait_for_timeout(200)
    # new project
    pg.goto(URL+'#new');pg.wait_for_timeout(200)
    pg.fill('#n_client','Abou Georges');pg.fill('#n_name','Abou Georges brand');pg.fill('#n_what','new look for the bakery')
    pg.click('#n_create');pg.wait_for_timeout(1500)
    check(pg.url.endswith('#project'),'jumped to project')
    t=pg.locator('[data-pv="quote"]').inner_text()
    check('QUOTATION READY' in t,'quotation ready banner')
    check('Q-1001' in t,'quotation number')
    check('12 days' in t,'delivery days parsed')
    check('$830' in t.replace(',',''),'subtotal 150+280+400=830')
    check('Hiba' in t and 'Lara' in t,'Sales + Legal named')
    check('Quotation: owner review' in pg.locator('#p_status').inner_text(),'status quote-review')
    # discount
    pg.fill('#q_disc','10');pg.click('#q_recalc');pg.wait_for_timeout(200)
    t=pg.locator('[data-pv="quote"]').inner_text().replace(',','')
    check('$747' in t,'total after 10% = 747')
    pg.click('#q_approve');pg.wait_for_timeout(200)
    check('WAITING FOR THE CLIENT' in pg.locator('[data-pv="quote"]').inner_text(),'sent to client')
    pg.goto(URL+'#projects');pg.wait_for_timeout(200)
    pt=pg.locator('#plist').inner_text().replace(',','')
    check('Quotation sent' in pt and '$747' in pt,'projects list shows sent + quote')
    pg.goto(URL+'#project');pg.wait_for_timeout(200)
    pg.click('#q_client_ok');pg.wait_for_timeout(2500)
    w=pg.locator('[data-pv="work"]').inner_text()
    check('kickoff' in w.lower(),'kickoff shown')
    check(pg.locator('#tasks > .task').count()==3,'3 tasks')
    check(w.count('AGREEMENT')==3,'3 team agreements')
    check('2 proposals' in w.lower() and 'chosen by nour: rita' in w.lower(),'design studio: 2 proposals, Nour chose Rita')
    check("NOUR CHOSE RITA'S DESIGN" in w,'studio decision banner')
    check('Marketing view' in w,'marketing view in studio')
    check('Logo & colours · Rita' in w,'winner Rita became the logo owner')
    check(pg.locator('[data-usedesign]').count()==1,'owner override button on the other design')
    pg.click('[data-usedesign]');pg.wait_for_timeout(300);w=pg.locator('[data-pv="work"]').inner_text()
    check("Owner chose Dana's design" in w,'owner override works')
    check('department discussion' in w.lower() and 'opinion' in w,'opinions shown')
    check('Rita' in w,'Rita (new designer) gave an opinion')
    check("Uses colleagues' work" in w,'hand-offs shown')
    check(pg.locator('[data-pv="work"] iframe').count()>=1,'website preview iframe')
    check('Delivered' in pg.locator('#p_status').inner_text(),'status delivered after all done')
    pg.click('[data-pt="invoice"]');pg.wait_for_timeout(200)
    iv=pg.locator('[data-pv="invoice"]').inner_text().replace(',','')
    check('INV-1001' in iv and '$747' in iv and 'UNPAID' in iv,'invoice unpaid 747')
    pg.click('#i_paid');pg.wait_for_timeout(200)
    check('PAID · PROJECT CLOSED' in pg.locator('[data-pv="invoice"]').inner_text(),'marked paid')
    pg.click('[data-pt="deliv"]');pg.wait_for_timeout(200)
    d=pg.locator('[data-pv="deliv"]').inner_text()
    check('Hot from the oven.' in d and 'Abou Georges brand' in d,'deliverables sheet')
    pg.click('[data-pt="decisions"]');pg.wait_for_timeout(200)
    dd=pg.locator('[data-pv="decisions"]').inner_text()
    check('Agreement.' in dd and 'Design studio.' in dd,'decisions record incl. studio')
    pg.goto(URL+'#home');pg.wait_for_timeout(200)
    check('$747' in pg.locator('#hstats').inner_text().replace(',',''),'home revenue 747')
    check(len(pg.locator('#feed .f').all())>10,'feed populated')
    # disagreement flow: second project
    pg.evaluate("window.__revMode='always-change';window.__empMode='dis'")
    pg.goto(URL+'#new');pg.wait_for_timeout(200)
    pg.fill('#n_client','Club');pg.fill('#n_name','Club logo');pg.fill('#n_what','a logo')
    pg.uncheck('[data-w="copy"]');pg.uncheck('[data-w="website"]');pg.click('#n_create');pg.wait_for_timeout(1200)
    pg.click('#q_approve');pg.wait_for_timeout(200);pg.click('#q_client_ok');pg.wait_for_timeout(2500)
    w=pg.locator('[data-pv="work"]').inner_text()
    check('DISAGREEMENT · THE OWNER MUST DECIDE' in w,'disagreement banner')
    check('Version A' in w and 'Version B' in w,'two versions')
    check('Side with Nour' in w or 'Side with Maya' in w,'side buttons')
    pg.click('[data-pick="B"]');pg.wait_for_timeout(300)
    w=pg.locator('[data-pv="work"]').inner_text()
    check('APPROVED BY THE OWNER' in w,'owner chose B')
    check('Delivered' in pg.locator('#p_status').inner_text(),'second project delivered')
    # reload persistence
    pg.reload();pg.wait_for_timeout(400);pg.goto(URL+'#projects');pg.wait_for_timeout(200)
    check(pg.locator('#plist tr').count()==2,'2 projects persisted')
    pg.screenshot(path='/home/claude/agency-media/v7-projects.png')
    pg.goto(URL+'#home');pg.wait_for_timeout(300);pg.screenshot(path='/home/claude/agency-media/v7-home.png',full_page=True)
    check(not errs,'no console/page errors: '+str(errs[:3]))
    b.close()
print('FAILS',fails)
sys.exit(1 if fails else 0)
