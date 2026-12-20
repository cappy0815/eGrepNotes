/* 3.4: event card ("Ereignismeldung") for goals, penalties and penalty shots: picture (canvas, 1080x1350)
   and a short text for WhatsApp. Pure layout; the app passes the facts in. No network, nothing stored. */
(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.EgrepCard=api;})(this,function(){
  'use strict';
  const W=1080,H=1350,RED='#d8172a',BLUE='#165bc5',BG='#111318',PANEL='#1b1e25',MUTED='#9aa1ab',FONT='Arial, Helvetica, sans-serif';
  const LABEL={goal:'TOR',penalty:'STRAFE',penaltyshot:'PENALTY'};
  const periodText=p=>({1:'1. Drittel',2:'2. Drittel',3:'3. Drittel'})[Number(p)]||'';
  // Text for the message (WhatsApp shows it under the picture).
  function text(c){
    const when=[c.time,periodText(c.period)].filter(Boolean).join(', ');
    const score=c.score.home+':'+c.score.away;
    const who=c.who?c.who:'';
    let head,detail;
    if(c.type==='goal'){head='\u{1F3D2} TOR f\u00fcr '+c.teamName+' \u2013 '+score+(c.emptyNet?' (Empty Net)':'');detail=[who,c.assists?'Assists: '+c.assists:''].filter(Boolean).join(' \u00b7 ');}
    else if(c.type==='penalty'){head='\u26d4 STRAFE '+c.teamName+' \u00b7 Stand '+score;detail=[who,c.penalty,c.served].filter(Boolean).join(' \u00b7 ');}
    else {head='\u{1F3AF} PENALTY '+c.teamName+(c.scored?' \u2013 verwandelt, '+score:' \u2013 nicht verwandelt \u00b7 Stand '+score);detail=who;}
    return [head+(when?' ('+when+')':''),detail,c.homeName+' \u2013 '+c.awayName+(c.gameNumber?' \u00b7 '+c.gameNumber:'')].filter(Boolean).join('\n');
  }
  function fit(ctx,str,max,size,weight){let s=size;do{ctx.font=(weight||'bold')+' '+s+'px '+FONT;if(ctx.measureText(str).width<=max)break;s-=2;}while(s>18);return s;}
  function wrap(ctx,str,max,lines){const words=String(str||'').split(/\s+/);const out=[];let cur='';
    for(const w of words){const t=cur?cur+' '+w:w;if(ctx.measureText(t).width<=max||!cur)cur=t;else{out.push(cur);cur=w;}}if(cur)out.push(cur);
    if(out.length>lines){out.length=lines;let last=out[lines-1];while(ctx.measureText(last+'\u2026').width>max&&last.length>1)last=last.slice(0,-1);out[lines-1]=last+'\u2026';}return out;}
  function round(ctx,x,y,w,h,r){ctx.beginPath();ctx.moveTo(x+r,y);ctx.arcTo(x+w,y,x+w,y+h,r);ctx.arcTo(x+w,y+h,x,y+h,r);ctx.arcTo(x,y+h,x,y,r);ctx.arcTo(x,y,x+w,y,r);ctx.closePath();}
  function initials(name){return String(name||'?').split(/\s+/).filter(w=>/^[A-Za-z\u00c0-\u017f]/.test(w)).slice(0,3).map(w=>w[0].toUpperCase()).join('')||'?';}
  function logo(ctx,img,cx,cy,r,name,color){
    ctx.save();ctx.beginPath();ctx.arc(cx,cy,r,0,Math.PI*2);ctx.fillStyle='#fff';ctx.fill();ctx.lineWidth=8;ctx.strokeStyle=color;ctx.stroke();ctx.clip();
    if(img&&img.width){const s=Math.min((r*1.5)/img.width,(r*1.5)/img.height);const w=img.width*s,h=img.height*s;ctx.drawImage(img,cx-w/2,cy-h/2,w,h);}
    else{ctx.fillStyle=color;ctx.font='bold '+Math.round(r*.7)+'px '+FONT;ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillText(initials(name),cx,cy+4);}
    ctx.restore();
  }
  /* c: {type, side, teamName, homeName, awayName, score:{home,away}, time, period, who, assists, penalty, served, scored,
         emptyNet, gameNumber, date}; imgs: {home, away} loaded images or null. */
  function draw(canvas,c,imgs){
    canvas.width=W;canvas.height=H;const ctx=canvas.getContext('2d');const team=c.side==='away'?BLUE:RED;
    ctx.fillStyle=BG;ctx.fillRect(0,0,W,H);
    const g=ctx.createLinearGradient(0,0,0,520);g.addColorStop(0,team);g.addColorStop(1,BG);ctx.globalAlpha=.55;ctx.fillStyle=g;ctx.fillRect(0,0,W,520);ctx.globalAlpha=1;
    // top line: game number and date | period
    ctx.textBaseline='alphabetic';ctx.fillStyle='rgba(255,255,255,.85)';ctx.font='bold 34px '+FONT;ctx.textAlign='left';
    ctx.fillText([c.gameNumber,c.date].filter(Boolean).join(' \u00b7 '),60,84);ctx.textAlign='right';ctx.fillText(periodText(c.period),W-60,84);
    // scoreboard
    logo(ctx,imgs&&imgs.home,215,300,112,c.homeName,RED);logo(ctx,imgs&&imgs.away,W-215,300,112,c.awayName,BLUE);
    ctx.fillStyle='#fff';ctx.textAlign='center';
    [['home',215],['away',W-215]].forEach(([s,x])=>{ctx.font='bold 38px '+FONT;wrap(ctx,c[s+'Name'],400,2).forEach((l,i)=>ctx.fillText(l,x,490+i*46));});
    const scoreTxt=c.score.home+' : '+c.score.away;fit(ctx,scoreTxt,330,150);ctx.fillStyle='#fff';ctx.fillText(scoreTxt,W/2,355);
    // event panel
    const top=640,ph=560;round(ctx,50,top,W-100,ph,36);ctx.fillStyle=PANEL;ctx.fill();
    ctx.save();round(ctx,50,top,W-100,ph,36);ctx.clip();ctx.fillStyle=team;ctx.fillRect(50,top,18,ph);ctx.restore();
    const label=LABEL[c.type]||'';ctx.font='bold 92px '+FONT;ctx.textAlign='left';const lw=ctx.measureText(label).width;
    round(ctx,110,top+60,lw+70,126,24);ctx.fillStyle=team;ctx.fill();ctx.fillStyle='#fff';ctx.fillText(label,145,top+156);
    ctx.textAlign='right';ctx.font='bold 66px '+FONT;ctx.fillStyle='#fff';ctx.fillText(c.time||'',W-110,top+130);
    ctx.font='bold 30px '+FONT;ctx.fillStyle=MUTED;ctx.fillText('Spielzeit',W-110,top+172);
    ctx.textAlign='left';let y=top+262;
    ctx.font='bold 34px '+FONT;ctx.fillStyle=MUTED;ctx.fillText(String(c.teamName||'').toUpperCase().slice(0,48),110,y);y+=82;
    const main=c.who||'';if(main){fit(ctx,main,W-220,70);ctx.fillStyle='#fff';ctx.fillText(main,110,y);y+=70;}
    const extra=c.type==='goal'?[c.assists?'Assists: '+c.assists:'',c.emptyNet?'Empty Net':'']:c.type==='penalty'?[c.penalty,c.served]:[c.scored?'verwandelt':'nicht verwandelt'];
    ctx.fillStyle='#d9dde3';for(const t of extra.filter(Boolean)){fit(ctx,t,W-220,46,'600');ctx.fillText(t,110,y);y+=60;}
    // footer
    ctx.textAlign='center';ctx.font='26px '+FONT;ctx.fillStyle=MUTED;ctx.fillText('eGrep Notes \u00b7 private Spielnotizen, kein offizieller Spielbericht',W/2,H-56);
    return canvas;
  }
  return {W,H,text,draw,periodText,initials};
});
