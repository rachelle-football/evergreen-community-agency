import os,json
os.environ["WS_NO_BUFFER_UTIL"]=os.environ["WS_NO_UTF_8_VALIDATE"]="1"
from playwright.sync_api import sync_playwright
SVG='<svg viewBox="0 0 600 400" xmlns="http://www.w3.org/2000/svg"><rect width="600" height="400" fill="#1b2a5a"/><circle cx="300" cy="170" r="80" fill="#d9a521"/><text x="300" y="330" fill="#fff" font-size="48" text-anchor="middle" font-family="sans-serif">ABOU G</text></svg>'
HTML='<!doctype html><html><body style="font-family:sans-serif;background:#fff7e6;text-align:center;padding:40px"><h1 style="color:#1b2a5a">Abou Georges</h1><p>Hot man2oushe before school.</p><p><b>Come at 7:15</b></p></body></html>'
MOCK="""
window.__ceoMode='change-then-ok';window.__empMode='redo';window.__n=0;window.__fail=false;
window.DOMPurify={sanitize:(s)=>s};
window.claude={use:async(cap)=>async(msg,opt)=>{await new Promise(r=>setTimeout(r,15));
 if(window.__fail) throw new Error('network down');
 const head=msg.split('Task:')[0];
 if(/Review it as the Creative Director/.test(msg)){ window.__n++; if(window.__ceoMode==='ok') return {text:'OK'}; if(window.__ceoMode==='always-change') return {text:'CHANGE: still not good'}; return {text: window.__n%2===0?'OK':'CHANGE: make it warmer'} }
 if(/Plan this client brief/.test(msg)) return {text:'Art: design the logo\\nCopy: write the slogan and lines\\nVideo: write the 20s script\\nWeb: build the landing page\\nMedia: plan the media and budget\\nDirector: nothing'};
 if(/Plan the brief into tasks/.test(msg)) return {text:'Copy: slogan\\nArt: logo'};
 if(/Do the WHOLE campaign/.test(msg)) return {text:'Everything alone in one go.'};
 if(/Answer exactly "APPROVE"/.test(msg)) return {text:'APPROVE'};
 if(/Produce now the version the Director asked for/.test(msg)) return {text:'DIRECTOR VERSION of the work.'};
 const dis=window.__empMode==='dis'&&/The Creative Director reviewed it/.test(msg);
 let body;
 if(/Art Director of this agency/.test(head)) body='Gold circle on navy.\\n'+SVGX;
 else if(/Copywriter of this agency/.test(head)) body='SLOGAN: Warm bread, warm hearts.\\nHeadline: Breakfast before the bell\\n- Fresh every morning\\n- 2 minutes from school\\n- Students pay less';
 else if(/Video Writer/.test(head)) body='Shot 1: oven door opens...\\nShot 6: slogan on screen.';
 else if(/Web Developer/.test(head)) body='Here is the page.\\n```html\\n'+HTMLX+'\\n```';
 else if(/Media Planner/.test(head)) body='Week 1: WhatsApp groups. Week 2: posters.\\nBUDGET: $150 for ads';
 else body='Generic work.';
 return {text:dis?'DISAGREE: I think the client wants this\\n'+body:body}}};
""".replace('SVGX',json.dumps(SVG)).replace('HTMLX',json.dumps(HTML))
URL='file://'+os.path.abspath('index.html')
fails=[]
def check(c,m):
    print(('PASS ' if c else 'FAIL ')+m)
    if not c: fails.append(m)
