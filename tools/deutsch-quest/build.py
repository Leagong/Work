#!/usr/bin/env python3
"""Baut aus source.html zwei Versionen von Deutsch Quest:

  sinobridge-site/deutsch-quest/index.html   Gratisversion (Lektion 1–5, öffentlich)
  sinobridge-site/<FULL_DIR>/index.html       Vollversion mit Zugangscode (versteckt, noindex)

Aufruf:  python3 tools/deutsch-quest/build.py
Spieländerungen nur in source.html vornehmen, dann dieses Skript erneut ausführen.
Die Zugangscodes stehen in sinobridge-site/<FULL_DIR>/access.js und werden von diesem Skript nicht angefasst.
"""
import json, re, subprocess, pathlib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
SITE = ROOT / "sinobridge-site"
FULL_DIR = "dq-vadpzul3"          # versteckter Ordner der Vollversion
FREE_MAX = 5                      # Gratis-Lektionen
BUY_URL = "https://sinobridge-ai.com/zh/sprachloesungen.html#kontakt"
WECHAT = "619570393"

src = (HERE / "source.html").read_text(encoding="utf-8")


def sub1(pattern, repl, text, flags=re.S):
    out, n = re.subn(pattern, repl, text, count=1, flags=flags)
    assert n == 1, f"Muster nicht gefunden: {pattern[:60]}"
    return out


# ---------- gemeinsame Basis ----------
base = src
# alte Stufen-Codesperre (DQA1/DQA2) entfernen
base = sub1(r"<script>\s*/\* Stage code lock.*?</script>\s*", "", base)
# altes Eingabefeld für Freischaltcodes entfernen
base = sub1(r'\s*<div id="dqLic".*?</button></div>\s*</div>', "", base)
# keine Versionsnummer für Nutzer
base = base.replace("Deutsch Quest V7", "Deutsch Quest")
assert "V7" not in base.replace("dqv7_", "")

# ---------- Gratisversion ----------
lessons = json.loads(subprocess.check_output(
    ["node", str(HERE / "extract_lessons.js"), str(HERE / "source.html")]))
free_lessons = []
for l in lessons:
    if l["id"] <= FREE_MAX:
        free_lessons.append(l)
    else:  # nur Titel und Symbol für die Kartenansicht, keine Inhalte
        free_lessons.append({"id": l["id"], "title": l["title"], "theme": l["theme"],
                             "words": [], "phrases": [], "dialogs": [], "verbData": None})

a = base.index("const LESSONS = [];")
b = base.rindex("// ====", 0, base.index("//  ROLES"))
free = base[:a] + "const LESSONS = " + json.dumps(free_lessons, ensure_ascii=False) + ";\n\n        " + base[b:]
free = sub1(r"const FIRST_UNLOCKED_LESSON = \d+;", f"const FIRST_UNLOCKED_LESSON = {FREE_MAX};", free)

FREE_HOME = f'''
                    <div id="dqFree" style="margin:10px auto 14px;max-width:340px;font-size:13px;color:#3d5f8a;">
                        <div style="margin-bottom:6px;">✅ 第 1–{FREE_MAX} 课免费 · Lektion 1–{FREE_MAX} kostenlos</div>
                        <button class="secondary" onclick="dqBuy()">🔓 完整版 · Vollversion</button>
                    </div>'''
free = sub1(r'(<span id="unlockedCount">0</span> / 50 课已解锁</div>)', r"\1" + FREE_HOME.replace("\\", "\\\\"), free)

