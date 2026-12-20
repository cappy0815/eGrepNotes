"""3.5: event window after a new goal/penalty fits the screen with the card switched on: no extra button,
OK large and fully visible (also with two assists, long names, +10 button), details scroll inside."""
from pathlib import Path
import json,sys
from playwright.sync_api import sync_playwright,expect
from uihelper import boot,skip_operator,CHROMIUM
OUT=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/tmp/egrep-v35');OUT.mkdir(parents=True,exist_ok=True)
KEY='nev-spielnotiz-v0.1';SET='egrep-settings'
LONG='Mustermann-Beispielhausen, Karl-Friedrich Maximilian'
G={'version':9,'currentPeriod':1,'meta':{'date':'2026-12-20','number':'U13_LL_035','operatorName':'','operatorPrompted':True,'timeMode':'down'},
   'home':{'name':'Neusser EV','players':[{'id':'h'+n,'number':n,'name':LONG if n=='9' else nm,'isGoalie':False} for n,nm in [('9',''),('7','Muster, Kai'),('23','Wenz, Luca')]],'startGoalie':''},
   'away':{'name':'Krefelder EV','players':[{'id':'a4','number':'4','name':LONG,'isGoalie':False}],'startGoalie':''},'events':[],'shootout':[]}
def start(p,clock,kind,team):
    p.locator('#new-event').click()
    for x in clock:p.locator(f'[data-digit="{x}"]').click()
    p.locator('[data-action="next"]').click()
    if p.locator('#time-jump-dialog').is_visible():p.locator('#time-jump-retro').click()
    p.locator(f'[data-type="{kind}"]').click();p.locator(f'[data-team="{team}"]').click()
def check(p,name,size):
    d=p.locator('#detail-dialog');expect(d).to_be_visible()
    g=p.evaluate("""()=>{const d=document.getElementById('detail-dialog').getBoundingClientRect(),o=document.getElementById('detail-ok').getBoundingClientRect();
      return {dTop:d.top,dBottom:d.bottom,okTop:o.top,okBottom:o.bottom,okH:o.height,h:innerHeight,card:!!document.getElementById('detail-card'),ok:document.getElementById('detail-ok').textContent}}""")
    assert g['dTop']>=0 and g['dBottom']<=g['h']+1 and g['okBottom']<=g['h']+1 and g['okH']>=56,(name,size,g)
    assert not g['card'] and g['ok']=='OK · Meldung',(name,g)
    p.screenshot(path=str(OUT/f'{name}-{size[0]}x{size[1]}.png'))
def main():
  with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=CHROMIUM,headless=True,args=['--no-sandbox']);errors=[]
    for size in [(320,480),(360,640),(412,915)]:
      p=b.new_page(viewport={'width':size[0],'height':size[1]});p.on('pageerror',lambda e:errors.append(str(e)))
      boot(p,{KEY:json.dumps(G),SET:json.dumps({'card':True})})
      p.get_by_role('button',name='Spiel',exact=True).click();skip_operator(p)
      start(p,'1800','goal','home')
      for n in ['9','7','23']:p.locator(f'[data-pick-number="{n}"]').click()
      p.locator('[data-action="pick-save"]').click();check(p,'tor-neu',size)
      p.locator('#detail-ok').click();expect(p.locator('#card-dialog')).to_be_visible();p.locator('#card-close').click()
      start(p,'1700','penalty','away');p.locator('[data-pick-number="4"]').click() if p.locator('[data-pick-number="4"]').count() else None
      p.locator('[data-penalty]').first.click()
      check(p,'strafe-neu',size);assert p.locator('#detail-plus10').count()==1
      p.locator('#detail-ok').click();expect(p.locator('#card-dialog')).to_be_visible();p.locator('#card-close').click()
      # existing entry: "Meldung" button is there, window still fits
      p.locator('.event-row').first.click();expect(p.locator('#detail-card')).to_be_visible()
      g=p.evaluate("()=>{const d=document.getElementById('detail-dialog').getBoundingClientRect(),o=document.getElementById('detail-ok').getBoundingClientRect();return [d.bottom,o.bottom,innerHeight]}")
      assert g[0]<=g[2]+1 and g[1]<=g[2]+1,g
      p.locator('#detail-ok').click();p.close()
    # card off: plain "OK", no change in behaviour
    p=b.new_page(viewport={'width':360,'height':640});p.on('pageerror',lambda e:errors.append(str(e)));boot(p,{KEY:json.dumps(G)})
    p.get_by_role('button',name='Spiel',exact=True).click();skip_operator(p);start(p,'1800','goal','home');p.locator('[data-pick-number="9"]').click();p.locator('[data-action="pick-save"]').click()
    assert p.locator('#detail-ok').inner_text()=='OK';p.locator('#detail-ok').click();assert not p.locator('#card-dialog').is_visible();p.close()
    assert not errors,errors;b.close()
  print('V35 UI PASS: new goal (2 assists, long names) and new penalty (+10 button) with card on: window inside the screen, OK >= 56 px and visible, label "OK · Meldung", no extra button; existing entry keeps "Meldung" and fits; card off unchanged; 320x480/360x640/412x915.')
if __name__=='__main__':main()
