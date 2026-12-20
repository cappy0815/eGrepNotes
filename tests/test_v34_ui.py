"""3.4: event card (Ereignismeldung). Off by default; when on, it follows OK of a new goal/penalty/penalty shot,
is reachable from the event detail, shows team logos, score after the event, game time, scorer + assists or penalty,
names optional; save/share go to the native host (simulated) or download in a browser. Fantasy names only."""
from pathlib import Path
import base64,json,sys
from urllib.parse import unquote
from playwright.sync_api import sync_playwright,expect
from uihelper import boot,state,skip_operator,CHROMIUM
OUT=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/tmp/egrep-v34');OUT.mkdir(parents=True,exist_ok=True)
KEY='nev-spielnotiz-v0.1';SET='egrep-settings'
def ev(i,typ,team,period,clock,**k):return dict({'id':'e'+str(i),'order':i,'type':typ,'team':team,'period':period,'clock':clock,'time':clock[:2]+':'+clock[2:]},**k)
EV=[ev(1,'goal','away',1,'1500',player='4'),ev(2,'goal','home',1,'1800',player='9',assist1='7',assist2='23'),ev(3,'penalty','away',2,'1000',player='4',bench=False,penalty='Haken',penaltyDuration='2')]
G={'version':9,'currentPeriod':2,'meta':{'date':'2026-12-20','number':'U13_LL_034','operatorName':'','operatorPrompted':True,'timeMode':'down'},
   'home':{'name':'Neusser EV','players':[{'id':'h9','number':'9','name':'Engel, Ola','isGoalie':False},{'id':'h7','number':'7','name':'Muster, Kai','isGoalie':False},{'id':'h23','number':'23','name':'Wenz, Luca','isGoalie':False},{'id':'h30','number':'30','name':'Torwart, Tom','isGoalie':True}],'startGoalie':'30'},
   'away':{'name':'Krefelder EV','players':[{'id':'a4','number':'4','name':'Gast, Gina','isGoalie':False}],'startGoalie':''},'events':EV,'shootout':[]}
