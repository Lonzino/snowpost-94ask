# 수호천사의 목소리 QR 페이지

**그날(한국 시간)이 되기 전에는 사이트에 녹음·영상이 아예 없다.** 녹음은 잠가서(암호화) `vault/`에 두고, GitHub Actions가 매일 한국 00:04·00:34·06:04에 사이트를 다시 만들며 그날이 된 칸만 풀어서 올린다. 푼 파일은 저장소에 올라가지 않는다.

1. 녹음(또는 영상)을 폰에서 맥으로 옮긴다(에어드롭 → ~/Downloads).
2. 이 폴더에서(`cd ~/rang/notes/life/advent/v02_20261212/qr-site`): `./publish.sh 10 ~/Downloads/녹음.m4a` (10 = 칸 번호, 영상이면 .mov, 유튜브 일부 공개면 주소)
3. 미리 듣기는 내 맥에서만: `./publish.sh preview 10`. 올라갔는지는 `./publish.sh check` (날짜 전이면 '봉인'이 정상).

- 열쇠 = `~/.config/snowpost/key` (GitHub 비밀 VAULT_KEY와 같은 값). **잃어버리면 잠근 파일을 못 푼다.** 맥을 바꾸면 이 파일을 옮길 것.
- 주소와 QR은 바뀌지 않는다(days.json의 slug). 같은 칸에 다시 넣으면 덮어써진다.
- 날이 지난 칸은 공개 주소에 열린 채로 있다. 얼굴 영상은 유튜브 '일부 공개' 주소로 넣는 것을 기본으로.
- 사이트는 Actions가 만든다(`.github/workflows/pages.yml`). 급하면 `gh workflow run pages`로 바로 다시 만든다.
- 검색 막기는 각 페이지의 meta noindex가 한다(robots.txt는 보조).
