# -*- coding: utf-8 -*-
"""수호천사의 목소리 QR 페이지 만들기 (파이썬 3.9 기본 + openssl).

days.json을 읽어 날마다 <out>/<slug>/index.html을 만든다.
- 녹음·영상·유튜브 주소는 vault/ 안에 잠가(암호화) 둔다: vault/<slug>.m4a.enc · .mp4.enc · .yt.enc
- 그날(한국 시간)이 된 칸만 풀어서 재생기를 넣는다. 아직 안 된 칸은 '봉인' 화면만 만들고 파일은 아예 넣지 않는다.
- 사이트는 GitHub Actions가 매일 자정 지나 다시 만든다(.github/workflows/pages.yml). 푼 파일은 저장소에 올라가지 않는다.
실행:
  python3 build.py --out _site --key ~/.config/snowpost/key            (오늘 날짜 기준)
  python3 build.py --out /tmp/x --key ... --today 2099-12-31          (미리 보기: 전부 열림)
"""
import argparse
import datetime
import html
import json
import pathlib
import re
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).parent
CFG = json.loads((HERE / "days.json").read_text(encoding="utf-8"))
VAULT = HERE / "vault"
KST = datetime.timezone(datetime.timedelta(hours=9))
WD = "월화수목금토일"
SELFTEST = "snowpost-ok"
MEDIA_EXT = (("mp4", "video"), ("m4a", "audio"), ("mp3", "audio"))


def kdate(s):
    d = datetime.date.fromisoformat(s)
    return f"{d.month}월 {d.day}일({WD[d.weekday()]})"


def yt_id(url):
    m = re.search(r"(?:youtu\.be/|v=|shorts/|embed/)([A-Za-z0-9_-]{6,})", url or "")
    return m.group(1) if m else ""


def openssl(args, data=None, key=None):
    cmd = ["openssl", "enc", "-aes-256-cbc", "-pbkdf2", "-iter", "200000", "-md", "sha256", "-salt"] + args
    if key:
        cmd += ["-pass", f"file:{key}"]
    return subprocess.run(cmd, input=data, capture_output=True, check=True).stdout


def decrypt_file(src, dst, key):
    openssl(["-d", "-in", str(src), "-out", str(dst)], key=key)


def decrypt_text(src, key):
    return openssl(["-d", "-in", str(src)], key=key).decode("utf-8").strip()


WING = ('<svg class="wing" viewBox="0 0 120 70" aria-hidden="true">'
        '<ellipse cx="60" cy="14" rx="26" ry="7" fill="none" stroke="currentColor" stroke-width="3"/>'
        '<path d="M60 26 L64.5 41 L80 45 L64.5 49 L60 64 L55.5 49 L40 45 L55.5 41 Z" fill="currentColor"/></svg>')

CSS = """
:root{--night:#0d1830;--night2:#16264a;--gold:#e8c27a;--snow:#f4f1ea;--mute:#a9b4cc;--card:rgba(255,255,255,.07)}
*{box-sizing:border-box}
html,body{margin:0;min-height:100%;background:var(--night);color:var(--snow)}
body{word-break:keep-all;overflow-wrap:anywhere;font:17px/1.65 "Gowun Dodum",system-ui,-apple-system,sans-serif;background:radial-gradient(120% 80% at 50% 0%,var(--night2),var(--night) 70%);min-height:100svh;overflow-x:hidden}
h1,.no,.big{font-family:"Gowun Batang",serif}
.snow{position:fixed;inset:0;pointer-events:none;overflow:hidden;z-index:0}
.snow i{position:absolute;top:-10px;width:6px;height:6px;border-radius:50%;background:#fff;opacity:.55;animation:fall linear infinite}
@keyframes fall{to{transform:translate3d(var(--dx,20px),105svh,0)}}
@media (prefers-reduced-motion:reduce){.snow{display:none}}
main{position:relative;z-index:1;max-width:460px;margin:0 auto;padding:44px 22px 56px;text-align:center}
.wing{width:84px;color:var(--gold);display:block;margin:0 auto 10px}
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

# 봉인 화면: 남은 밤 수만 보여 준다(보여 주기용). 날이 됐는데 아직 봉인이면 사이트가 새로 만들어지는 중이라 잠시 뒤 다시 불러온다.
SEALED_JS = """
(function(){
  var open=document.body.getAttribute('data-open');
  var today=new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Seoul',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date());
  var n=Math.round((new Date(open+'T00:00:00Z')-new Date(today+'T00:00:00Z'))/86400000);
  if(n>0){document.getElementById('left').textContent=n+'밤 남았어';}
  else{document.getElementById('left').textContent='곧 열려';
    document.getElementById('hint').textContent='천사가 봉인을 푸는 중이야. 조금 이따 같은 QR을 다시 찍어 줘.';
    setTimeout(function(){location.replace(location.pathname+'?t='+Date.now());},120000);}
})();
"""

PLAY_JS = """
(function(){var btn=document.getElementById('play'),m=document.getElementById('media');
  if(btn&&m){btn.addEventListener('click',function(){if(m.paused){m.play();}else{m.pause();}});
    m.addEventListener('play',function(){btn.textContent='❚❚';btn.setAttribute('aria-label','잠깐 멈추기');});
    m.addEventListener('pause',function(){btn.textContent='▶';btn.setAttribute('aria-label','듣기');});}})();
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


