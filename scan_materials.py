#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json
import re
from pathlib import Path
from urllib.parse import quote

BASE_DIR = Path("/Users/wzm/.gemini/antigravity/scratch/kaoyan-ai-guide")
MATERIALS_ROOT = BASE_DIR / "materials" / "真题资料"
BUILD_PY = BASE_DIR / "build.py"

def fmt_size(size_bytes: int) -> str:
    if size_bytes >= 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.1f} MB"
    return f"{max(1, round(size_bytes / 1024))} KB"

def rel_href(p: Path) -> str:
    rel = p.relative_to(BASE_DIR).as_posix()
    return "./" + "/".join(quote(part) for part in rel.split("/"))

def extract_year(name: str) -> int:
    m = re.findall(r'(19[89]\d|20[0-3]\d)', name)
    return int(m[-1]) if m else 0

def scan_materials():
    sections = []

    # 1. 408 统考（按年份配对真题与解析）
    d408 = MATERIALS_ROOT / "408统考"
    if d408.exists():
        by_year = {}
        for f in sorted(d408.glob("*.pdf")):
            y = extract_year(f.name)
            entry = by_year.setdefault(y, {"year": y, "title": f"{y} 年 408 计算机学科专业基础", "files": []})
            role = "解析" if "解析" in f.name else "真题"
            entry["files"].append({
                "role": role,
                "name": f.name,
                "size": fmt_size(f.stat().st_size),
                "href": rel_href(f),
                "ext": "pdf"
            })
        pairs = []
        for y in sorted(by_year.keys(), reverse=True):
            # 确保真题在前、解析在后
            by_year[y]["files"].sort(key=lambda x: 0 if x["role"] == "真题" else 1)
            pairs.append(by_year[y])
        sections.append({
            "id": "cs408",
            "cat": "408统考",
            "title": "408 计算机学科专业基础历年真题与解析（2009–2025 全套）",
            "badge": f"已就绪 · {sum(len(x['files']) for x in pairs)} 份 PDF",
            "targetScore": "330档 95+ ｜ 350档 105+ ｜ 370档 115+ ｜ 390档 122+ ｜ 冲刺 128+（满分 150）",
            "targetTip": "结构：数据结构45 + 计组45 + 操作系统35 + 计网25。真题一轮约 85–95 分，强化二轮冲 110+，近 6 年套卷限时模考稳定 120+ 即可在清北华五具备强竞争力。",
            "desc": "2027年起清北、上交、复旦、浙大、中科大主力专业全面统考 408。已按年份自动配对「原卷真题」与「逐题解析」，点击即可在线预览或下载。",
            "recommended": [
                "王道考研《数据结构 / 计算机组成原理 / 操作系统 / 计算机网络》四本单科复习指导",
                "刷题建议：2009–2018 按章节分类刷透，2019–2025 留到 10 月后严格 3 小时限时套卷模考"
            ],
            "mode": "paired",
            "items": pairs
        })

    # 2. 数学一
    dmath = MATERIALS_ROOT / "数学一"
    if dmath.exists():
        files = sorted([f for f in dmath.iterdir() if f.is_file() and not f.name.startswith(".")],
                       key=lambda f: (extract_year(f.name), f.name), reverse=True)
        sections.append({
            "id": "math1",
            "cat": "数学一",
            "title": "考研数学一历年真题解析（1987–2024 全套）",
            "badge": f"已就绪 · {len(files)} 份 PDF",
            "targetScore": "330档 105+ ｜ 350档 115+ ｜ 370档 122+ ｜ 390档 130+ ｜ 冲刺 138+（满分 150）",
            "targetTip": "数学是拉开 30–50 分差距的最大分水岭！北大软微 2026 录取者中数学一 131–150 分占近八成；上交/浙大拟录均分普遍 125–135+。选填基本全对、大题只失 1–2 处计算是稳录基准。",
            "desc": "清北、上交、浙大、中科大计算机学院主流必考数学一。收录 1987 至 2024 共 38 年完整真题与解析，按最新年份倒序排列。",
            "recommended": [
                "基础强化：张宇《基础30讲/强化36讲》或武忠祥高数 + 李永乐线代 + 余丙森/方浩概率论",
                "刷题节奏：重点精刷近 20 年（2005–2024）真题，早年真题可作高数/线代专项补充"
            ],
            "mode": "list",
            "items": [{
                "year": extract_year(f.name),
                "name": f.name,
                "size": fmt_size(f.stat().st_size),
                "href": rel_href(f),
                "ext": f.suffix.lstrip(".").lower()
            } for f in files]
        })

    # 3. 英语一
    deng = MATERIALS_ROOT / "英语一"
    if deng.exists():
        files = sorted([f for f in deng.iterdir() if f.is_file() and not f.name.startswith(".")],
                       key=lambda f: (1 if "书签" in f.name else 0, extract_year(f.name), f.name), reverse=True)
        sections.append({
            "id": "eng1",
            "cat": "英语一",
            "title": "考研英语一历年真题与带书签合集（1998–2026）",
            "badge": f"已就绪 · {len(files)} 份 PDF",
            "targetScore": "330档 68+ ｜ 350档 70+ ｜ 370档 73+ ｜ 390档 76+ ｜ 冲刺 82+（满分 100）",
            "targetTip": "阅读 4 篇（40分）争取错 3–4 题以内，新题型+翻译+大小作文稳拿分。北大软微录取者约 75% 集中在 72–86 分，英语考到 78+ 相当于给数学/408 赚出 10 分安全垫。",
            "desc": "覆盖 1998 至最新 2026 年英语一单年真题，外加「10–22 带书签合集」与「98–09 通用带书签合集」，方便 iPad/电脑直接跳转阅读。",
            "recommended": [
                "核心策略：精翻 2010–2026 年阅读理解真题，吃透长难句与命题干扰项逻辑",
                "单科红线：清北华五复试英语单科线多为 50–55 分，目标 75+ 建立总分优势"
            ],
            "mode": "list",
            "items": [{
                "year": extract_year(f.name),
                "name": f.name,
                "size": fmt_size(f.stat().st_size),
                "href": rel_href(f),
                "ext": f.suffix.lstrip(".").lower(),
                "highlight": "书签" in f.name
            } for f in files]
        })

    # 4. 政治
    dpol = MATERIALS_ROOT / "政治"
    if dpol.exists():
        files = sorted([f for f in dpol.iterdir() if f.is_file() and not f.name.startswith(".")],
                       key=lambda f: (extract_year(f.name), f.name), reverse=True)
        sections.append({
            "id": "politics",
            "cat": "政治",
            "title": "思想政治理论历年真题及答案（2010–2025）",
            "badge": f"已就绪 · {len(files)} 份文件",
            "targetScore": "330档 62+ ｜ 350档 64+ ｜ 370档 65+ ｜ 390档 68+ ｜ 冲刺 72+（满分 100）",
            "targetTip": "政治拉分空间有限（约 75% 上岸考生集中在 60–69 分），切忌前期投入过多时间。9 月启动、选择题（50分）冲 35–40 分、考前背熟肖四主观题稳拿 32–35 分即可。",
            "desc": "含 2010–2025 历年真题及答案 PDF 与部分纯文字版 TXT，暑期后重点刷选择题并配合肖八/肖四冲刺。",
            "recommended": [
                "推荐组合：肖秀荣《精讲精练》+《1000题》+ 肖八选择题 + 肖四主观题全背"
            ],
            "mode": "list",
            "items": [{
                "year": extract_year(f.name),
                "name": f.name,
                "size": fmt_size(f.stat().st_size),
                "href": rel_href(f),
                "ext": f.suffix.lstrip(".").lower()
            } for f in files]
        })

    # 5. 清北历年自命题（清华 826 / 912 / 914 + 北大 801–911）
    self_files = []
    for sub, tag in [("清华826", "清华826"), ("清华912-914", "清华912/914"), ("北大801-869", "北大自命题")]:
        dsub = MATERIALS_ROOT / sub
        if dsub.exists():
            for f in sorted(dsub.iterdir(), key=lambda x: (extract_year(x.name), x.name), reverse=True):
                if f.is_file() and not f.name.startswith("."):
                    self_files.append({
                        "year": extract_year(f.name),
                        "name": f.name,
                        "tag": tag,
                        "size": fmt_size(f.stat().st_size),
                        "href": rel_href(f),
                        "ext": f.suffix.lstrip(".").lower(),
                        "highlight": "合集" in f.name
                    })
    if self_files:
        sections.append({
            "id": "qb_self",
            "cat": "清北自命题",
            "title": "清华 826 / 912 / 914 与北大 801–911 历年真题回忆版",
            "badge": f"已就绪 · {len(self_files)} 份 PDF",
            "desc": "包含清华 2016–2026 年 826 真题按年份/按知识点双合集、清华 912/914 与北大 801–911 回忆版。虽 2027 清北主力已全面统考 408，但这些真题对冲刺 408 难题与准备清北复试专业面试极具参考价值。",
            "recommended": [
                "使用建议：完成 408 统考真题后，用清华 826 按知识点合集强化操作系统、数据结构与组成原理压轴题"
            ],
            "mode": "list",
            "items": self_files
        })

    # 6. 附带专题分析报告与原始核验数据表
    extra_files = []
    for f in sorted(MATERIALS_ROOT.iterdir()):
        if f.is_file() and f.suffix.lower() in (".html", ".csv") and not f.name.startswith("."):
            extra_files.append({
                "year": 2026,
                "name": f.name,
                "tag": "专题报告" if f.suffix.lower() == ".html" else "原始CSV表",
                "size": fmt_size(f.stat().st_size),
                "href": rel_href(f),
                "ext": f.suffix.lstrip(".").lower()
            })
    if extra_files:
        sections.append({
            "id": "reports",
            "cat": "专题报告与数据",
            "title": "附带清北考研规划、分数目标预估报告与原始 CSV 核验表",
            "badge": f"已就绪 · {len(extra_files)} 份文档",
            "desc": "资料包内附带的深度规划 HTML 网页与历年核验原始 CSV 数据，点击即可直接在弹窗或新窗口打开查看。",
            "recommended": [],
            "mode": "list",
            "items": extra_files
        })

    # 7. 待补充占位（数学二、英语二、2026 408、六校复试机试与面试）
    sections.append({
        "id": "todo",
        "cat": "待补充占位",
        "title": "待补充资料占位（数二 / 英二 / 2026真题 / 六校复试机试）",
        "badge": "预留占位 · 支持本地挂入",
        "desc": "当前资料包已覆盖 11408 绝大部分初试真题；若报考复旦专硕/中科大科软（22408）或准备复试机试，后续补充以下资料即可直接挂入。",
        "recommended": [
            "机试备考推荐：LeetCode Hot 100 + 浙大 PAT 甲级 + 清华/北大历年复试机试回忆题"
        ],
        "mode": "placeholders",
        "items": [
            {"name": "2026 年 408 统考真题原卷与解析（PDF）", "tag": "待补充", "type": "最新真题", "year": "2026"},
            {"name": "1987–2026 考研数学二历年真题与解析（复旦/科软必刷）", "tag": "待补充", "type": "22408专属", "year": "1987–2026"},
            {"name": "2010–2026 考研英语二历年真题与解析（复旦/科软必刷）", "tag": "待补充", "type": "22408专属", "year": "2010–2026"},
            {"name": "六校（清北/上交/复旦/浙大/中科大）复试机试与 AI 面试高频题库", "tag": "待补充", "type": "复试真题", "year": "2022–2026"}
        ]
    })

    return sections

if __name__ == "__main__":
    secs = scan_materials()
    total_files = sum(
        (sum(len(p["files"]) for p in s["items"]) if s["mode"] == "paired" else len(s["items"]))
        for s in secs if s["mode"] != "placeholders"
    )
    print(f"Scanned {len(secs)} sections, {total_files} real files.")
    for s in secs:
        print(" -", s["cat"], "|", s["badge"])
