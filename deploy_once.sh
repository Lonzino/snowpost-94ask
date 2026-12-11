#!/bin/zsh
# 아침에 한 번만: 공개 저장소 Lonzino/snowpost-94ask 를 만들고 GitHub Pages(무료)를 켠다. 주소 = https://lonzino.github.io/snowpost-94ask/
set -e; cd "$(dirname "$0")"
gh repo create Lonzino/snowpost-94ask --public --source . --push
gh api -X POST repos/Lonzino/snowpost-94ask/pages -f 'source[branch]=main' -f 'source[path]=/' --jq .html_url
echo "1~2분 기다린 뒤: ./publish.sh check  (여섯 줄 모두 200이면 끝)"