def unlock_media(day, outdir, key):
    """그날이 된 칸의 잠긴 파일을 풀어 outdir에 넣고 재생기 html을 돌려준다."""
    slug = day["slug"]
    yt = VAULT / f"{slug}.yt.enc"
    url = decrypt_text(yt, key) if yt.exists() else ""
    yid = yt_id(url)
    if yid:
        wide = "" if "shorts" in url else "wide"
        return (f'<iframe class="{wide}" src="https://www.youtube-nocookie.com/embed/{yid}?rel=0&playsinline=1" '
                'title="천사 영상" allow="autoplay; encrypted-media; picture-in-picture" allowfullscreen></iframe>'), True
    for ext, kind in MEDIA_EXT:
        src = VAULT / f"{slug}.{ext}.enc"
        if src.exists():
            name = f"media.{ext}"
            decrypt_file(src, outdir / name, key)
            v = src.stat().st_size  # 파일을 바꾸면 폰이 옛 것을 쓰지 않게
            if kind == "video":
                return f'<video id="media" src="{name}?v={v}" controls playsinline preload="metadata"></video>', True
            return ('<button class="play" id="play" aria-label="듣기">▶</button>'
                    f'<audio id="media" src="{name}?v={v}" controls preload="metadata"></audio>'), True
    return ('<p class="big">천사 우편이 오는 중이야</p>'
            '<p class="mute">아직 도착하지 않았어. 조금 이따가 같은 QR을 다시 찍어 줘.</p>'), False


def page_top(d):
    return f"""
<div class="snow" aria-hidden="true"></div>
<main>
  {WING}
  <div class="series">{html.escape(CFG['series'])}</div>
  <div class="no">{html.escape(d['no'])}</div>
  <h1>{html.escape(d['title'])}</h1>
  <div class="date">{kdate(d['date'])} · {d['box']}번 칸</div>"""


def build(out, key, today):
    days = CFG["days"]
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    if key:
        got = decrypt_text(VAULT / "_selftest.enc", key)
        if got != SELFTEST:
            sys.exit("열쇠가 맞지 않아 (vault/_selftest.enc)")
    status = []
    for i, d in enumerate(days):
        folder = out / d["slug"]
        folder.mkdir()
        is_open = d["date"] <= today
        title = f"{CFG['series']} {d['no']}"
        if is_open:
            if not key:
                sys.exit("열린 칸을 풀 열쇠가 없어 (--key)")
            block, ready = unlock_media(d, folder, key)
            past = [x for x in days[:i] if x["date"] <= today]
            past_html = ""
            if past:
                items = "".join(f'<li><a href="../{x["slug"]}/">{html.escape(x["no"])} · {html.escape(x["title"])}</a></li>' for x in past)
                past_html = f'<nav class="past" aria-label="지난 목소리">지난 목소리 다시 듣기<ul>{items}</ul></nav>'
            body = f"""<body>{page_top(d)}
  <p class="line">{html.escape(d['line'])}</p>
  <div class="box">{block}</div>
  <p class="mission"><b>들은 다음에</b>{html.escape(d['mission'])}</p>
  {past_html}
  <footer>from. 너의 수호천사</footer>
</main>
<script>{SNOW_JS}{PLAY_JS}</script>
</body></html>"""
            state = "열림·준비됨" if ready else "열림·곧 도착"
        else:
            body = f"""<body data-open="{d['date']}">{page_top(d)}
  <p class="line">이 목소리는 아직 봉인돼 있어.</p>
  <div class="box"><p class="big" id="left">봉인</p>
  <p class="mute" id="hint">{kdate(d['date'])}에 같은 QR을 다시 찍어 줘.</p></div>
  <footer>from. 너의 수호천사</footer>
</main>
<script>{SNOW_JS}{SEALED_JS}</script>
</body></html>"""
            locked = [p.name for p in VAULT.glob(d["slug"] + ".*")]
            state = "봉인" + ("(파일 있음)" if locked else "")
        (folder / "index.html").write_text(HEAD.format(title=title, css=CSS) + body, encoding="utf-8")
        status.append((d["box"], d["date"], d["no"], state, CFG["base_url"] + d["slug"] + "/"))
    blank = HEAD.format(title="❄", css=CSS) + '<body><main><p class="mute">❄</p></main></body></html>'
    (out / "index.html").write_text(blank, encoding="utf-8")
    (out / "404.html").write_text(blank, encoding="utf-8")
    (out / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")
    (out / ".nojekyll").write_text("", encoding="utf-8")
    print(f"기준 날짜 {today} (한국 시간)")
    for s in status:
        print(f"{s[0]:>2}번 칸 {s[1]} {s[2]:<6} {s[3]:<10} {s[4]}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(HERE / "_site"))
    ap.add_argument("--key", default="")
    ap.add_argument("--today", default=datetime.datetime.now(KST).date().isoformat())
    a = ap.parse_args()
    build(pathlib.Path(a.out), a.key, a.today)
