#!/bin/zsh
# 수호천사의 목소리: 녹음·영상을 잠가서(암호화) 올린다. 그날(한국 시간)이 되기 전에는 사이트에 파일이 아예 없다.
# 쓰는 법:
#   ./publish.sh <칸번호> <파일 경로>        예) ./publish.sh 10 ~/Downloads/녹음.m4a   (목소리: m4a·mp3·wav·aac / 영상: mov·mp4)
#   ./publish.sh <칸번호> <유튜브 주소>      예) ./publish.sh 24 https://youtu.be/abcd   (유튜브 '일부 공개'로 올린 경우)
#   ./publish.sh <칸번호> clear              (넣은 것을 빼고 '곧 도착'으로 되돌림)
#   ./publish.sh preview [칸번호]             (내 맥에서만 미리 보기 — 날짜 상관없이 전부 열어 봄)
#   ./publish.sh check                       (모든 주소가 열리는지 확인만)
set -e
cd "$(dirname "$0")"
FF="$(command -v ffmpeg || echo "$HOME/.local/bin/ffmpeg")"
PY=/usr/bin/python3
KEY="$HOME/.config/snowpost/key"
ENC=(openssl enc -aes-256-cbc -pbkdf2 -iter 200000 -md sha256 -salt -pass "file:$KEY")
[[ -f "$KEY" ]] || { echo "열쇠가 없어: $KEY"; exit 1; }

check() {
  "$PY" - <<'EOF'
import json, urllib.request
cfg = json.load(open("days.json", encoding="utf-8"))
for d in cfg["days"]:
    url = cfg["base_url"] + d["slug"] + "/"
    try:
        body = urllib.request.urlopen(url, timeout=15).read().decode("utf-8")
        state = "봉인" if "아직 봉인돼 있어" in body else ("준비됨" if ("<audio" in body or "<video" in body or "<iframe" in body) else "열림·곧 도착")
        code = 200
    except Exception as e:
        code, state = getattr(e, "code", str(e)), ""
    print(f'{d["box"]:>2}번 칸 {d["date"]} {code} {state:<8} {url}')
EOF
}

slug_of() { "$PY" -c "import json;d=[x for x in json.load(open('days.json'))['days'] if str(x['box'])=='$1'];print(d[0]['slug'] if d else '')"; }

if [[ "$1" == "check" ]]; then check; exit 0; fi
if [[ "$1" == "preview" ]]; then
  OUT="${TMPDIR:-/tmp}/snowpost-preview"
  "$PY" build.py --out "$OUT" --key "$KEY" --today 2099-12-31 >/dev/null
  S=$( [[ -n "$2" ]] && slug_of "$2" || echo "" )
  open "$OUT/${S:+$S/}index.html"; echo "미리 보기: $OUT"; exit 0
fi

BOX="$1"; SRC="$2"
[[ -z "$BOX" || -z "$SRC" ]] && { sed -n '2,9p' "$0"; exit 1; }
SLUG=$(slug_of "$BOX")
[[ -z "$SLUG" ]] && { echo "칸 $BOX 은 QR 날이 아니야 (days.json에 없음)"; exit 1; }

git rm -q --cached --ignore-unmatch "vault/$SLUG".* >/dev/null
rm -f "vault/$SLUG".*
if [[ "$SRC" == clear ]]; then
  echo "칸 $BOX 비움"
elif [[ "$SRC" == http* ]]; then
  printf '%s' "$SRC" | "${ENC[@]}" -out "vault/$SLUG.yt.enc"
  echo "잠금: 유튜브 주소 → vault/$SLUG.yt.enc"
else
  [[ -f "$SRC" ]] || { echo "파일이 없어: $SRC"; exit 1; }
  TMP=$(mktemp -d)
  case "${SRC:l}" in
    *.mov|*.mp4|*.m4v)
      # 세로 720p, 폰에서 바로 재생되게(H.264 + faststart), 100MB 아래로
      "$FF" -hide_banner -loglevel error -y -i "$SRC" -vf "scale='if(gt(iw,ih),1280,720)':-2" -c:v libx264 -preset medium -crf 26 \
        -c:a aac -b:a 128k -movflags +faststart "$TMP/media.mp4"; EXT=mp4 ;;
    *)
      "$FF" -hide_banner -loglevel error -y -i "$SRC" -vn -c:a aac -b:a 128k -movflags +faststart "$TMP/media.m4a"; EXT=m4a ;;
  esac
  "${ENC[@]}" -in "$TMP/media.$EXT" -out "vault/$SLUG.$EXT.enc"
  rm -rf "$TMP"
  ls -lh "vault/$SLUG.$EXT.enc" | awk '{print "잠금:", $5, $NF}'
fi

"$PY" build.py --out "${TMPDIR:-/tmp}/snowpost-check" --key "$KEY" | grep "^ *$BOX번"
git add -A
git commit -qm "칸 $BOX 바꿈" || true
git push -q
echo "올림. 그날(한국 시간 자정 지나 몇 분 뒤)부터 열려. 확인: ./publish.sh check · 미리 듣기: ./publish.sh preview $BOX"