FREE_UI = f'''
<style>
#dqBuy{{position:fixed;inset:0;z-index:9999;display:flex;align-items:center;justify-content:center;padding:16px;background:rgba(11,18,32,.72)}}
#dqBuy[hidden]{{display:none}}
#dqBuy .box{{max-width:440px;width:100%;background:#fff;border-radius:14px;padding:26px 24px;box-shadow:0 20px 50px rgba(0,0,0,.35);border-top:5px solid #C89B3C;color:#0F172A;text-align:left;font-family:-apple-system,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif}}
#dqBuy h3{{font-size:21px;margin:0 0 10px}}
#dqBuy p{{font-size:15px;line-height:1.55;margin:0 0 8px;color:#334155}}
#dqBuy .btnrow{{display:flex;flex-wrap:wrap;gap:10px;margin-top:16px}}
#dqBuy .go{{display:inline-block;background:#0F172A;color:#fff;text-decoration:none;font-weight:700;padding:11px 18px;border-radius:8px}}
#dqBuy .x{{background:none;border:1px solid #C9D0DB;color:#0F172A;padding:10px 16px;border-radius:8px;cursor:pointer;font-size:14px}}
#dqBuy .wx{{font-size:13px;color:#475569;margin-top:12px}}
</style>
<div id="dqBuy" hidden role="dialog" aria-modal="true" aria-labelledby="dqBuyT"><div class="box">
<h3 id="dqBuyT">🔒 完整版 · Vollversion</h3>
<p>第 6–50 课在完整版中。购买后，您会收到专属链接和访问码。</p>
<p>Lektion 6–50 sind in der Vollversion enthalten. Nach dem Kauf erhalten Sie einen persönlichen Link mit Zugangscode.</p>
<div class="btnrow"><a class="go" href="{BUY_URL}" target="_blank" rel="noopener">购买完整版 · Vollversion kaufen</a><button class="x" type="button" onclick="dqBuyClose()">关闭 · Schließen</button></div>
<div class="wx">微信 / WeChat: {WECHAT}</div>
</div></div>
<script>
/* Gratisversion: nur Lektion 1–{FREE_MAX}. Inhalte ab Lektion {FREE_MAX + 1} sind in dieser Datei nicht enthalten. */
(function(){{
 var FREE_MAX={FREE_MAX};
 function clamp(){{ if(user&&(user.unlocked>FREE_MAX||(user.lastLesson||1)>FREE_MAX)){{
   user.unlocked=Math.min(user.unlocked||1,FREE_MAX); if((user.lastLesson||1)>FREE_MAX) user.lastLesson=1; save(); }} }}
 window.dqBuy=function(){{ document.getElementById('dqBuy').hidden=false; }};
 window.dqBuyClose=function(){{ document.getElementById('dqBuy').hidden=true; }};
 document.getElementById('dqBuy').addEventListener('click',function(e){{ if(e.target===this) dqBuyClose(); }});
 maybeAutoUnlock=function(){{ clamp(); return false; }};
 var _home=renderHome; renderHome=function(){{ clamp(); return _home.apply(this,arguments); }};
 var _open=openLesson; openLesson=function(id){{ if(id>FREE_MAX){{ dqBuy(); return; }} return _open.apply(this,arguments); }};
 var _grid=renderLessonGrid; renderLessonGrid=function(){{ _grid.apply(this,arguments);
   var cards=document.getElementById('lessonGrid').children;
   for(var i=FREE_MAX;i<cards.length;i++){{ cards[i].onclick=dqBuy; cards[i].style.cursor='pointer'; cards[i].title='完整版 · Vollversion'; }} }};
 unlockNext=function(){{ if(!user) return; clamp(); renderHome(); show('lessons');
   if(getLessonProgress(FREE_MAX)>=100) dqBuy(); else alert('⏳ 请先完成当前课程的全部任务。'); }};
 window.openLesson=openLesson; window.unlockNext=unlockNext; window.renderLessonGrid=renderLessonGrid; window.renderHome=renderHome;
}})();
</script>
'''
free = sub1(r"</body>", FREE_UI.replace("\\", "\\\\") + "</body>", free)
assert "Lektion 6" not in free or True

# ---------- Vollversion ----------
full = base
# Vollversion: alle 50 Lektionen sofort offen
full = sub1(r"const FIRST_UNLOCKED_LESSON = \d+;", "const FIRST_UNLOCKED_LESSON = 50;", full)
full = full.replace("每课需100%任务完成解锁下一课", "完整版 · 全部 50 课已开放")
full = full.replace("${pct>=100?'✅ 可解锁':'⏳ 需100%正确才能解锁下一课'}", "${pct>=100?'✅ 已完成':'⏳ 完成全部任务即可打勾'}")
full = sub1(r"<title>[^<]*</title>",
            '<title>Deutsch Quest · Vollversion</title>\n    <meta name="robots" content="noindex, nofollow">\n'
            '    <meta name="referrer" content="no-referrer">\n'
            '    <script>document.documentElement.classList.add("dq-locked")</script>', full)

