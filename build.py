# -*- coding: utf-8 -*-
"""수호천사 근무일지 QR 페이지 만들기 (파이썬 3.9 기본만 씀).

days.json을 읽어 날마다 <slug>/index.html을 만든다.
<slug>/ 폴더에 media.m4a(목소리) 또는 media.mp4(영상)가 있으면 재생기를, youtube 칸에 주소가 있으면 유튜브를,
아무것도 없으면 '곧 도착' 화면을 넣는다. 주소(slug)는 바뀌지 않으니 QR도 그대로다.
실행: python3 build.py
"""
import html
import json
import pathlib
import re

HERE = pathlib.Path(__file__).parent
CFG = json.loads((HERE / "days.json").read_text(encoding="utf-8"))
WD = "월화수목금토일"

def kdate(s):
    import datetime
    d = datetime.date.fromisoformat(s)
    return f"{d.month}월 {d.day}일({WD[d.weekday()]})"

def yt_id(url):
    m = re.search(r"(?:youtu\.be/|v=|shorts/|embed/)([A-Za-z0-9_-]{6,})", url or "")
    return m.group(1) if m else ""

WING = ('<svg class="wing" viewBox="0 0 120 60" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round">'
        '<path d="M58 44 C44 40 22 34 8 14 C24 22 36 22 46 20 C36 26 30 30 26 34 C38 34 48 36 58 44Z"/>'
        '<path d="M62 44 C76 40 98 34 112 14 C96 22 84 22 74 20 C84 26 90 30 94 34 C82 34 72 36 62 44Z"/>'
        '<circle cx="60" cy="16" r="7"/></g></svg>')

CSS = """
:root{--night:#0d1830;--night2:#16264a;--gold:#e8c27a;--snow:#f4f1ea;--mute:#a9b4cc;--card:rgba(255,255,255,.07)}
*{box-sizing:border-box}
html,body{margin:0;min-height:100%;background:var(--night);color:var(--snow)}
body{font:17px/1.65 "Gowun Dodum",system-ui,-apple-system,sans-serif;background:radial-gradient(120% 80% at 50% 0%,var(--night2),var(--night) 70%);min-height:100svh;overflow-x:hidden}
h1,.no,.big{font-family:"Gowun Batang",serif}
.snow{position:fixed;inset:0;pointer-events:none;overflow:hidden}
.snow i{position:absolute;top:-10px;width:6px;height:6px;border-radius:50%;background:#fff;opacity:.55;animation:fall linear infinite}
@keyframes fall{to{transform:translate3d(var(--dx,20px),105svh,0)}}
@media (prefers-reduced-motion:reduce){.snow{display:none}}
main{position:relative;max-width:460px;margin:0 auto;padding:44px 22px 56px;text-align:center}
.wing{width:96px;color:var(--gold);display:block;margin:0 auto 10px}
.series{font-size:14px;letter-spacing:.18em;color:var(--gold)}
.no{font-size:20px;margin-top:4px;color:var(--mute)}
h1{font-size:clamp(28px,8vw,36px);line-height:1.25;margin:6px 0 12px;text-wrap:balance}
.date{font-size:14px;color:var(--mute)}
.line{margin:18px 0 26px;color:#dfe5f2}
.box{background:var(--card);border:1px solid rgba(232,194,122,.35);border-radius:18px;padding:22px 18px}
.play{appearance:none;border:0;width:96px;height:96px;border-radius:50%;background:var(--gold);color:var(--night);font-size:34px;cursor:pointer;box-shadow:0 0 0 8px rgba(232,194,122,.15)}
.play:focus-visible{outline:3px solid #fff;outline-offset:4px}
audio,video,iframe{width:100%;margin-top:16px;border-radius:12px;border:0}
video,iframe{aspect-ratio:9/16;max-height:72svh;background:#000}
iframe.wide{aspect-ratio:16/9}
.big{font-size:22px;margin:4px 0 6px}
.mute{color:var(--mute);font-size:15px}
.mission{margin-top:26px;font-size:15px;color:var(--mute)}
.mission b{display:block;color:var(--gold);font-weight:400;letter-spacing:.12em;font-size:13px;margin-bottom:2px}
.past{margin-top:34px;font-size:14px;color:var(--mute)}
.past a{color:var(--snow);text-decoration:none;border-bottom:1px dotted var(--mute)}
.past ul{list-style:none;padding:0;margin:8px 0 0}
.past li{margin:6px 0}
footer{margin-top:40px;font-size:12px;color:#6f7b96}
"""

SNOW_JS = """
(function(){var s=document.querySelector('.snow');if(!s)return;for(var i=0;i<28;i++){var e=document.createElement('i');
var z=Math.random();e.style.left=(Math.random()*100)+'%';e.style.width=e.style.height=(2+z*5)+'px';e.style.opacity=.25+z*.5;
e.style.animationDuration=(7+Math.random()*9)+'s';e.style.animationDelay=(-Math.random()*16)+'s';e.style.setProperty('--dx',(Math.random()*60-30)+'px');s.appendChild(e);}})();
"""

