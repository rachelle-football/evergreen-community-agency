import os,json
os.environ["WS_NO_BUFFER_UTIL"]=os.environ["WS_NO_UTF_8_VALIDATE"]="1"
from playwright.sync_api import sync_playwright
SVG='<svg viewBox="0 0 600 400" xmlns="http://www.w3.org/2000/svg"><rect width="600" height="400" fill="#1b4332"/><circle cx="300" cy="170" r="90" fill="#52b788"/><text x="300" y="360" fill="#fff" font-size="44" text-anchor="middle" font-family="sans-serif" font-weight="700">EVERGREEN CUP</text></svg>'
POSTER='<svg viewBox="0 0 600 850" xmlns="http://www.w3.org/2000/svg"><rect width="600" height="850" fill="#f1faee"/><text x="300" y="200" fill="#1b4332" font-size="60" text-anchor="middle" font-family="sans-serif" font-weight="700">EVERGREEN CUP</text><text x="300" y="300" fill="#1b4332" font-size="30" text-anchor="middle" font-family="sans-serif">One field. Every family.</text><text x="300" y="700" fill="#1b4332" font-size="28" text-anchor="middle" font-family="sans-serif">21 March · 9:00 · Evergreen field</text></svg>'
HTML='<!doctype html><html><body style="margin:0;font-family:sans-serif;background:#1b4332;color:#fff;text-align:center;padding:40px"><h1>Evergreen Cup</h1><p>One field. Every family.</p></body></html>'
MOCK="""
window.__ceoMode='ok';window.__empMode='redo';window.__n=0;window.__fail=false;window.__calls=[];
window.DOMPurify={sanitize:(s)=>s};
window.claude={use:async(cap)=>async(msg,opt)=>{window.__calls.push(msg);await new Promise(r=>setTimeout(r,10));
 if(window.__fail) throw new Error('network down');
 const head=msg.split('Task:')[0];const task=(msg.split('Task:')[1]||'');
 if(/Run the kickoff meeting/.test(msg)) return {text:'Kickoff: the Evergreen Cup campaign. Sami writes first, Nour designs with his words, Omar builds with the colours.'};
 if(/Team meeting\\. Your colleague/.test(msg)) return {text:'Good. One change: show the date bigger.'};
 if(/Review it as the Creative Director/.test(msg)){ window.__n++; if(window.__ceoMode==='ok') return {text:'OK'}; if(window.__ceoMode==='always-change') return {text:'CHANGE: sponsor first'}; return {text: window.__n%2===0?'OK':'CHANGE: make it simpler'} }
 if(/Produce now the version the Director asked for/.test(msg)) return {text:'DIRECTOR VERSION.\\n'+SVGX};
 if(/Do the WHOLE project/.test(msg)) return {text:'Everything alone.'};
 if(/Plan this project into tasks/.test(msg)) return {text:'Art: logo\\nCopy: slogan'};
 if(/Answer exactly "APPROVE"/.test(msg)) return {text:'APPROVE'};
 const dis=window.__empMode==='dis'&&/The Creative Director reviewed it/.test(msg);
 let body;
 if(/Art Director of this agency/.test(head)&&/poster/i.test(task)) body='Poster using the slogan.\\n'+POSTERX+'\\nCOST: $180';
 else if(/Art Director of this agency/.test(head)) body='Shapes: a cup; a ball; a field. Chosen: the ball.\\nCOLORS: #1b4332, #52b788, #f1faee\\n'+SVGX+'\\nCOST: $250';
 else if(/Copywriter of this agency/.test(head)&&/video/i.test(task)) body='Shot 1 ... Shot 5: slogan.\\nCOST: $90';
 else if(/Copywriter of this agency/.test(head)) body='SLOGAN: One field. Every family.\\nHeadline: The Cup is back\\n- 21 March, 9:00\\n- Evergreen field\\n- Free entry\\nCaption: Come cheer! #EvergreenCup #Football #School\\nCOST: $120';
 else if(/Web Developer/.test(head)) body='Pages: Home, Teams. Hosting: $40/year.\\n```html\\n'+HTMLX+'\\n```\\nCOST: $300';
 else if(/Business Strategist/.test(head)) body='Audience: 400 families. Costs $500. Break-even 50 tickets.\\nCOST: $200';
 else if(/Marketing Planner/.test(head)) body='Channels: WhatsApp, Instagram, posters.\\nBUDGET: $80 for ads\\nCOST: $150';
 else body='Generic work.';
 return {text:dis?'DISAGREE: the manager priority says students first\\n'+body:body}}};
""".replace('SVGX',json.dumps(SVG)).replace('POSTERX',json.dumps(POSTER)).replace('HTMLX',json.dumps(HTML))
URL='file://'+os.path.abspath('index.html')
fails=[]
def check(c,m):
    print(('PASS ' if c else 'FAIL ')+m)
    if not c: fails.append(m)