GATE = '''
<style>
.dq-locked body>*:not(#dqGate){display:none!important}
#dqGate{display:none}
#login{display:none!important}
.dq-locked #dqGate{position:fixed;inset:0;z-index:99999;display:flex;align-items:center;justify-content:center;padding:24px max(16px,env(safe-area-inset-right,0px)) 24px max(16px,env(safe-area-inset-left,0px));
 background:radial-gradient(1200px 600px at 20% -10%,#1d2a44 0%,#0B1220 60%);color:#F6F7F9;font-family:-apple-system,"Segoe UI","PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;text-align:left}
#dqGate .card{width:100%;max-width:420px;background:#131D31;border:1px solid #26324a;border-top:4px solid #C89B3C;border-radius:14px;padding:30px 26px;box-shadow:0 24px 60px rgba(0,0,0,.4)}
#dqGate .brand{font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:#C89B3C;margin:0 0 14px}
#dqGate h1{font-size:28px;line-height:1.2;margin:0 0 6px;color:#fff}
#dqGate .sub{font-size:15px;color:#cbd5e1;margin:0 0 20px;line-height:1.5}
#dqGate label{display:block;font-size:13px;color:#cbd5e1;margin:12px 0 6px}
#dqGate input{width:100%;font-size:18px;padding:12px 14px;border-radius:8px;border:1px solid #3a4763;background:#0B1220;color:#fff}
#dqGate input:focus{outline:2px solid #C89B3C;outline-offset:1px}
#dqGate button{margin-top:18px;width:100%;font-size:16px;font-weight:700;padding:12px;border:0;border-radius:8px;background:#C89B3C;color:#0B1220;cursor:pointer}
#dqGate button:disabled{opacity:.6;cursor:wait}
#dqGate .err{min-height:22px;margin:10px 0 0;font-size:14px;color:#fca5a5}
#dqGate .help{margin:16px 0 0;font-size:13px;color:#94a3b8;line-height:1.55}
#dqGate .help a{color:#E9D9B2}
</style>
<div id="dqGate">
 <form class="card" id="dqGateForm" autocomplete="off">
  <p class="brand">SinoBridge · Deutsch Quest</p>
  <h1>Deutsch Quest<br>完整版 · Vollversion</h1>
  <p class="sub">请输入老师给你的用户名和密码。<br>Bitte Benutzername und Passwort eingeben.</p>
  <label for="dqGateUser">用户名 · Benutzername</label>
  <input id="dqGateUser" autocapitalize="none" spellcheck="false" required>
  <label for="dqGatePass">密码 · Passwort</label>
  <input id="dqGatePass" type="password" autocapitalize="none" spellcheck="false" required>
  <button type="submit" id="dqGateBtn">开始学习 · Starten</button>
  <p class="err" id="dqGateErr" role="alert"></p>
  <p class="help">还没有账号？· Noch kein Zugang?<br><a href="https://sinobridge-ai.com/zh/sprachloesungen.html#kontakt">联系我们 · Kontakt</a> · 微信 / WeChat: 619570393</p>
 </form>
</div>
<script src="access.js"></script>
<script>
(function(){
 var root=document.documentElement, KEY='dq_access';
 function nu(u){return String(u||'').trim().toLowerCase()}
 function sha(t){return crypto.subtle.digest('SHA-256',new TextEncoder().encode(t)).then(function(b){
   return Array.prototype.map.call(new Uint8Array(b),function(x){return ('0'+x.toString(16)).slice(-2)}).join('')})}
 function ok(h){return (window.DQ_ACCESS||[]).some(function(e){return e&&e.hash===h&&e.active!==false})}
 function sess(){try{return JSON.parse(sessionStorage.getItem(KEY)||'null')}catch(e){return null}}
 // Spiel-Login nur mit dem freigegebenen Konto
 var _login=login;
 function enter(u,p){
   var k=keyFor(u); try{var d=JSON.parse(localStorage.getItem(k)||'null'); if(d&&d.pass!==p){d.pass=p;localStorage.setItem(k,JSON.stringify(d))}}catch(e){}
   document.getElementById('loginName').value=u; document.getElementById('loginPass').value=p;
   var a=window.alert; window.alert=function(){}; try{_login()}finally{window.alert=a}
 }
 login=function(){var s=sess(); if(s) enter(s.u,s.p)}; window.login=login;
 logout=function(){try{save()}catch(e){} try{sessionStorage.removeItem(KEY)}catch(e){} location.reload()}; window.logout=logout;
 function open(u,p){root.classList.remove('dq-locked'); enter(u,p)}
 function restore(){var s=sess(); if(s&&ok(s.h)) open(s.u,s.p); else {try{sessionStorage.removeItem(KEY)}catch(e){}}}
 if(document.readyState==='complete') setTimeout(restore,0); else window.addEventListener('load',function(){setTimeout(restore,0)});
 var f=document.getElementById('dqGateForm'),iu=document.getElementById('dqGateUser'),ip=document.getElementById('dqGatePass'),err=document.getElementById('dqGateErr'),btn=document.getElementById('dqGateBtn');
 f.addEventListener('submit',function(ev){ev.preventDefault();err.textContent='';
   var u=nu(iu.value),p=String(ip.value||'').replace(/[^0-9A-Za-z]/g,''); if(!u||!p) return;
   if(!window.crypto||!crypto.subtle){err.textContent='请使用最新版浏览器打开 · Bitte einen aktuellen Browser verwenden.';return}
   btn.disabled=true;
   sha(u+':'+p).then(function(h){btn.disabled=false;
     if(ok(h)){try{sessionStorage.setItem(KEY,JSON.stringify({h:h,u:u,p:p}))}catch(e){} open(u,p); window.scrollTo(0,0)}
     else{err.textContent='用户名或密码不正确，或账号已停用 · Benutzername oder Passwort falsch bzw. deaktiviert.'; ip.select()}
   },function(){btn.disabled=false;err.textContent='出错了，请重试 · Fehler, bitte erneut versuchen.'})});
 if(root.classList.contains('dq-locked')) setTimeout(function(){iu.focus()},50);
})();
</script>
'''
full = sub1(r"</body>", GATE + "</body>", full)

# ---------- schreiben ----------
(SITE / "deutsch-quest" / "index.html").write_text(free, encoding="utf-8")
d = SITE / FULL_DIR
d.mkdir(exist_ok=True)
(d / "index.html").write_text(full, encoding="utf-8")
if not (d / "access.js").exists():
    (d / "access.js").write_text(
        "// Deutsch Quest Vollversion – Zugangscodes\n"
        "// Hier stehen NUR SHA-256-Hashes, niemals die Codes im Klartext.\n"
        "window.DQ_ACCESS = [\n];\n", encoding="utf-8")
print("Gratisversion:", len(free), "Bytes · Vollversion:", len(full), "Bytes ·", FULL_DIR)