GATE_JS = """
(function(){
  var open=document.body.getAttribute('data-open');
  var q=new URLSearchParams(location.search);
  var today=new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Seoul',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date());
  var early=today<open && !q.has('p');
  document.getElementById('early').hidden=!early;
  document.getElementById('content').hidden=early;
  if(early){
    var a=new Date(today+'T00:00:00Z'),b=new Date(open+'T00:00:00Z');
    var n=Math.round((b-a)/86400000);
    document.getElementById('left').textContent=n;
  }
  var btn=document.getElementById('play'),m=document.getElementById('media');
  if(btn&&m){btn.addEventListener('click',function(){if(m.paused){m.play();}else{m.pause();}});
    m.addEventListener('play',function(){btn.textContent='❚❚';btn.setAttribute('aria-label','잠깐 멈추기');});
    m.addEventListener('pause',function(){btn.textContent='▶';btn.setAttribute('aria-label','듣기');});}
})();
"""

HEAD = """<!DOCTYPE html>
<html lang="ko"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex, nofollow, noarchive, nosnippet, noimageindex">
<meta name="referrer" content="no-referrer">
<meta name="theme-color" content="#0d1830">
<title>{title}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Gowun+Batang&family=Gowun+Dodum&display=swap" rel="stylesheet">
<style>{css}</style>
</head>"""


def media_block(day, folder):
    yid = yt_id(day.get("youtube", ""))
    if yid:
        wide = "" if "shorts" in day.get("youtube", "") else "wide"
        return (f'<iframe class="{wide}" src="https://www.youtube-nocookie.com/embed/{yid}?rel=0&playsinline=1" '
                'title="보고 영상" allow="autoplay; encrypted-media; picture-in-picture" allowfullscreen></iframe>'), True
    for name, kind in (("media.mp4", "video"), ("media.m4a", "audio"), ("media.mp3", "audio")):
        p = folder / name
        if p.exists():
            v = int(p.stat().st_mtime)  # 파일을 바꾸면 폰이 옛 것을 쓰지 않게
            if kind == "video":
                return (f'<video id="media" src="{name}?v={v}" controls playsinline preload="metadata"></video>'), True
            return ('<button class="play" id="play" aria-label="듣기">▶</button>'
                    f'<audio id="media" src="{name}?v={v}" controls preload="metadata"></audio>'), True
    return ('<p class="big">천사 우편이 오는 중이야</p>'
            '<p class="mute">아직 도착하지 않았어. 조금 이따가 같은 QR을 다시 찍어 줘.</p>'), False


def build():
    days = CFG["days"]
    status = []
    for i, d in enumerate(days):
        folder = HERE / d["slug"]
        folder.mkdir(exist_ok=True)
        block, ready = media_block(d, folder)
        past = [x for x in days[:i]]
        past_html = ""
        if past:
            items = "".join(f'<li data-open="{x["date"]}"><a href="../{x["slug"]}/">{html.escape(x["no"])} · {html.escape(x["title"])}</a></li>' for x in past)
            past_html = f'<nav class="past" aria-label="지난 보고">지난 보고 다시 듣기<ul>{items}</ul></nav>'
        body = f"""
<body data-open="{d['date']}">
<div class="snow" aria-hidden="true"></div>
<main>
  {WING}
  <div class="series">{html.escape(CFG['series'])}</div>
  <div class="no">{html.escape(d['no'])}</div>
  <h1>{html.escape(d['title'])}</h1>
  <div class="date">{kdate(d['date'])} · {d['box']}번 칸</div>
  <section id="early" hidden>
    <p class="line">이 보고는 아직 봉인돼 있어.</p>
    <div class="box"><p class="big"><span id="left">?</span>밤 남았어</p>
    <p class="mute">{kdate(d['date'])}에 같은 QR을 다시 찍어 줘.</p></div>
  </section>
  <section id="content">
    <p class="line">{html.escape(d['line'])}</p>
    <div class="box">{block}</div>
    <p class="mission"><b>오늘의 미션</b>{html.escape(d['mission'])}</p>
    {past_html}
  </section>
  <footer>from. 너의 수호천사</footer>
</main>
<script>{SNOW_JS}{GATE_JS}</script>
</body></html>"""
        (folder / "index.html").write_text(HEAD.format(title=f"{CFG['series']} {d['no']}", css=CSS) + body, encoding="utf-8")
        status.append((d["box"], d["date"], d["no"], "준비됨" if ready else "곧 도착", CFG["base_url"] + d["slug"] + "/"))
    # 겉 주소는 아무것도 보이지 않게
    blank = HEAD.format(title="❄", css=CSS) + '<body><main><p class="mute">❄</p></main></body></html>'
    (HERE / "index.html").write_text(blank, encoding="utf-8")
    (HERE / "404.html").write_text(blank, encoding="utf-8")
    (HERE / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")
    (HERE / ".nojekyll").write_text("", encoding="utf-8")
    for s in status:
        print(f"{s[0]:>2}번 칸 {s[1]} {s[2]:<5} {s[3]:<5} {s[4]}")


if __name__ == "__main__":
    build()