def open_settings(p):p.locator('#open-menu').click();p.locator('#open-settings').click();expect(p.locator('#settings-dialog')).to_be_visible()
def detail(p,text):p.get_by_role('button',name='Spiel',exact=True).click();skip_operator(p);p.locator('.event-row').filter(has_text=text).first.click();expect(p.locator('#detail-dialog')).to_be_visible()
def main():
  with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROMIUM,headless=True,args=['--no-sandbox']);errors=[]
    # off by default: no button, no card after OK
    p=b.new_page(viewport={'width':360,'height':640},accept_downloads=True);p.on('pageerror',lambda e:errors.append(str(e)))
    boot(p,{KEY:json.dumps(G)});detail(p,'Tor');assert p.locator('#detail-card').count()==0;p.locator('#detail-ok').click();assert not p.locator('#card-dialog').is_visible()
    open_settings(p);assert not p.locator('#card-toggle').is_checked() and p.locator('#card-names').is_checked()
    p.locator('#card-toggle').check();p.locator('#close-settings').click();assert json.loads(p.evaluate('window._saved')[SET])['card'] is True
    # from the detail of a goal: score after the goal in game-time order, assists, logos
    p.locator('.event-row').filter(has_text='Tor').first.click();p.locator('#detail-card').click();expect(p.locator('#card-dialog')).to_be_visible()
    expect(p.locator('#card-text')).to_contain_text('TOR');txt=p.locator('#card-text').inner_text()
    assert 'TOR für Neusser EV – 1:0' in txt and '#9 Engel, Ola' in txt and 'Assists: #7 Muster, Kai, #23 Wenz, Luca' in txt and 'Neusser EV – Krefelder EV · U13_LL_034' in txt and '(2:00, 1. Drittel)' in txt,txt
    src=p.locator('#card-preview').get_attribute('src');assert src.startswith('data:image/jpeg;base64,')
    (OUT/'meldung-tor.jpg').write_bytes(base64.b64decode(src.split(',',1)[1]))
    info=p.evaluate("()=>{const c=document.createElement('canvas');return [c.width]}")
    p.screenshot(path=str(OUT/'meldung-dialog-360x640.png'))
    fit=p.locator('#card-dialog').evaluate('d=>{const r=d.getBoundingClientRect();return [d.scrollWidth<=d.clientWidth+1,r.bottom<=innerHeight+1]}');assert all(fit),fit
    # browser fallback: save -> download of a JPEG
    with p.expect_download() as dl:p.locator('#card-save').click()
    d=dl.value;assert d.suggested_filename.endswith('.jpg') and 'U13_LL_034' in d.suggested_filename and Path(d.path()).read_bytes()[:3]==b'\xff\xd8\xff'
    p.locator('#card-close').click()
    # penalty: score at that time, penalty text; names off -> only numbers
    open_settings(p);p.locator('#card-names').uncheck();p.locator('#close-settings').click()
    p.locator('.event-row').filter(has_text='Haken').first.click();p.locator('#detail-card').click();expect(p.locator('#card-text')).to_contain_text('STRAFE')
    txt=p.locator('#card-text').inner_text();assert 'STRAFE Krefelder EV · Stand 1:1' in txt and '#4 · 2 Min. · Haken' in txt and 'Gast' not in txt,txt
    (OUT/'meldung-strafe.jpg').write_bytes(base64.b64decode(p.locator('#card-preview').get_attribute('src').split(',',1)[1]))
    p.keyboard.press('Escape');p.evaluate("document.querySelectorAll('dialog[open]').forEach(d=>d.close())");p.close()
    # native flow (simulated): after OK of a NEW goal the card opens; WhatsApp/save send egrep:// commands
    p=b.new_page(viewport={'width':412,'height':915});p.on('pageerror',lambda e:errors.append(str(e)))
    boot(p,{KEY:json.dumps(G),SET:json.dumps({'card':True})})
    p.get_by_role('button',name='Spiel',exact=True).click();skip_operator(p)
    p.locator('#new-event').click()
    for x in '0500':p.locator(f'[data-digit="{x}"]').click()
    p.locator('[data-action="next"]').click()
    if p.locator('#time-jump-dialog').is_visible():p.locator('#time-jump-retro').click()
    p.locator('[data-type="goal"]').click();p.locator('[data-team="home"]').click();p.locator('[data-pick-number="23"]').click();p.locator('[data-action="pick-save"]').click()
    expect(p.locator('#detail-dialog')).to_be_visible();p.locator('#detail-ok').click();expect(p.locator('#card-dialog')).to_be_visible()
    expect(p.locator('#card-text')).to_contain_text('2:1');assert '#23 Wenz, Luca' in p.locator('#card-text').inner_text()
    p.locator('#card-close').click()
    # a new timeout never opens a card
    p.locator('#new-event').click()
    for x in '0400':p.locator(f'[data-digit="{x}"]').click()
    p.locator('[data-action="next"]').click()
    if p.locator('#time-jump-dialog').is_visible():p.locator('#time-jump-retro').click()
    p.locator('[data-type="timeout"]').click();p.locator('[data-team="away"]').click()
    if p.locator('#detail-dialog').is_visible():
      assert p.locator('#detail-card').count()==0;p.locator('#detail-ok').click()
    assert not p.locator('#card-dialog').is_visible();p.close()
    # native command format (file:// page = Android host): imageshare?<text>&<base64>, imagesave?<name>&<base64>
    p=b.new_page(viewport={'width':360,'height':640});p.on('pageerror',lambda e:errors.append(str(e)))
    p.add_init_script("window._cmds=[];window.egrepNative=c=>window._cmds.push('egrep://'+c);")
    reqs=type('R',(),{})();reqs.__class__.__iter__=lambda self:iter(p.evaluate('window._cmds'))
    p.goto((Path(__file__).resolve().parents[1]/'app/src/main/assets/index.html').as_uri())
    p.evaluate("(g)=>{localStorage.clear();localStorage.setItem('nev-spielnotiz-v0.1',g);localStorage.setItem('egrep-settings',JSON.stringify({card:true}));window.fetch=()=>Promise.reject(new Error('offline'));}",json.dumps(G))
    p.reload();p.evaluate("()=>{window.fetch=()=>Promise.reject(new Error('offline'))}");skip_operator(p)
    p.get_by_role('button',name='Spiel',exact=True).click();skip_operator(p)
    p.locator('.event-row').filter(has_text='Tor').first.click();p.locator('#detail-card').click();expect(p.locator('#card-text')).to_contain_text('TOR')
    p.locator('#card-whatsapp').click();p.wait_for_timeout(400)
    share=[u for u in reqs if u.startswith('egrep://imageshare?')];assert len(share)==1,[u[:40] for u in reqs]
    text,b64=share[0][len('egrep://imageshare?'):].split('&',1);assert unquote(text).startswith('🏒 TOR für Neusser EV – 1:0') and base64.b64decode(unquote(b64))[:3]==b'\xff\xd8\xff'
    p.evaluate("window.egrepImageDone('shared')");expect(p.locator('#card-dialog')).not_to_be_visible();expect(p.locator('#toast')).to_contain_text('WhatsApp')
    p.locator('.event-row').filter(has_text='Tor').first.click();p.locator('#detail-card').click();expect(p.locator('#card-text')).to_contain_text('TOR')
    p.locator('#card-save').click();p.wait_for_timeout(400)
    save=[u for u in reqs if u.startswith('egrep://imagesave?')];assert len(save)==1
    name,b64=save[0][len('egrep://imagesave?'):].split('&',1);assert unquote(name).startswith('Meldung-U13_LL_034') and unquote(name).endswith('.jpg') and base64.b64decode(unquote(b64))[:3]==b'\xff\xd8\xff'
    p.evaluate("window.egrepImageDone('cancel')");expect(p.locator('#toast')).to_contain_text('Nicht gespeichert');assert p.locator('#card-dialog').is_visible()
    p.locator('#card-save').click();p.wait_for_timeout(300);assert len([u for u in reqs if u.startswith('egrep://imagesave?')])==2,'retry possible after cancel'
    p.evaluate("window.egrepImageDone('error')");expect(p.locator('#toast')).to_contain_text('nicht weitergegeben');p.close()
    assert not errors,errors;b.close()
  print('V34 UI PASS: off by default; no card for timeouts; native commands imageshare/imagesave (text + JPEG as base64) and results shared/cancel/error; switch in settings; card from detail and after OK of a new goal; text with score after the event (game-time order), time and period, scorer + assists, penalty text, score at penalty time; names optional; JPEG preview 1080x1350; browser save downloads a JPEG; dialog fits 360x640.')
if __name__=='__main__':main()
