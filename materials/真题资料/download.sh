#!/usr/bin/env bash
# 批量抓取 408 统考真题与解析（厦门工学院公开站点）+ 清华 826 真题合集（新威考研）
set -u
ROOT="/c/Users/wzm04/WorkBuddy/2026-11-19-23-06-03/真题资料"
BASE="https://www.xit.edu.cn/_upload/article/files/c1/ce/26986f79493495bbaacba9738587"
OUT="$ROOT/408统考"
mkdir -p "$OUT" "$ROOT/清华826"

cat > "$OUT/.urllist" <<EOF
$BASE/66ce0023-8b4c-4398-8ff0-eb8dcd06f1d3.pdf 408-2009-真题.pdf
$BASE/618b4fe5-ead0-448e-acbf-062f10b213e5.pdf 408-2009-解析.pdf
$BASE/da779a9f-b064-4f39-aea8-3e4b847cde4a.pdf 408-2010-真题.pdf
$BASE/21dc65b0-0cec-42fe-a792-1a214eb38e0d.pdf 408-2010-解析.pdf
$BASE/e6f8fe8e-5bc9-42a6-b59c-70f1665b2496.pdf 408-2011-真题.pdf
$BASE/176ed299-5a6d-435a-bdc1-5c0e53ff7b26.pdf 408-2011-解析.pdf
$BASE/aa16fad1-1b4a-443d-8371-f1ca40cfaf76.pdf 408-2012-真题.pdf
$BASE/0b4d0eaa-ca05-4dd2-a918-436597a366d2.pdf 408-2012-解析.pdf
$BASE/1952f795-2b5d-4d17-8f4c-77cc5a6d6ebb.pdf 408-2013-真题.pdf
$BASE/0356daa4-0d15-45cb-8e95-fe8054f2e8f5.pdf 408-2013-解析.pdf
$BASE/becf4a64-f52d-4e03-bf57-edd1e6d9bb11.pdf 408-2014-真题.pdf
$BASE/ff7be588-bd3a-49aa-a543-2597a1696a93.pdf 408-2014-解析.pdf
$BASE/1da8d963-0e88-469e-89b9-62a34b7219c3.pdf 408-2015-真题.pdf
$BASE/456188ea-8304-4f97-a3e2-8020d6d0c2d8.pdf 408-2015-解析.pdf
$BASE/a62b9584-568c-4139-aaa8-3cba0bfc8f80.pdf 408-2016-真题.pdf
$BASE/48f7876e-c40f-4a30-8d39-779582d064ad.pdf 408-2016-解析.pdf
$BASE/66dcf908-f2cb-4c7b-a74d-8275fa9dd227.pdf 408-2017-真题.pdf
$BASE/a71b5884-650c-455f-ad52-213b14ee08d2.pdf 408-2017-解析.pdf
$BASE/6e797e11-6c0f-4ddd-9327-acc22436beaa.pdf 408-2018-真题.pdf
$BASE/d715b8d5-2a32-4336-93f2-9b1c989e1f12.pdf 408-2018-解析.pdf
$BASE/2613a8c5-0439-4e51-9f13-e664fdcac6c7.pdf 408-2019-真题.pdf
$BASE/fb8fe66c-510f-4777-ad42-09e83fb453ee.pdf 408-2019-解析.pdf
$BASE/300f0704-d7ac-4e84-8970-4b26f5114faa.pdf 408-2020-真题.pdf
$BASE/b52850dc-4e36-4de0-aabf-4090099011b3.pdf 408-2020-解析.pdf
$BASE/0e9fd86a-0d3e-48b9-91a1-485e61cc9cc3.pdf 408-2021-真题.pdf
$BASE/c91803b1-1234-4d8e-a5cb-a00267356e6a.pdf 408-2021-解析.pdf
$BASE/aea64e47-90e0-4cb1-8e12-10eed1a3c5f7.pdf 408-2022-真题.pdf
$BASE/418c776b-257c-4f7e-a7f7-258c0e7b84b6.pdf 408-2022-解析.pdf
$BASE/ac8ae739-b5ab-4d8e-b5cf-441525833872.pdf 408-2023-真题.pdf
$BASE/0c9174d9-ad00-44e1-b19b-eb497d24c89b.pdf 408-2023-解析.pdf
$BASE/6b611f5c-55d9-4612-8ff9-30b028731314.pdf 408-2024-真题.pdf
$BASE/a8cb9e6f-c4a0-4c42-a4b1-b1d78afc8e77.pdf 408-2024-解析.pdf
$BASE/d9fce855-72bd-4e00-9a48-5d4ec5ef6f72.pdf 408-2025-真题.pdf
$BASE/c6287c77-4dc8-499a-a6d1-71cebf9e822a.pdf 408-2025-解析.pdf
EOF

