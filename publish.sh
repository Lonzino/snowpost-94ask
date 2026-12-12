#!/bin/zsh
# 수호천사의 목소리: 녹음·영상을 그날 페이지에 넣고 올린다. 주소와 QR은 그대로다.
# 쓰는 법:
#   ./publish.sh <칸번호> <파일 경로>        예) ./publish.sh 10 ~/Downloads/녹음.m4a   (목소리: m4a·mp3·wav·aac / 영상: mov·mp4)
#   ./publish.sh <칸번호> <유튜브 주소>      예) ./publish.sh 24 https://youtu.be/abcd   (유튜브 '일부 공개'로 올린 경우)
#   ./publish.sh <칸번호> clear              (넣은 것을 빼고 '곧 도착'으로 되돌림)
#   ./publish.sh check                       (모든 주소가 열리는지 확인만)
set -e
cd "$(dirname "$0")"
FF="$(command -v ffmpeg || echo "$HOME/.local/bin/ffmpeg")"
PY=/usr/bin/python3

check() {
  "$PY" - <<'EOF'
import json, urllib.request, time
cfg = json.load(open("days.json", encoding="utf-8"))
for d in cfg["days"]:
    url = cfg["base_url"] + d["slug"] + "/"
    try:
        code = urllib.request.urlopen(url, timeout=15).status
    except Exception as e:
        code = getattr(e, "code", str(e))
    print(f'{d["box"]:>2}번 칸 {d["date"]} {code} {url}')
EOF
}

if [[ "$1" == "check" ]]; then check; exit 0; fi
BOX="$1"; SRC="$2"
[[ -z "$BOX" || -z "$SRC" ]] && { sed -n '2,8p' "$0"; exit 1; }
SLUG=$("$PY" -c "import json,sys;d=[x for x in json.load(open('days.json'))['days'] if str(x['box'])=='$BOX'];print(d[0]['slug'] if d else '')")
[[ -z "$SLUG" ]] && { echo "칸 $BOX 은 QR 날이 아니야 (days.json에 없음)"; exit 1; }

setyt() { "$PY" - "$BOX" "$1" <<'EOF'
import json, sys
box, url = sys.argv[1], sys.argv[2]
cfg = json.load(open("days.json", encoding="utf-8"))
for d in cfg["days"]:
    if str(d["box"]) == box: d["youtube"] = url
json.dump(cfg, open("days.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
EOF
}

if [[ "$SRC" == clear ]]; then
  git rm -q --cached "$SLUG"/media.* 2>/dev/null || true
  mkdir -p "$HOME/.Trash/snowpost-빼낸-것" && mv "$SLUG"/media.* "$HOME/.Trash/snowpost-빼낸-것/" 2>/dev/null || true
  setyt ""
elif [[ "$SRC" == http* ]]; then
  setyt "$SRC"
else
  [[ -f "$SRC" ]] || { echo "파일이 없어: $SRC"; exit 1; }
  mkdir -p "$HOME/.Trash/snowpost-빼낸-것" && mv "$SLUG"/media.* "$HOME/.Trash/snowpost-빼낸-것/" 2>/dev/null || true
  setyt ""
  case "${SRC:l}" in
    *.mov|*.mp4|*.m4v)
      # 세로 720p, 폰에서 바로 재생되게(H.264 + faststart), 100MB 아래로
      "$FF" -hide_banner -loglevel error -y -i "$SRC" -vf "scale='if(gt(iw,ih),1280,720)':-2" -c:v libx264 -preset medium -crf 26 \
        -c:a aac -b:a 128k -movflags +faststart "$SLUG/media.mp4" ;;
    *)
      "$FF" -hide_banner -loglevel error -y -i "$SRC" -vn -c:a aac -b:a 128k -movflags +faststart "$SLUG/media.m4a" ;;
  esac
  ls -lh "$SLUG"/media.* | awk '{print "넣음:", $5, $NF}'
fi

"$PY" build.py
git add -A
git commit -qm "칸 $BOX 바꿈" || true
git push -q
echo "올림. 1~2분 뒤 열려. 확인: ./publish.sh check"