with sync_playwright() as pw:
    b=pw.chromium.launch();pg=b.new_page(viewport={'width':1200,'height':900});errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m: m.type=='error' and 'TUNNEL' not in m.text and errs.append(m.text))
    pg.add_init_script(MOCK)
    S=lambda: pg.evaluate("()=>JSON.parse(localStorage.getItem('eca-v3'))")
    settle=lambda: pg.wait_for_function("()=>{const s=JSON.parse(localStorage.getItem('eca-v3'));return s.tasks.length>0&&!s.tasks.some(t=>['doing','ceo','meet'].includes(t.status))&&!document.getElementById('askceo').disabled}",timeout=40000)
    pg.goto(URL);pg.evaluate("()=>localStorage.clear()");pg.reload()
    # manager settings
    pg.goto(URL+'#manager');pg.fill('#chair','Ali');pg.click('#saveagency');check(S()['chair']=='Ali','manager saved');check(pg.locator('#keycard').is_visible(),'key card in manager settings')
    pg.goto(URL+'#setup');pg.wait_for_timeout(100);check(pg.locator('#v-manager').is_visible(),'#setup opens manager settings')
    # team
    pg.goto(URL+'#team');pg.click('#hireall');check(len(S()['team'])==6 and 'Free' in pg.inner_text('#org'),'team hired, employees free')
    # project
    pg.goto(URL+'#agency');check('OUR FIRST AI COMPANY' in pg.inner_text('#v-agency').upper(),'front screen text')
    pg.fill('#cname','Football Tournament Campaign');pg.fill('#cwhat','a campaign for the school football tournament on 21 March');pg.fill('#caud','students and parents');pg.select_option('#clang','English and Arabic')
    pg.check('#wants input[data-w="video"]');pg.click('#savebrief');pg.wait_for_timeout(800)
    s=S();check(s['client']['lang']=='English and Arabic' and s['client']['want']['video'] and pg.evaluate("()=>location.hash")=='#tasks','project assigned, jumped to workspace')
    pg.click('#askceo');settle()
    s=S();order=[t['deliv'] for t in s['tasks']];check(order==['copy','logo','poster','video','website','marketing'],'tasks in dependency order: %s'%order)
    poster=[t for t in s['tasks'] if t['deliv']=='poster'][0];check(sorted(poster['usesIds'])==[1,2],'poster used copy + logo (ids %s)'%poster['usesIds'])
    web=[t for t in s['tasks'] if t['deliv']=='website'][0];check(sorted(web['usesIds'])==[1,2],'website used copy + logo')
    # the poster prompt contained the copy text
    pc=[m for m in pg.evaluate("()=>window.__calls") if 'Design the poster' in m and 'Task:' in m][0];check('One field. Every family.' in pc and 'Work already approved by your colleagues' in pc,'poster prompt carries the approved slogan')
    check("Uses colleagues' work" in pg.inner_text('#tasks') and "Sami's text" in pg.inner_text('#tasks'),'workspace shows hand-off line')
    check(all(t['status']=='done' for t in s['tasks']),'all done')
    pg.goto(URL+'#team');check('Done: Poster' in pg.inner_text('#org'),'team card shows current/last task')
    pg.goto(URL+'#campaign');sh=pg.inner_text('#sheet')
    check('Football Tournament Campaign' in sh and 'Request:' in sh,'deliverables header with request')
    check(pg.locator('#sheet .logo svg').count()==2,'logo + poster svgs shown')
    check(pg.locator('#sheet iframe').count()==1 and 'Video script' in sh and 'Business study' not in sh,'website iframe, video shown, study hidden (not requested)')
    check('$180' in sh and '$250' in sh and '$120' in sh and '$300' in sh and '$150' in sh and '$90' in sh,'quote per deliverable')
    pg.screenshot(path='/tmp/deliv.png',full_page=True)
    # disagreement + manager decision
    pg.goto(URL+'#tasks');pg.evaluate("()=>{window.__empMode='dis';window.__ceoMode='always-change'}");pg.select_option('#opin','off')
    pg.select_option('#tto','Art');pg.fill('#ttext','Design a second poster');pg.click('#assign');pg.wait_for_timeout(50);settle()
    t=S()['tasks'][-1];check(t['status']=='escalate' and t['alt'],'disagreement with 2 versions')
    check('THE MANAGER MUST DECIDE' in pg.inner_text('#tasks'),'manager banner')
    pg.fill('[data-note="7"]','Students first');pg.click('[data-pick="B"][data-id="7"]');check(S()['tasks'][-1]['status']=='done','manager chose B')
    pg.goto(URL+'#board');bs=pg.inner_text('#v-board');check('Manager decisions' in bs and 'using Sami' in bs,'manager decisions record with hand-offs')
    # portfolio
    pg.goto(URL+'#agency');pg.click('#newclient');check(len(S()['gallery'])==1,'archived to portfolio')
    pg.goto(URL+'#gallery');check('Football Tournament Campaign' in pg.inner_text('#gal') and pg.locator('#gal svg').count()==1,'portfolio card')
    pg.click('#gal .c');pg.wait_for_timeout(100);check('Request:' in pg.inner_text('#sheet') and 'Football' in pg.inner_text('#sheet'),'portfolio opens request + result')
    # experiment labels
    pg.goto(URL+'#experiment');check('Same project brief, three ways' in pg.inner_text('#v-experiment'),'experiment wording')
    print('page errors:',errs);check(not errs,'no page errors')
    b.close()
print('FAILS:',fails)