cd "$OUT" && xargs -P 6 -n 2 sh -c 'curl -sSL --retry 2 --connect-timeout 20 -o "$1" "$0" -w "%{http_code} %{size_download} $1\n"' < .urllist

echo "---- 清华 826 真题合集 ----"
curl -sSL --retry 2 -o "$ROOT/清华826/2016-2026年826真题合集-按年份划分.pdf" "https://www.xinweikaoyan.com/usr/uploads/2026/01/3221294276.pdf" -w "%{http_code} %{size_download}\n"
curl -sSL --retry 2 -o "$ROOT/清华826/2016-2026年826真题合集-按知识点划分.pdf" "https://www.xinweikaoyan.com/usr/uploads/2026/01/1053316812.pdf" -w "%{http_code} %{size_download}\n"

echo "---- 公共课：数学一 / 英语一 / 政治 ----"
# 数学一：40 年真题解析 PDF（GitHub TsekaLuk/Kaoyan-Math1-Papers）
git clone --depth 1 https://github.com/TsekaLuk/Kaoyan-Math1-Papers.git "$ROOT/_math1_src" 2>/dev/null
mkdir -p "$ROOT/数学一"
for f in $(find "$ROOT/_math1_src/solutions" -maxdepth 2 -name "*origin.pdf" | grep -E "解析/.*origin\.pdf$" | grep -v 英语一); do
  yr=$(echo "$f" | grep -oE "[0-9]{4}" | head -1)
  cp "$f" "$ROOT/数学一/数学一-${yr}-真题解析.pdf"
done
# 英语一：1998-2026 无水印真题（GitHub Fantasia1999/kaoyanzhenti）
git clone --depth 1 https://github.com/Fantasia1999/kaoyanzhenti.git "$ROOT/_eng_src" 2>/dev/null
mkdir -p "$ROOT/英语一"
cp "$ROOT/_eng_src/公共课/英语真题/英语一/"*.pdf "$ROOT/英语一/"
# 政治：考研之家 PDF 直链 2010-2012/2021-2025
mkdir -p "$ROOT/政治"
declare -A POL_URLS=(
  [2010]="http://download.s21i.co99.net/31202860/0/0/ABUIABA9GAAgyIzxvAYoyv6dhgE.pdf"
  [2011]="http://download.s21i.co99.net/31202860/0/0/ABUIABA9GAAgo4vxvAYos5jHmAI.pdf"
  [2012]="http://download.s21i.co99.net/31202860/0/0/ABUIABA9GAAguonxvAYo7J_aWQ.pdf"
  [2021]="http://download.s21i.co99.net/31202860/0/0/ABUIABA9GAAgjNiNvQYooJrhqwc.pdf"
  [2022]="http://download.s21i.co99.net/31202860/0/0/ABUIABA9GAAg4LqNvQYolIK40QU.pdf"
  [2023]="http://download.s21i.co99.net/31202860/0/0/ABUIABA9GAAg0OyMvQYo6OiH2QQ.pdf"
  [2024]="http://download.s21i.co99.net/31202860/0/0/ABUIABA9GAAgntCMvQYo-fWGwQQ.pdf"
  [2025]="http://download.s21i.co99.net/31202860/0/0/ABUIABA9GAAgit3xvAYotP24-QU.pdf"
)
for yr in "${!POL_URLS[@]}"; do
  curl -sSL --connect-timeout 15 --max-time 40 -A "Mozilla/5.0" -o "$ROOT/政治/政治-${yr}-真题及答案.pdf" "${POL_URLS[$yr]}"
done
# 政治文字版 2021-2024（GitHub TsekaLuk/Kaoyan-Politics-Papers）
git clone --depth 1 https://github.com/TsekaLuk/Kaoyan-Politics-Papers.git "$ROOT/_pol_src" 2>/dev/null
for f in $(find "$ROOT/_pol_src/solutions" -name "politics_*.md"); do
  yr=$(basename "$f" .md | grep -oE "[0-9]{4}")
  cp "$f" "$ROOT/政治/政治-${yr}-真题及答案（文字版）.txt"
done
rm -rf "$ROOT/_math1_src" "$ROOT/_eng_src" "$ROOT/_pol_src"

echo "---- 校验：所有 PDF 文件头 ----"
for d in "408统考" "数学一" "英语一" "政治"; do
  bad=0; ok=0
  for f in "$ROOT/$d"/*.pdf; do
    [ -f "$f" ] || continue
    if [ "$(head -c 4 "$f")" = "%PDF" ]; then ok=$((ok+1)); else bad=$((bad+1)); fi
  done
  echo "$d: $ok 有效, $bad 损坏"
done

echo "---- 汇总 ----"
for d in "408统考" "数学一" "英语一" "政治" "清华826" "清华912-914" "北大801-869"; do
  echo "$d: $(find "$ROOT/$d" -type f | wc -l) 份"
done