with sync_playwright() as pw:
    b=pw.chromium.launch();pg=b.new_page();errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m: m.type=='error' and 'TUNNEL' not in m.text and errs.append(m.text))
    pg.add_init_script(MOCK)
    S=lambda: pg.evaluate("()=>JSON.parse(localStorage.getItem('eca-v1'))")
    settle=lambda: pg.wait_for_function("()=>{const s=JSON.parse(localStorage.getItem('eca-v1'));return s.tasks.length>0&&!s.tasks.some(t=>['doing','ceo'].includes(t.status))&&!document.getElementById('askceo').disabled}",timeout=15000)
    pg.goto(URL);pg.evaluate("()=>localStorage.clear()");pg.reload()
    # agency+brief
    pg.fill('#chair','Ali');pg.fill('#cname','Abou Georges Man2oushe');pg.fill('#caud','students and parents');pg.fill('#cbud','200');pg.fill('#cbrief','Fresh man2oushe before school. Warm and funny.');pg.fill('#cprio','students first');pg.click('#savebrief')
    s=S();check(s['client']['name'].startswith('Abou') and s['chair']=='Ali' and s['rate']==10 and s['client']['prio']=='students first','brief saved with priorities')
    # team
    pg.goto(URL+'#team');pg.click('#hireall');check(len(S()['team'])==6,'hire all = 6 agents');check('Creative Director' in pg.inner_text('#org') and 'Media Planner' in pg.inner_text('#org'),'org chart titles')
    pg.select_option('#erole','Art');pg.fill('#ename','Nadia');pg.click('#hire');check(S()['team']['Art']['name']=='Nadia','rename agent')
    # run campaign
    pg.goto(URL+'#tasks');pg.click('#askceo');settle()
    s=S();roles=[t['role'] for t in s['tasks']];check(roles==['Art','Copy','Video','Web','Media'],'planned 5 tasks in order: %s'%roles)
    check(all(t['status']=='done' and t['by']=='team' for t in s['tasks']),'all team-agreed')
    check(s['coins']==40-1-5*4,'coins used 21: left %d'%s['coins'])
    check('Campaign done' in pg.inner_text('#amsg'),'done message')
    pg.click('#askceo');pg.wait_for_timeout(100);check('already planned' in pg.inner_text('#amsg') and len(S()['tasks'])==5,'second run blocked')
    check(pg.locator('#tasks .svgbox svg').count()==1,'logo svg shown in Work')
    # campaign sheet
    pg.goto(URL+'#campaign');sh=pg.inner_text('#sheet')
    check('Warm bread, warm hearts.' in sh,'slogan extracted')
    check(pg.locator('#sheet .logo svg').count()==1,'logo in sheet')
    check(pg.locator('#sheet iframe').count()==1,'landing page iframe present')
    fr=[f for f in pg.frames if f!=pg.main_frame];check(bool(fr) and 'Abou Georges' in fr[0].content(),'iframe renders landing page')
    check('$150' in sh and '$210' in sh and '$360' in sh,'cost: ads 150 + fee 21x10=210 = 360')
    check('21\nAI calls' in sh and '5\ntasks the team agreed' in sh,'cost stats')
    pg.screenshot(path='/tmp/sheet.png',full_page=True)
    # disagreement + escalate
    pg.goto(URL+'#tasks');pg.evaluate("()=>{window.__empMode='dis';window.__ceoMode='always-change'}")
    pg.select_option('#tto','Copy');pg.fill('#ttext','Write an Arabic version of the slogan');pg.click('#assign');pg.wait_for_timeout(50);settle()
    t=S()['tasks'][-1];check(t['status']=='escalate' and t['chat'][1]['dis'] and t['alt'] and t['alt']['a'].startswith('DIRECTOR') and t['calls']==4,'disagree escalated with two versions (calls=%d)'%t['calls'])
    pg.click('button[data-f="review"]');check(pg.locator('#tasks .task[style]').count()==2 and pg.locator('[data-pick]').count()==2,'two version cards + choose buttons');pg.click('button[data-f="all"]')
    pg.fill('[data-note="6"]','Students first');pg.click('[data-pick="B"][data-id="6"]');t=S()['tasks'][-1];check(t['status']=='done' and t['by']=='board' and t['pick']=='B' and not t['out'].startswith('DIRECTOR') and 'chose B' in t['note'],'board chose B, output = agent version')
    check(S()['log'][-1]['kind']=='decision' and 'Students first' in S()['log'][-1]['text'],'decision logged')
    pg.goto(URL+'#campaign');check('Board chose version B' in pg.inner_text('#sheet'),'decision on sheet');pg.goto(URL+'#tasks')
    # disagree then send both back
    pg.select_option('#tto','Copy');pg.fill('#ttext','Second slogan');pg.click('#assign');pg.wait_for_timeout(50);settle()
    pg.click('[data-redo="7"]');check(S()['tasks'][-1]['status']=='escalate','send both back needs note')
    pg.fill('[data-note="7"]','Try again, shorter');pg.click('[data-redo="7"]');pg.wait_for_timeout(50);settle();t=S()['tasks'][-1];check(t['rounds']==2 and t['alt'] and t['status']=='escalate','send both back reran (disagreed again)')
    pg.click('[data-pick="A"][data-id="7"]');check(S()['tasks'][-1]['out'].startswith('DIRECTOR'),'chose A = director version')
    pg.evaluate("()=>{window.__empMode='redo'}")
    pg.select_option('#tto','Video');pg.fill('#ttext','Shorter script');pg.click('#assign');pg.wait_for_timeout(50);settle()
    t=S()['tasks'][-1];check(t['status']=='escalate' and len(t['chat'])==4,'2 rounds no agreement -> board')
    pg.click('[data-redo="8"]');check(S()['tasks'][-1]['status']=='escalate','send back needs note')
    pg.fill('[data-note="8"]','Use the first version');pg.click('[data-redo="8"]');pg.wait_for_timeout(50);settle();check(S()['tasks'][-1]['rounds']==2,'send back reruns')
    # modes
    pg.evaluate("()=>{const s=JSON.parse(localStorage.getItem('eca-v1'));s.coins=30;localStorage.setItem('eca-v1',JSON.stringify(s))}");pg.reload()
    pg.select_option('#mode','off');pg.select_option('#tto','Media');pg.fill('#ttext','x');pg.click('#assign');pg.wait_for_timeout(50);settle();t=S()['tasks'][-1];check(t['status']=='review' and not t['chat'],'mode off')
    pg.select_option('#mode','all');pg.evaluate("()=>{window.__ceoMode='ok'}");pg.select_option('#tto','Media');pg.fill('#ttext','y');pg.click('#assign');pg.wait_for_timeout(50);settle();t=S()['tasks'][-1];check(t['status']=='review' and len(t['chat'])==1,'mode all')
    pg.select_option('#mode','disagree')
    # error path
    pg.evaluate("()=>{window.__fail=true}");pg.select_option('#tto','Media');pg.fill('#ttext','z');pg.click('#assign');pg.wait_for_timeout(50);settle();t=S()['tasks'][-1];check(t['status']=='todo' and t['out'].startswith('Error'),'error path');pg.evaluate("()=>{window.__fail=false}")
    # coins exhaustion
    pg.evaluate("()=>{const s=JSON.parse(localStorage.getItem('eca-v1'));s.coins=0;localStorage.setItem('eca-v1',JSON.stringify(s))}");pg.reload();pg.select_option('#tto','Media');pg.fill('#ttext','w');pg.click('#assign');pg.wait_for_timeout(100);settle();check('No coins' in S()['tasks'][-1]['out'],'no coins message')
    pg.evaluate("()=>{const s=JSON.parse(localStorage.getItem('eca-v1'));s.coins=1;localStorage.setItem('eca-v1',JSON.stringify(s))}");pg.reload();pg.select_option('#tto','Media');pg.fill('#ttext','v');pg.click('#assign');pg.wait_for_timeout(100);settle();t=S()['tasks'][-1];check(t['status']=='review' and not t['out'].startswith('Error') and t['chat'][-1]['who']=='system','coins ran out mid-discussion: work kept for the board')
    # board log
    pg.goto(URL+'#board');bs=pg.inner_text('#bstats');check('Disagreements' in bs and 'Board decisions' in bs,'board stats');check(pg.locator('#log li').count()>25,'log entries')
    # experiment
    pg.evaluate("()=>{const s=JSON.parse(localStorage.getItem('eca-v1'));s.coins=20;localStorage.setItem('eca-v1',JSON.stringify(s))}");pg.goto(URL+'#experiment');pg.reload()
    pg.click('#runA');pg.wait_for_timeout(500);print('expout:',pg.inner_text('#expout')[:200]);pg.wait_for_function("()=>JSON.parse(localStorage.getItem('eca-v1')).exp.length==1",timeout=5000)
    pg.click('#runB');pg.wait_for_function("()=>JSON.parse(localStorage.getItem('eca-v1')).exp.length==2",timeout=8000)
    pg.click('#recC');e=S()['exp'];check(len(e)==3 and e[0]['calls']==1 and e[1]['calls']==5,'A/B/C: %s'%[(x['run'],x['calls']) for x in e])
    # new client -> gallery
    pg.goto(URL+'#agency');pg.click('#newclient');s=S();check(len(s['gallery'])==1 and s['tasks']==[] and s['coins']==40 and s['client']['name']=='' and len(s['team'])==6,'new client archived, team kept')
    pg.goto(URL+'#gallery');check(pg.locator('#gal .c').count()==1 and pg.locator('#gal .c svg').count()==1,'gallery card with logo')
    pg.click('#gal .c');pg.wait_for_timeout(100);check(location_ok:=pg.evaluate("()=>location.hash")=='#campaign' and 'Abou Georges' in pg.inner_text('#sheet') and 'archived' in pg.inner_text('#cmsg'),'gallery opens archived sheet')
    pg.click('#backcur');pg.wait_for_timeout(50);check('No campaign yet' in pg.inner_text('#sheet'),'fresh campaign sheet empty')
    # reset campaign
    pg.goto(URL+'#board');pg.click('#reset');pg.click('#reset');s=S();check(s['tasks']==[] and len(s['gallery'])==1,'reset keeps gallery')
    print('page errors:',errs);check(not errs,'no page errors')
    b.close()
print('FAILS:',fails)
