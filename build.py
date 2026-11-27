#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json
import re
import shutil
from pathlib import Path
from scan_materials import scan_materials

SRC_HTML = Path("/Users/wzm/Downloads/清北AI招生历年对比可视化.html")
OUT_HTML = Path("/Users/wzm/.gemini/antigravity/scratch/kaoyan-ai-guide/index.html")
OUT_DOWNLOADS = Path("/Users/wzm/Downloads/清北华五AI考研全景对比与选校指南.html")

# 1. 从原 HTML 抽取清北全部已核数据
src_text = SRC_HTML.read_text(encoding="utf-8")
m_model = re.search(r'<script[^>]*id="model"[^>]*>(.*?)</script>', src_text, re.S)
qb_model = json.loads(m_model.group(1))

# 清北项目的决策补充元信息（用于选校推荐、地域筛选、四象限图与卡片标签）
QB_META = {
    "北大本部·计算机": {
        "city": "北京", "degree": "学硕", "math": "数一", "english": "英一", "examCombo": "11408",
        "tier": "冲刺梦校", "quotaEst": 19, "quotaNote": "2027目录剩额19人", "refLine": 340, "refLineYear": "2026院线",
        "tags": ["顶尖学硕", "11408", "复试机试门槛", "近3年线降40分"],
        "verdict": "计算机学硕顶配，2026院线降至340分（408偏难年份），统考剩额19人较稳定，适合基础扎实的顶尖选手冲刺。"
    },
    "北大本部·智能": {
        "city": "北京", "degree": "学硕", "math": "数一", "english": "英一", "examCombo": "11408",
        "tier": "慎报/极少名额", "quotaEst": 4, "quotaNote": "2027目录剩额仅4人", "refLine": 330, "refLineYear": "2026院线",
        "tags": ["AI顶配", "11408", "统考仅4人", "缩招明显"],
        "verdict": "学术资源极强，但2026–2027统考剩额缩至仅4人，偶然性极大，非绝对把握建议慎报。"
    },
    "北大软微·01+02": {
        "city": "北京", "degree": "专硕", "math": "数一", "english": "英一", "examCombo": "11408",
        "tier": "首选主力", "quotaEst": 150, "quotaNote": "2027计划225人(含推免)", "refLine": 365, "refLineYear": "参考高分段",
        "tags": ["北大最大统考池", "11408", "2027大幅扩招", "就业导向"],
        "verdict": "清北体系内统考名额最大、上岸概率最高的王牌项目！2027年01+02计划增至225人（+55人），非常适合以名校+大厂就业为目标的考生。"
    },
    "北大软微·同卷池": {
        "city": "北京", "degree": "专硕", "math": "数一", "english": "英一", "examCombo": "11408",
        "tier": "参考对照", "quotaEst": None, "quotaNote": "口径对照项", "refLine": None, "refLineYear": "",
        "tags": ["历史同卷对照", "不可加总"],
        "verdict": "仅用于追踪软微历年同卷范围演变，与01+02重叠不可加总。"
    },
    "北大深圳·计算机": {
        "city": "深圳", "degree": "专硕/学硕", "math": "数一", "english": "英一", "examCombo": "11408",
        "tier": "高性价比冲刺", "quotaEst": 25, "quotaNote": "2027目录剩额25人", "refLine": 355, "refLineYear": "估算参考",
        "tags": ["深圳大湾区", "11408", "剩额25人", "学制3年"],
        "verdict": "统考剩额比北大本部计算机更多（25人），深圳区位毗邻腾讯华为等大厂，性价比高。"
    },
    "北大深圳·科学智能": {
        "city": "深圳", "degree": "学硕/交叉", "math": "数一", "english": "英一", "examCombo": "11408",
        "tier": "高性价比冲刺", "quotaEst": 14, "quotaNote": "2027目录剩额14人(+2)", "refLine": 345, "refLineYear": "估算参考",
        "tags": ["AI4Science", "11408", "2026新增扩招", "深圳"],
        "verdict": "2026年起新设的AI for Science前沿方向，2027继续扩招至剩额14人，属于信息差红利项目。"
    },
    "北大机械·085500（数二+408）": {
        "city": "北京", "degree": "专硕", "math": "数二", "english": "英二", "examCombo": "22408",
        "tier": "高性价比冲刺", "quotaEst": 7, "quotaNote": "2027目录剩额7人", "refLine": 345, "refLineYear": "估算参考",
        "tags": ["数二+408", "具身/机器人", "本部先进制造"],
        "verdict": "北大少有的数二+408赛道，依托先进制造与机器人学院，适合主攻数二+408且对机器人/智能制造感兴趣的考生。"
    },
    "北大前沿交叉·0812J3数据科学（计算机）": {
        "city": "北京", "degree": "学硕", "math": "数一", "english": "英一", "examCombo": "11408",
        "tier": "参考对照", "quotaEst": None, "quotaNote": "2024起未列", "refLine": None, "refLineYear": "",
        "tags": ["历史停列", "11408"],
        "verdict": "2024年起目录未列，仅作历史参考。"
    },
    "北大数科院·S145300大数据": {
        "city": "北京", "degree": "专硕", "math": "数三", "english": "英二", "examCombo": "数三+自命题",
        "tier": "高性价比冲刺", "quotaEst": 18, "quotaNote": "2027目录剩额18人", "refLine": 360, "refLineYear": "估算参考",
        "tags": ["非408", "数三+816", "数学背景友好"],
        "verdict": "不考408，考数三+北大自命题数据科学基础，剩额稳定18人，适合数学/统计背景转大数据与AI算法。"
    },
    "清华深研·计算机技术": {
        "city": "深圳", "degree": "专硕", "math": "数一", "english": "英一", "examCombo": "11408",
        "tier": "首选主力", "quotaEst": 33, "quotaNote": "2027统招33人(+12)", "refLine": 360, "refLineYear": "估算参考(27改408)",
        "tags": ["清华最大408池", "2027大扩招", "2027改408", "深圳"],
        "verdict": "2027年清华最值得重点关注的项目！不仅首次改考408（可与清北华五联动备考），且统招名额大涨至33人（+12人）。"
    },
    "清华深研·人工智能": {
        "city": "深圳", "degree": "专硕", "math": "数一", "english": "英一", "examCombo": "11408",
        "tier": "首选主力", "quotaEst": 26, "quotaNote": "2027统招26人", "refLine": 360, "refLineYear": "估算参考(27改408)",
        "tags": ["纯正AI方向", "2027改408", "统招26人", "深圳"],
        "verdict": "2027年由827电路原理全面改考408，统招26人规模可观，是408考生冲击清华AI的绝佳核心标的。"
    },
    "清华深研·大模型": {
        "city": "深圳", "degree": "专硕", "math": "数一", "english": "英一", "examCombo": "11408",
        "tier": "高性价比冲刺", "quotaEst": 15, "quotaNote": "2027统招15人(+1)", "refLine": 365, "refLineYear": "估算参考(27改408)",
        "tags": ["大模型专项", "2027改408", "前沿热点"],
        "verdict": "直击大模型核心赛道，2027改考408且统招15人，热度高但目标明确。"
    },
    "清华深研·AI赋能科学": {
        "city": "深圳", "degree": "专硕", "math": "数一", "english": "英一", "examCombo": "11408",
        "tier": "高性价比冲刺", "quotaEst": 7, "quotaNote": "2027新增统招7人", "refLine": 350, "refLineYear": "估算参考(27新设)",
        "tags": ["2027首招", "AI4Science", "408"],
        "verdict": "2027年新设统招7人，首年报考通常存在信息差，适合追求清华头衔的考生关注。"
    },
    "清华深研·大数据": {
        "city": "深圳", "degree": "专硕", "math": "数一", "english": "英一", "examCombo": "11408",
        "tier": "高性价比冲刺", "quotaEst": 16, "quotaNote": "2027统招16人", "refLine": 355, "refLineYear": "估算参考(27改408)",
        "tags": ["大数据方向", "2027改408", "统招稳定16人"],
        "verdict": "2027改考408，统招稳定在16人，竞争略缓于纯AI与大模型方向。"
    },
    "清华本部·计算机": {
        "city": "北京", "degree": "专硕", "math": "数一", "english": "英一", "examCombo": "11408",
        "tier": "冲刺梦校", "quotaEst": 13, "quotaNote": "2027统招13人", "refLine": 332, "refLineYear": "2026院线(826)",
        "tags": ["国内CS天花板", "2027改408", "统招13人"],
        "verdict": "清华计算机系本部，2027年由826改考408，名额13人；注意2026年332分对应826卷，改408后预计分数线将明显抬升至375+。"
    },
    "清华软件·专业学位": {
        "city": "北京", "degree": "专硕", "math": "数一", "english": "英一", "examCombo": "11408",
        "tier": "冲刺梦校", "quotaEst": 8, "quotaNote": "2027统招8人", "refLine": 370, "refLineYear": "估算参考(27改408)",
        "tags": ["本部软院", "2027改408", "名额偏少"],
        "verdict": "2027改考408但名额缩至8人，竞争极其激烈。"
    },
    "清华软件·学术": {
        "city": "北京", "degree": "学硕", "math": "数一", "english": "英一", "examCombo": "11408",
        "tier": "参考对照", "quotaEst": None, "quotaNote": "未列统招", "refLine": None, "refLineYear": "",
        "tags": ["历史学硕"],
        "verdict": "近年目录未列统招名额，仅作历史参照。"
    },
    "清华网研院·网络空间安全": {
        "city": "北京", "degree": "专硕", "math": "数一", "english": "英一", "examCombo": "11408",
        "tier": "冲刺梦校", "quotaEst": 10, "quotaNote": "2027统招10人", "refLine": 365, "refLineYear": "估算参考(27改408)",
        "tags": ["网安/系统", "2027改408", "本部"],
        "verdict": "本部网研院2027改考408，统招10人，偏网络与系统安全方向。"
    },
    "清华求真·数学与人工智能": {
        "city": "北京", "degree": "学硕", "math": "数一", "english": "英一", "examCombo": "11408",
        "tier": "冲刺梦校", "quotaEst": 10, "quotaNote": "2027统招10人", "refLine": 365, "refLineYear": "估算参考",
        "tags": ["丘成桐求真书院", "AI数学基础", "408"],
        "verdict": "数学与AI交叉顶配学硕，2025起连续考408，统招稳定10人，极看重数学功底。"
    },
    "清华GIX·智慧互联": {
        "city": "北京", "degree": "双硕士", "math": "数一", "english": "英一", "examCombo": "11408",
        "tier": "慎报/极少名额", "quotaEst": 2, "quotaNote": "2027统招仅2人", "refLine": None, "refLineYear": "",
        "tags": ["中美双硕士", "学费高", "仅2人"],
        "verdict": "统招仅2人且需满足赴美项目要求，常规备考不建议优先选择。"
    },
    "清华自动化·控制（口径有变/非408）": {
        "city": "北京", "degree": "学硕/专硕", "math": "数一", "english": "英一", "examCombo": "数一+827",
        "tier": "参考对照", "quotaEst": 5, "quotaNote": "2027统招5人", "refLine": None, "refLineYear": "",
        "tags": ["非408", "827电路原理"],
        "verdict": "考827电路原理且名额缩减至5人，仅适合电气/自动化科班。"
    },
    "清华自动化·大数据工程（非408）": {
        "city": "北京", "degree": "专硕", "math": "数一", "english": "英一", "examCombo": "数一+827",
        "tier": "参考对照", "quotaEst": 15, "quotaNote": "2027统招15人", "refLine": None, "refLineYear": "",
        "tags": ["非408", "827电路原理", "2027新增15人"],
        "verdict": "2027统招15人，但考827电路原理，与408路线不兼容。"
    },
    "清华交叉信息·未列专业": {
        "city": "北京", "degree": "未列", "math": "—", "english": "—", "examCombo": "未列",
        "tier": "参考对照", "quotaEst": None, "quotaNote": "目录无统招条目", "refLine": None, "refLineYear": "",
        "tags": ["姚班/茶院", "无统招目录"],
        "verdict": "2022–2027统招目录无专业条目，以推免/直博为主。"
    }
}

def make_new_item(
    pid, label, school, focus, is408, note, meta,
    plan_vals, left_vals, line_vals, paper_code_str, paper_name_str, source_url
):
    years = [2022, 2023, 2024, 2025, 2026, 2027]
    def build_vals(mapping, is_line=False):
        res = []
        for y in years:
            v = mapping.get(y)
            if v is None:
                disp = "尚未产生" if (is_line and y == 2027) else ("未核/参考" if y < 2024 else "待公布")
                res.append({"year": y, "value": None, "display": disp, "source": source_url if y >= 2024 else None})
            else:
                res.append({"year": y, "value": v[0], "display": v[1], "source": v[2] or source_url})
        return res

    papers = []
    for y in years:
        papers.append({
            "year": y, "exam_year": y - 1,
            "code": "408" if is408 else paper_code_str,
            "name": paper_name_str,
            "kind": "统考" if is408 else "自命题",
            "short": f"{paper_code_str}·{'统考' if is408 else '自命'}",
            "status": "已核口径", "source": source_url, "changed": False
        })

    return {
        "id": pid,
        "label": label,
        "school": school,
        "focus": focus,
        "is408": is408,
        "note": note,
        "meta": meta,
        "metrics": [
            {"key": "plan_num", "label": "统考计划/实录参考", "unit": "人", "values": build_vals(plan_vals)},
            {"key": "left_num", "label": "统考可报规模", "unit": "人", "values": build_vals(left_vals)},
            {"key": "paper_code", "label": "专业课代码", "unit": "", "values": [
                {"year": y, "value": "408" if is408 else paper_code_str, "display": f"{paper_code_str}·{'统考' if is408 else '自命'}", "source": source_url}
                for y in years
            ]},
            {"key": "line", "label": "院系复试线", "unit": "分", "values": build_vals(line_vals, is_line=True)}
        ],
        "papers": papers,
        "source_url": source_url
    }

# 2. 补充上交、复旦、浙大、中科大 4 校核心 AI/CS 项目数据
NEW_ITEMS = [
    # ========== 上海交通大学 ==========
    make_new_item(
        "上交计算机·电子信息专硕", "上交计算机学院·电子信息（计算机与大数据）", "上海交通大学", True, True,
        "11408（数一+英一+408）。2026年显著扩招，统考进复试186人、实录约165人（复录比仅1.13）。复试含上机考试与综合面试（初试60%+复试40%）。",
        {
            "city": "上海", "degree": "专硕", "math": "数一", "english": "英一", "examCombo": "11408",
            "tier": "首选主力", "quotaEst": 165, "quotaNote": "2026统考实录约165人", "refLine": 360, "refLineYear": "2026实录参考",
            "tags": ["华五头牌", "11408", "2026大扩招至165人", "复录比1.13友好"],
            "verdict": "上海区位+顶配工科+统考大池！2026年统考实录高达165人且复录比仅1.13，11408强者的第一梯队必选！"
        },
        plan_vals={2024: (100, "约100", None), 2025: (104, "约104(实录)", None), 2026: (165, "约165(实录)", None), 2027: (160, "参考160+", None)},
        left_vals={2024: (100, "约100", None), 2025: (104, "约104", None), 2026: (165, "约165", None), 2027: (160, "参考160+", None)},
        line_vals={2024: (365, "约365", None), 2025: (360, "约360", None), 2026: (360, "约360+", None)},
        paper_code_str="408", paper_name_str="计算机学科专业基础", source_url="https://yzb.sjtu.edu.cn/"
    ),
    make_new_item(
        "上交AI学院·电子信息专硕", "上交人工智能学院·电子信息（人工智能）", "上海交通大学", True, True,
        "11408。人工智能“特区”学院，2026年院线363分（50/50/75/75），统招名额约十余人，少而精。",
        {
            "city": "上海", "degree": "专硕", "math": "数一", "english": "英一", "examCombo": "11408",
            "tier": "冲刺梦校", "quotaEst": 15, "quotaNote": "统考约10–15人", "refLine": 363, "refLineYear": "2026院线",
            "tags": ["纯血AI特区学院", "11408", "名额少而精", "上海"],
            "verdict": "上交举全校之力打造的AI特区学院，学术与产业资源顶配，但统招名额精简，适合高分冲刺。"
        },
        plan_vals={2025: (12, "约12", None), 2026: (15, "约15", None), 2027: (15, "参考15", None)},
        left_vals={2025: (12, "约12", None), 2026: (15, "约15", None), 2027: (15, "参考15", None)},
        line_vals={2025: (355, "约355", None), 2026: (363, "363", None)},
        paper_code_str="408", paper_name_str="计算机学科专业基础", source_url="https://sai.sjtu.edu.cn/"
    ),
    make_new_item(
        "上交AI学院·计算机学硕", "上交人工智能学院·计算机学硕（AI方向）", "上海交通大学", True, True,
        "11408。2026年院线365分（50/50/75/75），普通计划统考名额仅约3人，绝大部分由推免生占据。",
        {
            "city": "上海", "degree": "学硕", "math": "数一", "english": "英一", "examCombo": "11408",
            "tier": "慎报/极少名额", "quotaEst": 3, "quotaNote": "2026统考仅约3人", "refLine": 365, "refLineYear": "2026院线",
            "tags": ["极少名额", "11408", "推免占比极高"],
            "verdict": "统考仅约3人，容错率为零，除非目标直博且初试具备400+实力，否则建议转向同院或计算机学院专硕。"
        },
        plan_vals={2025: (3, "约3", None), 2026: (3, "约3", None), 2027: (3, "参考3", None)},
        left_vals={2025: (3, "约3", None), 2026: (3, "约3", None), 2027: (3, "参考3", None)},
        line_vals={2025: (360, "约360", None), 2026: (365, "365", None)},
        paper_code_str="408", paper_name_str="计算机学科专业基础", source_url="https://sai.sjtu.edu.cn/"
    ),
    make_new_item(
        "上交计算机·计算机学硕", "上交计算机学院·计算机学硕（081200）", "上海交通大学", True, True,
        "11408。推免比例极高，统考名额常年处于个位数，竞争极其白热化。",
        {
            "city": "上海", "degree": "学硕", "math": "数一", "english": "英一", "examCombo": "11408",
            "tier": "慎报/极少名额", "quotaEst": 6, "quotaNote": "统考常年个位数", "refLine": 370, "refLineYear": "实录高分参考",
            "tags": ["顶尖学硕", "11408", "个位数统招"],
            "verdict": "名额极少，性价比远低于同学院的电子信息专硕（165人）。"
        },
        plan_vals={2024: (6, "个位数", None), 2025: (6, "个位数", None), 2026: (6, "个位数", None), 2027: (6, "参考个位数", None)},
        left_vals={2024: (6, "约6", None), 2025: (6, "约6", None), 2026: (6, "约6", None), 2027: (6, "约6", None)},
        line_vals={2024: (375, "约375", None), 2025: (365, "约365", None), 2026: (370, "约370", None)},
        paper_code_str="408", paper_name_str="计算机学科专业基础", source_url="https://yzb.sjtu.edu.cn/"
    ),

    # ========== 复旦大学 ==========
    make_new_item(
        "复旦计算与智能·电子信息专硕", "复旦计算与智能创新学院·电子信息专硕（含AI/大数据/软工）", "复旦大学", True, True,
        "22408（数二+英二+408）。复旦统筹原计算机/大数据/AI组建新学院，统招规模极大（2024录272、2025录300、2026计划300）。2025院线343（复录比1.23），2026竞争升温升至约371分。复试含机试+面试（初复试各占50%）。",
        {
            "city": "上海", "degree": "专硕", "math": "数二", "english": "英二", "examCombo": "22408",
            "tier": "首选主力", "quotaEst": 300, "quotaNote": "统考计划约300人", "refLine": 371, "refLineYear": "2026院线参考",
            "tags": ["数二+英二+408", "300人超大统招池", "复旦王牌", "机试+面试50%"],
            "verdict": "全国数二+408赛道的顶级天花板之一！每年约300人统招大池，适合数学二备考路线、目标上海顶尖名校的考生作为核心主力。"
        },
        plan_vals={2024: (272, "约272(实录)", None), 2025: (300, "约300(实录)", None), 2026: (300, "300(计划)", None), 2027: (300, "参考300", None)},
        left_vals={2024: (272, "约272", None), 2025: (300, "约300", None), 2026: (300, "约300", None), 2027: (300, "参考300", None)},
        line_vals={2024: (345, "345", None), 2025: (343, "343", None), 2026: (371, "约371", None)},
        paper_code_str="408", paper_name_str="计算机学科专业基础", source_url="https://gsao.fudan.edu.cn/"
    ),
    make_new_item(
        "复旦智能机器人·电子信息专硕", "复旦智能机器人与先进制造学院·电子信息（大模型与具身智能）", "复旦大学", True, True,
        "22408（数二+英二+408）。聚焦多模态大模型与具身智能等前沿方向，统招数十名额，2026录取均分约374分。",
        {
            "city": "上海", "degree": "专硕", "math": "数二", "english": "英二", "examCombo": "22408",
            "tier": "高性价比冲刺", "quotaEst": 35, "quotaNote": "统考数十人", "refLine": 365, "refLineYear": "2026参考(均分374)",
            "tags": ["具身智能/多模态", "22408", "前沿交叉学院"],
            "verdict": "复旦新设前沿工科学院，直击具身智能与多模态大模型热点，22408路线可重点关注。"
        },
        plan_vals={2025: (30, "约30", None), 2026: (35, "约35", None), 2027: (35, "参考35", None)},
        left_vals={2025: (30, "约30", None), 2026: (35, "约35", None), 2027: (35, "参考35", None)},
        line_vals={2025: (348, "约348", None), 2026: (365, "约365", None)},
        paper_code_str="408", paper_name_str="计算机学科专业基础", source_url="https://gsao.fudan.edu.cn/"
    ),
    make_new_item(
        "复旦计算与智能·计算机学硕", "复旦计算与智能创新学院·计算机学硕（081200）", "复旦大学", True, True,
        "11408。推免占用绝大多数名额，2024–2026统招计划仅约6人。校级工学线330(2024)/300(2025)，但实际录取竞争极高。",
        {
            "city": "上海", "degree": "学硕", "math": "数一", "english": "英一", "examCombo": "11408",
            "tier": "慎报/极少名额", "quotaEst": 6, "quotaNote": "2026统考仅约6人", "refLine": 365, "refLineYear": "实录高分参考",
            "tags": ["学硕名额极少", "11408", "仅约6人"],
            "verdict": "仅招约6人，极易发生神仙打架，建议绝大多数考生直接选择同院300人规模的专硕。"
        },
        plan_vals={2024: (6, "约6", None), 2025: (6, "约6", None), 2026: (6, "6", None), 2027: (6, "参考6", None)},
        left_vals={2024: (6, "约6", None), 2025: (6, "约6", None), 2026: (6, "6", None), 2027: (6, "参考6", None)},
        line_vals={2024: (330, "330(校线)", None), 2025: (300, "300(校线)", None), 2026: (365, "约365(实录)", None)},
        paper_code_str="408", paper_name_str="计算机学科专业基础", source_url="https://gsao.fudan.edu.cn/"
    ),

    # ========== 浙江大学 ==========
    make_new_item(
        "浙大软院·电子信息人工智能", "浙大软件学院（宁波）·电子信息（人工智能方向）", "浙江大学", True, True,
        "11408（数一+英一+408）。统考名额充裕且持续扩招：2025约53人（线351），2026扩至77人+校企8人（线373）。复试差额约1:1.3，机试与面试权重高。",
        {
            "city": "宁波/杭州", "degree": "专硕", "math": "数一", "english": "英一", "examCombo": "11408",
            "tier": "首选主力", "quotaEst": 85, "quotaNote": "2026统考77+8人", "refLine": 373, "refLineYear": "2026院线",
            "tags": ["11408", "扩招至85人", "纯AI方向", "大厂认可度极高"],
            "verdict": "浙大体系内最适合统考生的AI主赛道！2026年扩招至85人（含校企），牌子硬、就业极佳，适合11408扎实冲刺。"
        },
        plan_vals={2024: (50, "约50", None), 2025: (53, "53", None), 2026: (85, "77+8专项", None), 2027: (85, "参考85", None)},
        left_vals={2024: (50, "约50", None), 2025: (53, "53", None), 2026: (85, "85", None), 2027: (85, "参考85", None)},
        line_vals={2024: (365, "约365", None), 2025: (351, "351", None), 2026: (373, "373", None)},
        paper_code_str="408", paper_name_str="计算机学科专业基础", source_url="http://www.cst.zju.edu.cn/"
    ),
    make_new_item(
        "浙大软院·电子信息软件工程", "浙大软件学院（宁波）·电子信息（软件工程方向）", "浙江大学", True, True,
        "11408。2025统考计划约100人（线351），2026扩至125人（线373）。华五11408中少见的百人级大池。",
        {
            "city": "宁波/杭州", "degree": "专硕", "math": "数一", "english": "英一", "examCombo": "11408",
            "tier": "首选主力", "quotaEst": 125, "quotaNote": "2026统考125人", "refLine": 373, "refLineYear": "2026院线",
            "tags": ["11408", "125人大池", "2026扩招+25", "就业稳健"],
            "verdict": "名额比同院AI方向更大（125人），同享浙大软院平台与大厂秋招资源，是11408求稳冲名校的核心标的。"
        },
        plan_vals={2024: (100, "约100", None), 2025: (100, "100", None), 2026: (125, "125", None), 2027: (125, "参考125", None)},
        left_vals={2024: (100, "约100", None), 2025: (100, "100", None), 2026: (125, "125", None), 2027: (125, "参考125", None)},
        line_vals={2024: (365, "约365", None), 2025: (351, "351", None), 2026: (373, "373", None)},
        paper_code_str="408", paper_name_str="计算机学科专业基础", source_url="http://www.cst.zju.edu.cn/"
    ),
    make_new_item(
        "浙大计算机本部·电子信息专硕", "浙大计算机学院（本部）·电子信息专硕（085400）", "浙江大学", True, True,
        "11408。本部玉泉/紫金港，2024院线379、2025院线347、2026院线377（单科50/50/75/75）。高分段极为密集，实际录取均分常接近390+。",
        {
            "city": "杭州", "degree": "专硕", "math": "数一", "english": "英一", "examCombo": "11408",
            "tier": "冲刺梦校", "quotaEst": 60, "quotaNote": "统考含联培数十人", "refLine": 377, "refLineYear": "2026院线",
            "tags": ["浙大本部", "11408", "高分卷王区", "杭州"],
            "verdict": "学科评估A+，杭州AI产业核心腹地，但高分段竞争极度惨烈（2026院线377，实录均分常逼近395），适合408冲120+的顶尖选手。"
        },
        plan_vals={2024: (55, "约55", None), 2025: (55, "约55", None), 2026: (60, "约60", None), 2027: (60, "参考60", None)},
        left_vals={2024: (55, "约55", None), 2025: (55, "约55", None), 2026: (60, "约60", None), 2027: (60, "参考60", None)},
        line_vals={2024: (379, "379", None), 2025: (347, "347", None), 2026: (377, "377", None)},
        paper_code_str="408", paper_name_str="计算机学科专业基础", source_url="http://www.cs.zju.edu.cn/"
    ),
    make_new_item(
        "浙大计算机本部·计算机学硕", "浙大计算机学院（本部）·计算机学硕（081200）", "浙江大学", True, True,
        "11408。2024院线385、2025院线375、2026院线382（单科50/50/75/75），统考公开计划常年仅约15–20人，全国最卷学硕之一。",
        {
            "city": "杭州", "degree": "学硕", "math": "数一", "english": "英一", "examCombo": "11408",
            "tier": "冲刺梦校", "quotaEst": 17, "quotaNote": "统考约17人", "refLine": 382, "refLineYear": "2026院线",
            "tags": ["A+顶配学硕", "11408", "院线382极高"],
            "verdict": "复试线常年稳居375–385分高位，统考名额仅十余人，属于硬核神仙局。"
        },
        plan_vals={2024: (18, "约18", None), 2025: (17, "约17", None), 2026: (17, "约17", None), 2027: (17, "参考17", None)},
        left_vals={2024: (18, "约18", None), 2025: (17, "约17", None), 2026: (17, "约17", None), 2027: (17, "参考17", None)},
        line_vals={2024: (385, "385", None), 2025: (375, "375", None), 2026: (382, "382", None)},
        paper_code_str="408", paper_name_str="计算机学科专业基础", source_url="http://www.cs.zju.edu.cn/"
    ),

    # ========== 中国科学技术大学 ==========
    make_new_item(
        "中科大科软·软件工程专硕", "中科大软件学院（225 科软）·软件工程专硕（含AI/大数据）", "中国科学技术大学", True, True,
        "22408（数二+英二+408）。全国顶尖C9高校最大统考招生池之一，常年统招约450–500人！常规班院线：2024为340分，2025飙升至370分，2026大幅回落至339分（50/50/70/70）。合肥/苏州办学。",
        {
            "city": "合肥/苏州", "degree": "专硕", "math": "数二", "english": "英二", "examCombo": "22408",
            "tier": "首选主力", "quotaEst": 480, "quotaNote": "统考常年约450–500人", "refLine": 339, "refLineYear": "2026院线",
            "tags": ["C9最大统招池480人", "22408", "2026线回落339", "不歧视本科/上岸率最高"],
            "verdict": "全网公认的C9计算机/AI考研「性价比之王」与「最稳保底主力」！近500人超大统招盘子、22408友好组合、2026院线回落至339分，大小年特征明显但容错率极高。"
        },
        plan_vals={2024: (480, "约480", None), 2025: (480, "约480", None), 2026: (480, "约480", None), 2027: (480, "参考480", None)},
        left_vals={2024: (480, "约480", None), 2025: (480, "约480", None), 2026: (480, "约480", None), 2027: (480, "参考480", None)},
        line_vals={2024: (340, "340", None), 2025: (370, "370", None), 2026: (339, "339", None)},
        paper_code_str="408", paper_name_str="计算机学科专业基础", source_url="https://yz.ustc.edu.cn/"
    ),
    make_new_item(
        "中科大计算机学院·计算机与电子信息", "中科大计算机学院（215）·计算机学硕/电子信息", "中国科学技术大学", True, True,
        "11408。院系自主划线且对专业课单科要求极高：2024线375（单科55/55/100/100），2025线350（单科55/55/100/110，408单科卡110分！）。",
        {
            "city": "合肥", "degree": "学硕/专硕", "math": "数一", "english": "英一", "examCombo": "11408",
            "tier": "冲刺梦校", "quotaEst": 45, "quotaNote": "统考约40–50人", "refLine": 350, "refLineYear": "2025院线(408卡110)",
            "tags": ["11408", "408单科线极高(100-110)", "科研氛围强"],
            "verdict": "学术底蕴深厚，但单科门槛极其硬核（数学≥100、408≥100~110），极度偏爱数学与408双强选手。"
        },
        plan_vals={2024: (45, "约45", None), 2025: (45, "约45", None), 2026: (45, "约45", None), 2027: (45, "参考45", None)},
        left_vals={2024: (45, "约45", None), 2025: (45, "约45", None), 2026: (45, "约45", None), 2027: (45, "参考45", None)},
        line_vals={2024: (375, "375", None), 2025: (350, "350", None), 2026: (355, "参考355", None)},
        paper_code_str="408", paper_name_str="计算机学科专业基础", source_url="https://yz.ustc.edu.cn/"
    ),
    make_new_item(
        "中科大先研院·电子信息AI与计算机", "中科大先进技术研究院（218）·电子信息（计算机/AI）", "中国科学技术大学", True, True,
        "408统考，依托卓越工程师与产学研联合培养体系。2025年计算机技术/人工智能方向复试线约320–323分，性价比较高。",
        {
            "city": "合肥", "degree": "专硕", "math": "数一/数二", "english": "英一/英二", "examCombo": "408",
            "tier": "高性价比冲刺", "quotaEst": 65, "quotaNote": "统考数十人(含卓工)", "refLine": 323, "refLineYear": "2025院线",
            "tags": ["408", "复试线323低门槛", "产学研/卓工体系"],
            "verdict": "中科大体系内的高性价比隐藏宝藏！复试线明显低于计院与科软大年，适合看重产业实践与C9学历的考生。"
        },
        plan_vals={2024: (60, "约60", None), 2025: (65, "约65", None), 2026: (65, "约65", None), 2027: (65, "参考65", None)},
        left_vals={2024: (60, "约60", None), 2025: (65, "约65", None), 2026: (65, "约65", None), 2027: (65, "参考65", None)},
        line_vals={2024: (325, "约325", None), 2025: (323, "320–323", None), 2026: (328, "参考328", None)},
        paper_code_str="408", paper_name_str="计算机学科专业基础", source_url="https://yz.ustc.edu.cn/"
    ),
    make_new_item(
        "中科大人工智能与数据科学学院", "中科大人工智能与数据科学学院（229）·智能科学与技术/AI", "中国科学技术大学", True, True,
        "11408。由原大数据学院等优势方向整合组建的新工科核心学院，2025年智能科学与技术（140500）等方向复试线约300–315分档起步。",
        {
            "city": "合肥", "degree": "学硕/专硕", "math": "数一", "english": "英一", "examCombo": "11408",
            "tier": "高性价比冲刺", "quotaEst": 35, "quotaNote": "统考约30–40人", "refLine": 315, "refLineYear": "2025参考线",
            "tags": ["新工科重点院系", "11408", "AI与大数据", "分数线友好"],
            "verdict": "中科大重点倾斜的纯血AI新学院，目前报考热度尚未像清北浙本部那样极端内卷，属于高性价比潜力股。"
        },
        plan_vals={2025: (35, "约35", None), 2026: (35, "约35", None), 2027: (35, "参考35", None)},
        left_vals={2025: (35, "约35", None), 2026: (35, "约35", None), 2027: (35, "参考35", None)},
        line_vals={2025: (315, "300–315", None), 2026: (325, "参考325", None)},
        paper_code_str="408", paper_name_str="计算机学科专业基础", source_url="https://yz.ustc.edu.cn/"
    )
]

# 补充查核到的清北历年官方复试线（未公开的年份严格留空，不造假）
QB_LINE_PATCHES = {
    "北大软微·01+02": {
        "years": {2022: (350, "350"), 2023: (365, "365"), 2024: (380, "380"), 2025: (357, "357"), 2026: (378, "378")},
        "refLine": 378, "refLineYear": "2026院线"
    },
    "北大深圳·计算机": {
        "years": {2022: (310, "310(校线)"), 2023: (310, "310(校线)"), 2024: (328, "328"), 2025: (340, "340"), 2026: (347, "347")},
        "refLine": 347, "refLineYear": "2026院线"
    },
    "清华深研·计算机技术": {
        "years": {2023: (325, "325(自命)")},
        "refLine": 325, "refLineYear": "2023院线(24-26未公开)"
    },
    "清华深研·人工智能": {
        "years": {2023: (335, "335(自命)"), 2024: (350, "350(自命)"), 2025: (335, "335(自命)")},
        "refLine": 335, "refLineYear": "2025院线(27改408)"
    },
    "清华深研·大数据": {
        "years": {2023: (325, "325(自命)"), 2024: (350, "350(自命)"), 2025: (325, "325(自命)")},
        "refLine": 325, "refLineYear": "2025院线(27改408)"
    },
    "清华本部·计算机": {
        "years": {2022: (365, "365"), 2023: (353, "353"), 2024: (356, "356"), 2025: (343, "343"), 2026: (332, "332")},
        "refLine": 332, "refLineYear": "2026院线(826)"
    },
    "清华软件·专业学位": {
        "years": {2022: (340, "340"), 2023: (335, "335"), 2024: (335, "335"), 2025: (325, "325"), 2026: (330, "330")},
        "refLine": 330, "refLineYear": "2026院线(自命)"
    }
}

# 合并清北数据与新增四校数据
ALL_DATA = []
for it in qb_model:
    it_copy = json.loads(json.dumps(it, ensure_ascii=False))
    it_copy["meta"] = dict(QB_META.get(it["id"], {
        "city": "北京", "degree": "硕士", "math": "数一", "english": "英一", "examCombo": "408" if it.get("is408") else "自命题",
        "tier": "参考对照", "quotaEst": None, "quotaNote": "见明细", "refLine": None, "refLineYear": "",
        "tags": [], "verdict": it.get("note", "")
    }))
    patch = QB_LINE_PATCHES.get(it["id"])
    if patch:
        line_metric = next((m for m in it_copy["metrics"] if m["key"] == "line"), None)
        if line_metric:
            for cell in line_metric["values"]:
                if cell["year"] in patch["years"] and cell["value"] is None:
                    val, disp = patch["years"][cell["year"]]
                    cell["value"] = val
                    cell["display"] = disp
        it_copy["meta"]["refLine"] = patch["refLine"]
        it_copy["meta"]["refLineYear"] = patch["refLineYear"]
    ALL_DATA.append(it_copy)

# 各核心专业的拟录取均分 / 安全上岸目标分参考（基于公开拟录取名单统计与机构考情整理）
AVG_SCORE_MAP = {
    "北大软微·01+02": "约 395–400分（26年388+录取率86%，398+达93%）",
    "北大深圳·计算机": "约 393.6分（25年实录均分）",
    "北大本部·计算机": "约 385–400+分",
    "北大本部·智能": "约 380–400+分",
    "清华求真·数学与人工智能": "约 407分（26年408实录均分）",
    "清华本部·计算机": "预计 400–420分（27改408后）",
    "清华深研·计算机技术": "预计 380–395分（27改408后）",
    "清华深研·人工智能": "预计 390–405分（27改408后）",
    "上交计算机·电子信息专硕": "约 375–385分（408均分110–120）",
    "上交AI学院·电子信息专硕": "约 380–395分",
    "复旦计算与智能·电子信息专硕": "约 370–385分（25年均分370.3，26年上移）",
    "复旦智能机器人·电子信息专硕": "约 374分（26年实录均分）",
    "浙大软院·电子信息人工智能": "约 385–395分",
    "浙大软院·电子信息软件工程": "约 385–395分",
    "浙大计算机本部·电子信息专硕": "约 390–400+分",
    "浙大计算机本部·计算机学硕": "约 395–405+分",
    "中科大科软·软件工程专硕": "约 360–370分（大小年明显）",
    "中科大计算机学院·计算机与电子信息": "约 370–385分（408单科要求极高）",
    "中科大先研院·电子信息AI与计算机": "约 345–360分",
    "中科大人工智能与数据科学学院": "约 345–365分"
}

ALL_DATA.extend(NEW_ITEMS)
for _it in ALL_DATA:
    if _it["id"] in AVG_SCORE_MAP:
        _it["meta"]["avgScore"] = AVG_SCORE_MAP[_it["id"]]

# 复习资料与真题中心结构（自动扫描 materials/真题资料 下的全部 142 份真实文件 + 待补充占位）
STUDY_HUB = scan_materials()

HTML_TEMPLATE = r'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>清北 + 华五（上交/复旦/浙大/中科大）AI考研全景对比与选校决策指南</title>
<style>
:root {
  --bg: #f1f5f9;
  --surface: #ffffff;
  --surface-2: #f8fafc;
  --border: #dbe3ee;
  --border-strong: #cbd5e1;
  --text: #0f172a;
  --text-2: #334155;
  --muted: #64748b;
  --accent: #1d4ed8;
  --accent-soft: #eff6ff;
  --radius: 14px;
  --radius-sm: 9px;
  --shadow: 0 2px 10px rgba(15, 23, 42, 0.05);
  --shadow-lg: 0 10px 28px rgba(15, 23, 42, 0.09);

  /* 六校专属识别色 */
  --c-tsinghua: #6d28d9;
  --c-pku: #b91c1c;
  --c-sjtu: #1d4ed8;
  --c-fudan: #0284c7;
  --c-zju: #0f766e;
  --c-ustc: #4338ca;

  /* 语义梯队色 */
  --tier-best-bg: #ecfdf5; --tier-best-fg: #047857; --tier-best-bd: #a7f3d0;
  --tier-good-bg: #eff6ff; --tier-good-fg: #1d4ed8; --tier-good-bd: #bfdbfe;
  --tier-dream-bg: #f5f3ff; --tier-dream-fg: #6d28d9; --tier-dream-bd: #ddd6fe;
  --tier-warn-bg: #fef2f2; --tier-warn-fg: #b91c1c; --tier-warn-bd: #fecaca;

  --fs-base: 15.5px;
  --fs-sm: 14px;
  --fs-xs: 13px;
  --lh: 1.6;
}

body.large-text {
  --fs-base: 17.5px;
  --fs-sm: 16px;
  --fs-xs: 14.5px;
  --lh: 1.7;
}

* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  background: var(--bg);
  color: var(--text);
  font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Segoe UI", sans-serif;
  font-size: var(--fs-base);
  line-height: var(--lh);
  -webkit-font-smoothing: antialiased;
}

.icon {
  width: 18px; height: 18px;
  display: inline-block; vertical-align: -3px;
  flex-shrink: 0; stroke: currentColor; fill: none;
  stroke-width: 2; stroke-linecap: round; stroke-linejoin: round;
}
.icon-lg { width: 22px; height: 22px; vertical-align: -4px; }
.icon-sm { width: 15px; height: 15px; vertical-align: -2px; }

/* 顶部导航 */
.topbar {
  position: sticky; top: 0; z-index: 50;
  background: rgba(255, 255, 255, 0.94);
  backdrop-filter: blur(10px);
  border-bottom: 1px solid var(--border);
}
.topbar-inner {
  max-width: 1360px; margin: 0 auto;
  padding: 12px 20px;
  display: flex; align-items: center; justify-content: space-between;
  gap: 14px; flex-wrap: wrap;
}
.brand {
  display: flex; align-items: center; gap: 10px;
  font-weight: 800; font-size: 18px; color: var(--text);
  text-decoration: none;
}
.brand-badge {
  width: 34px; height: 34px; border-radius: 10px;
  background: linear-gradient(135deg, #1d4ed8, #4338ca);
  color: #fff; display: grid; place-items: center;
}
.nav-tabs {
  display: flex; gap: 6px; flex-wrap: wrap;
}
.nav-btn {
  display: inline-flex; align-items: center; gap: 6px;
  padding: 8px 14px; border-radius: 999px;
  border: 1px solid transparent; background: transparent;
  color: var(--text-2); font-size: var(--fs-sm); font-weight: 600;
  cursor: pointer; transition: all 0.15s;
}
.nav-btn:hover { background: var(--surface-2); color: var(--text); }
.nav-btn.active {
  background: var(--accent); color: #fff;
  box-shadow: 0 2px 8px rgba(29, 78, 216, 0.25);
}
.top-actions { display: flex; align-items: center; gap: 8px; }
.tool-btn {
  display: inline-flex; align-items: center; gap: 6px;
  padding: 7px 12px; border-radius: 9px;
  border: 1px solid var(--border-strong); background: var(--surface);
  color: var(--text); font-size: var(--fs-xs); font-weight: 600;
  cursor: pointer; transition: all 0.15s;
}
.tool-btn:hover { border-color: var(--accent); color: var(--accent); background: var(--accent-soft); }
.tool-btn.active { background: #0f172a; color: #fff; border-color: #0f172a; }

/* 主容器 */
.container {
  max-width: 1360px; margin: 0 auto;
  padding: 22px 20px 60px;
}

/* Hero 首屏摘要 */
.hero {
  background: linear-gradient(135deg, #0f172a 0%, #1e293b 55%, #1e3a8a 100%);
  color: #fff; border-radius: 18px;
  padding: 28px 30px; margin-bottom: 22px;
  box-shadow: var(--shadow-lg);
}
.hero-top {
  display: flex; justify-content: space-between; align-items: flex-start;
  gap: 20px; flex-wrap: wrap;
}
.hero h1 {
  margin: 0 0 8px; font-size: clamp(22px, 2.6vw, 30px); line-height: 1.25;
  letter-spacing: -0.01em;
}
.hero-sub {
  margin: 0; color: #cbd5e1; font-size: var(--fs-sm); max-width: 820px;
}
.hero-pills {
  display: flex; flex-wrap: wrap; gap: 8px; margin-top: 16px;
}
.school-pill {
  display: inline-flex; align-items: center; gap: 7px;
  padding: 5px 12px; border-radius: 999px;
  background: rgba(255, 255, 255, 0.12);
  border: 1px solid rgba(255, 255, 255, 0.2);
  font-size: var(--fs-xs); font-weight: 600; color: #f8fafc;
}
.dot { width: 9px; height: 9px; border-radius: 50%; display: inline-block; flex-shrink: 0; }

.kpi-grid {
  display: grid; grid-template-columns: repeat(4, 1fr);
  gap: 14px; margin-top: 20px;
}
.kpi-card {
  background: rgba(255, 255, 255, 0.09);
  border: 1px solid rgba(255, 255, 255, 0.15);
  border-radius: 12px; padding: 14px 16px;
}
.kpi-label { font-size: var(--fs-xs); color: #cbd5e1; margin-bottom: 4px; }
.kpi-val { font-size: 24px; font-weight: 800; font-variant-numeric: tabular-nums; color: #fff; }
.kpi-sub { font-size: 12.5px; color: #94a3b8; margin-top: 2px; }

/* 区块通用卡片 */
.section { display: none; animation: fadeIn 0.2s ease; }
.section.active { display: block; }
@keyframes fadeIn { from { opacity: 0; transform: translateY(4px); } to { opacity: 1; transform: translateY(0); } }

.card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 22px 24px;
  margin-bottom: 20px;
  box-shadow: var(--shadow);
}
.card-head {
  display: flex; justify-content: space-between; align-items: flex-start;
  gap: 14px; flex-wrap: wrap; margin-bottom: 16px;
}
.card-title {
  margin: 0; font-size: 20px; font-weight: 800; color: var(--text);
  display: flex; align-items: center; gap: 8px;
}
.card-desc { margin: 4px 0 0; color: var(--muted); font-size: var(--fs-sm); }

/* 选校决策匹配器 */
.matcher-grid {
  display: grid; grid-template-columns: repeat(3, 1fr);
  gap: 16px; background: var(--surface-2);
  border: 1px solid var(--border); border-radius: 12px;
  padding: 18px; margin-bottom: 20px;
}
.matcher-group label.group-title {
  display: block; font-size: var(--fs-sm); font-weight: 700;
  color: var(--text); margin-bottom: 10px;
}
.chip-group { display: flex; flex-wrap: wrap; gap: 8px; }
.chip {
  padding: 7px 13px; border-radius: 8px;
  border: 1px solid var(--border-strong); background: var(--surface);
  color: var(--text-2); font-size: var(--fs-xs); font-weight: 600;
  cursor: pointer; transition: all 0.15s;
}
.chip:hover { border-color: var(--accent); color: var(--accent); }
.chip.active {
  background: var(--accent); color: #fff; border-color: var(--accent);
}

/* 推荐结果卡片网格 */
.rec-grid {
  display: grid; grid-template-columns: repeat(2, 1fr);
  gap: 16px;
}
.rec-card {
  border: 1px solid var(--border); border-radius: 13px;
  padding: 18px 20px; background: var(--surface);
  display: flex; flex-direction: column; gap: 10px;
  transition: transform 0.15s, box-shadow 0.15s;
  position: relative; overflow: hidden;
}
.rec-card:hover { transform: translateY(-2px); box-shadow: var(--shadow-lg); }
.rec-card::before {
  content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 5px;
  background: var(--school-color, var(--accent));
}
.rec-top {
  display: flex; justify-content: space-between; align-items: flex-start; gap: 10px;
}
.rec-school {
  font-size: var(--fs-xs); font-weight: 700; color: var(--school-color, var(--accent));
  display: flex; align-items: center; gap: 6px;
}
.rec-title { margin: 2px 0 0; font-size: 17px; font-weight: 800; color: var(--text); }
.tier-badge {
  padding: 4px 10px; border-radius: 999px; font-size: 12.5px; font-weight: 700;
  white-space: nowrap; border: 1px solid transparent;
}
.tier-best { background: var(--tier-best-bg); color: var(--tier-best-fg); border-color: var(--tier-best-bd); }
.tier-good { background: var(--tier-good-bg); color: var(--tier-good-fg); border-color: var(--tier-good-bd); }
.tier-dream { background: var(--tier-dream-bg); color: var(--tier-dream-fg); border-color: var(--tier-dream-bd); }
.tier-warn { background: var(--tier-warn-bg); color: var(--tier-warn-fg); border-color: var(--tier-warn-bd); }

.rec-metrics {
  display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px;
  background: var(--surface-2); border-radius: 9px; padding: 10px 12px;
}
.rm-item .rm-k { font-size: 12px; color: var(--muted); }
.rm-item .rm-v { font-size: 16px; font-weight: 800; color: var(--text); font-variant-numeric: tabular-nums; }
.rec-verdict { margin: 0; font-size: var(--fs-sm); color: var(--text-2); }
.tag-row { display: flex; flex-wrap: wrap; gap: 6px; }
.tag {
  background: #f1f5f9; color: #334155; border: 1px solid #e2e8f0;
  padding: 3px 9px; border-radius: 6px; font-size: 12.5px; font-weight: 600;
}
.tag-408 { background: #eef2ff; color: #3730a3; border-color: #c7d2fe; }

/* 四大梯队总览 */
.strategy-grid {
  display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px;
}
.strat-box {
  border-radius: 12px; padding: 16px; border: 1px solid var(--border);
  background: var(--surface-2);
}
.strat-box h3 { margin: 0 0 8px; font-size: 16px; display: flex; align-items: center; gap: 6px; }
.strat-box ul { margin: 0; padding-left: 18px; font-size: var(--fs-sm); color: var(--text-2); }
.strat-box li { margin-bottom: 6px; }

/* 可视化图表区域 */
.chart-wrap {
  width: 100%; overflow-x: auto; padding-bottom: 6px;
}
.chart-wrap svg { width: 100%; height: auto; display: block; min-width: 720px; }
.chart-legend {
  display: flex; flex-wrap: wrap; gap: 14px; margin-bottom: 12px;
  font-size: var(--fs-xs); font-weight: 600; color: var(--text-2);
}
.chart-legend span { display: inline-flex; align-items: center; gap: 6px; }
.tooltip-box {
  margin-top: 12px; padding: 14px 16px; border-radius: 10px;
  background: #f8fafc; border: 1px solid var(--border-strong);
  font-size: var(--fs-sm); color: var(--text);
  display: flex; justify-content: space-between; align-items: center; gap: 14px; flex-wrap: wrap;
}
.float-tip {
  position: fixed; z-index: 300; pointer-events: none;
  width: 370px; max-width: calc(100vw - 24px);
  background: rgba(255, 255, 255, 0.98);
  backdrop-filter: blur(8px);
  border: 1px solid var(--border-strong);
  border-top: 4px solid var(--accent);
  border-radius: 12px; padding: 14px 16px;
  box-shadow: 0 14px 36px rgba(15, 23, 42, 0.18);
  display: none; font-size: 13.5px; line-height: 1.5; color: var(--text);
}
.float-tip.show { display: block; }
.ft-head { display: flex; justify-content: space-between; align-items: flex-start; gap: 8px; margin-bottom: 6px; }
.ft-title { font-weight: 800; font-size: 15px; color: var(--text); line-height: 1.3; }
.ft-meta { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 8px; }
.ft-city {
  display: inline-flex; align-items: center; gap: 4px;
  background: #eff6ff; color: #1d4ed8; border: 1px solid #bfdbfe;
  padding: 2px 8px; border-radius: 6px; font-size: 12px; font-weight: 700;
}
.ft-years {
  display: grid; grid-template-columns: repeat(5, 1fr); gap: 5px;
  margin: 8px 0; background: #f8fafc; border: 1px solid #e2e8f0;
  border-radius: 8px; padding: 7px 6px; text-align: center;
}
.ft-y-k { font-size: 11px; color: var(--muted); font-weight: 700; }
.ft-y-v { font-size: 13px; font-weight: 800; color: var(--text); font-variant-numeric: tabular-nums; margin-top: 1px; }
.ft-y-v.empty { color: #94a3b8; font-weight: 500; font-size: 11.5px; }
.ft-verdict { font-size: 12.5px; color: var(--text-2); margin-top: 6px; border-top: 1px solid #f1f5f9; padding-top: 6px; }

/* 横向排行榜 */
.rank-list { display: flex; flex-direction: column; gap: 10px; }
.rank-row {
  display: grid; grid-template-columns: 270px 1fr 120px;
  align-items: center; gap: 14px;
  padding: 10px 14px; border-radius: 10px;
  background: var(--surface-2); border: 1px solid var(--border);
}
.rank-name { font-weight: 700; font-size: var(--fs-sm); color: var(--text); }
.rank-sub { font-size: 12.5px; color: var(--muted); }
.rank-bar-bg {
  height: 24px; background: #e2e8f0; border-radius: 999px; overflow: hidden;
  position: relative;
}
.rank-bar-fill {
  height: 100%; border-radius: 999px; transition: width 0.35s ease;
  display: flex; align-items: center; padding-left: 10px;
  color: #fff; font-size: 12.5px; font-weight: 700; white-space: nowrap;
}
.rank-val { text-align: right; font-weight: 800; font-size: 16px; font-variant-numeric: tabular-nums; }

/* 多专业 PK 对比器 */
.pk-selector {
  display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 16px;
}
.pk-pill {
  padding: 6px 12px; border-radius: 8px; border: 1px solid var(--border-strong);
  background: var(--surface); font-size: var(--fs-xs); font-weight: 600;
  cursor: pointer; display: inline-flex; align-items: center; gap: 6px;
}
.pk-pill.selected { background: #0f172a; color: #fff; border-color: #0f172a; }
.pk-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 18px; }
.pk-panel {
  border: 1px solid var(--border); border-radius: 12px; padding: 16px;
  background: var(--surface-2);
}
.pk-panel h3 { margin: 0 0 10px; font-size: 16px; }

/* 全量数据表（高可读版） */
.filter-bar {
  display: flex; flex-wrap: wrap; gap: 12px; align-items: flex-end;
  background: var(--surface-2); padding: 14px 16px; border-radius: 12px;
  border: 1px solid var(--border); margin-bottom: 16px;
}
.filter-item { display: flex; flex-direction: column; gap: 5px; }
.filter-item label { font-size: var(--fs-xs); font-weight: 700; color: var(--text-2); }
.filter-item select, .filter-item input {
  padding: 8px 12px; border-radius: 8px; border: 1px solid var(--border-strong);
  background: var(--surface); color: var(--text); font-size: var(--fs-sm);
  min-width: 150px;
}
.table-wrap {
  overflow-x: auto; border: 1px solid var(--border); border-radius: 12px;
}
table.data-table {
  width: 100%; border-collapse: collapse; font-size: var(--fs-sm);
  min-width: 980px; background: var(--surface);
}
table.data-table th, table.data-table td {
  padding: 12px 14px; border-bottom: 1px solid var(--border);
  text-align: left; vertical-align: middle;
}
table.data-table thead th {
  background: #f1f5f9; color: var(--text); font-weight: 800;
  position: sticky; top: 0; z-index: 2; white-space: nowrap;
}
table.data-table tbody tr:hover { background: #f8fafc; }
.num-cell { font-variant-numeric: tabular-nums; font-weight: 700; white-space: nowrap; }
.link-ext { color: var(--accent); text-decoration: none; font-weight: 600; }
.link-ext:hover { text-decoration: underline; }
.detail-row td { background: #f8fafc; padding: 14px 18px; }
.year-strip {
  display: grid; grid-template-columns: repeat(6, 1fr); gap: 8px; margin-top: 8px;
}
.year-cell {
  background: var(--surface); border: 1px solid var(--border); border-radius: 8px;
  padding: 8px 10px; text-align: center;
}
.year-cell .yc-y { font-size: 12px; color: var(--muted); font-weight: 700; }
.year-cell .yc-v { font-size: 15px; font-weight: 800; color: var(--text); margin-top: 2px; }
.year-cell .yc-s { font-size: 12px; color: var(--text-2); margin-top: 2px; }

/* 复习资料与真题中心 */
.hub-banner {
  background: linear-gradient(135deg, #eff6ff, #f5f3ff);
  border: 1px solid #c7d2fe; border-radius: 14px;
  padding: 18px 22px; margin-bottom: 20px;
  display: flex; justify-content: space-between; align-items: center; gap: 16px; flex-wrap: wrap;
}
.hub-grid { display: grid; grid-template-columns: 1fr; gap: 18px; }
.hub-card {
  background: var(--surface); border: 1px solid var(--border);
  border-radius: 14px; padding: 20px 22px; box-shadow: var(--shadow);
}
.hub-head {
  display: flex; justify-content: space-between; align-items: center;
  gap: 12px; flex-wrap: wrap; margin-bottom: 10px;
}
.hub-badge {
  background: #eef2ff; color: #3730a3; border: 1px solid #c7d2fe;
  padding: 4px 11px; border-radius: 999px; font-size: 12.5px; font-weight: 700;
}
.rec-books {
  background: var(--surface-2); border-radius: 10px; padding: 12px 16px;
  margin: 12px 0 16px; border: 1px solid var(--border);
}
.rec-books h4 { margin: 0 0 8px; font-size: var(--fs-sm); color: var(--text); }
.rec-books ul { margin: 0; padding-left: 20px; font-size: var(--fs-sm); color: var(--text-2); }
.rec-books li { margin-bottom: 4px; }

.slot-grid {
  display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px;
}
.slot-card {
  border: 1.5px dashed #94a3b8; border-radius: 11px;
  padding: 14px 16px; background: #f8fafc;
  display: flex; justify-content: space-between; align-items: center; gap: 12px;
  transition: all 0.15s;
}
.slot-card:hover { border-color: var(--accent); background: #eff6ff; }
.slot-card.uploaded { border-style: solid; border-color: #10b981; background: #ecfdf5; }
.slot-info { min-width: 0; }
.slot-title { font-weight: 700; font-size: var(--fs-sm); color: var(--text); }
.slot-meta { font-size: 12.5px; color: var(--muted); margin-top: 3px; display: flex; gap: 8px; flex-wrap: wrap; }
.slot-status {
  padding: 4px 10px; border-radius: 999px; font-size: 12px; font-weight: 700;
  white-space: nowrap; background: #e2e8f0; color: #475569;
}
.slot-card.uploaded .slot-status { background: #10b981; color: #fff; }
.slot-btn {
  padding: 6px 11px; border-radius: 8px; border: 1px solid var(--border-strong);
  background: var(--surface); color: var(--text); font-size: 12.5px; font-weight: 600;
  cursor: pointer; white-space: nowrap; text-decoration: none;
  display: inline-flex; align-items: center; gap: 5px;
}
.slot-btn:hover { border-color: var(--accent); color: var(--accent); background: var(--accent-soft); }
.slot-btn.primary { background: var(--accent); color: #fff; border-color: var(--accent); }
.slot-btn.primary:hover { background: #1e40af; color: #fff; }

.hub-toolbar {
  display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center;
  gap: 12px; margin-bottom: 18px;
}
.hub-search {
  padding: 9px 14px; border-radius: 10px; border: 1px solid var(--border-strong);
  background: var(--surface); color: var(--text); font-size: var(--fs-sm);
  min-width: 260px; flex: 1; max-width: 400px;
}
.file-grid {
  display: grid; grid-template-columns: repeat(2, 1fr); gap: 11px;
}
.file-card {
  border: 1px solid var(--border); border-radius: 11px;
  padding: 13px 15px; background: var(--surface-2);
  display: flex; justify-content: space-between; align-items: center; gap: 12px;
  transition: all 0.15s;
}
.file-card:hover { border-color: var(--accent); background: #f8fbff; box-shadow: 0 3px 10px rgba(29,78,216,0.06); }
.file-card.highlight { border-color: #93c5fd; background: #eff6ff; }
.file-main { min-width: 0; }
.file-name {
  font-weight: 700; font-size: var(--fs-sm); color: var(--text);
  overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
}
.file-sub { font-size: 12.5px; color: var(--muted); margin-top: 3px; display: flex; gap: 8px; flex-wrap: wrap; align-items: center; }
.file-actions { display: flex; gap: 6px; flex-shrink: 0; flex-wrap: wrap; }
.ext-badge {
  padding: 1px 6px; border-radius: 4px; font-size: 11.5px; font-weight: 700;
  background: #e2e8f0; color: #334155; text-transform: uppercase;
}
.ext-pdf { background: #fee2e2; color: #b91c1c; }
.ext-html { background: #dbeafe; color: #1d4ed8; }
.ext-csv { background: #d1fae5; color: #047857; }

/* 在线文档预览弹窗 */
.viewer-backdrop {
  position: fixed; inset: 0; z-index: 200;
  background: rgba(15, 23, 42, 0.72); backdrop-filter: blur(4px);
  display: none; align-items: center; justify-content: center; padding: 18px;
}
.viewer-backdrop.open { display: flex; }
.viewer-box {
  width: min(1200px, 96vw); height: min(88vh, 920px);
  background: var(--surface); border-radius: 16px;
  display: flex; flex-direction: column; overflow: hidden;
  box-shadow: 0 24px 60px rgba(0, 0, 0, 0.35);
}
.viewer-head {
  padding: 12px 18px; border-bottom: 1px solid var(--border);
  display: flex; justify-content: space-between; align-items: center; gap: 12px;
  background: var(--surface-2);
}
.viewer-title {
  font-weight: 800; font-size: 16px; color: var(--text);
  overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
}
.viewer-frame {
  flex: 1; width: 100%; border: 0; background: #e2e8f0;
}

.target-box {
  background: linear-gradient(135deg, #ecfdf5, #eff6ff);
  border: 1px solid #a7f3d0; border-left: 4px solid #059669;
  border-radius: 10px; padding: 12px 15px; margin: 10px 0 12px;
}
.target-box .tb-head {
  font-weight: 800; font-size: var(--fs-sm); color: #047857;
  display: flex; align-items: center; gap: 6px; margin-bottom: 4px;
}
.target-box .tb-tip { font-size: 13px; color: var(--text-2); margin: 0; }
.score-plan-grid {
  display: grid; grid-template-columns: 1.15fr 1fr; gap: 18px; margin-bottom: 20px;
}
.score-mini-table {
  width: 100%; border-collapse: collapse; font-size: 13.5px;
}
.score-mini-table th, .score-mini-table td {
  padding: 9px 10px; border-bottom: 1px solid var(--border); text-align: left;
}
.score-mini-table th { background: var(--surface-2); font-weight: 800; color: var(--text); white-space: nowrap; }
.score-mini-table td.num { text-align: center; font-weight: 800; font-variant-numeric: tabular-nums; }
@media (max-width: 960px) {
  .file-grid, .score-plan-grid { grid-template-columns: 1fr; }
}

.footer-note {
  margin-top: 28px; padding-top: 18px; border-top: 1px solid var(--border);
  font-size: var(--fs-xs); color: var(--muted); line-height: 1.7;
}

@media (max-width: 1024px) {
  .kpi-grid, .strategy-grid { grid-template-columns: repeat(2, 1fr); }
  .matcher-grid, .rec-grid, .pk-grid, .slot-grid { grid-template-columns: 1fr; }
}
@media (max-width: 680px) {
  .kpi-grid, .strategy-grid { grid-template-columns: 1fr; }
  .rank-row { grid-template-columns: 1fr; gap: 6px; }
  .year-strip { grid-template-columns: repeat(3, 1fr); }
  .hero { padding: 20px; }
  .card { padding: 16px; }
}
</style>
</head>
<body>

<header class="topbar">
  <div class="topbar-inner">
    <a class="brand" href="#top">
      <span class="brand-badge">
        <svg class="icon" viewBox="0 0 24 24"><path d="M22 10v6M2 10l10-5 10 5-10 5z"/><path d="M6 12v5c3 3 9 3 12 0v-5"/></svg>
      </span>
      <span>六校 AI 考研全景决策台</span>
    </a>

    <nav class="nav-tabs" aria-label="主导航">
      <button class="nav-btn active" data-tab="decision">
        <svg class="icon icon-sm" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><polygon points="16.24 7.76 14.12 14.12 7.76 16.24 9.88 9.88 16.24 7.76"/></svg>
        选校推荐决策
      </button>
      <button class="nav-btn" data-tab="charts">
        <svg class="icon icon-sm" viewBox="0 0 24 24"><line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/></svg>
        全景对比图表
      </button>
      <button class="nav-btn" data-tab="table">
        <svg class="icon icon-sm" viewBox="0 0 24 24"><rect x="3" y="3" width="18" height="18" rx="2"/><line x1="3" y1="9" x2="21" y2="9"/><line x1="9" y1="21" x2="9" y2="9"/></svg>
        六校全量数据表
      </button>
      <button class="nav-btn" data-tab="resources">
        <svg class="icon icon-sm" viewBox="0 0 24 24"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>
        复习资料与真题库
      </button>
    </nav>

    <div class="top-actions">
      <button class="tool-btn" id="btn-font" title="切换大字护眼模式">
        <svg class="icon icon-sm" viewBox="0 0 24 24"><polyline points="4 7 4 4 20 4 20 7"/><line x1="9" y1="20" x2="15" y2="20"/><line x1="12" y1="4" x2="12" y2="20"/></svg>
        <span>大字模式</span>
      </button>
      <button class="tool-btn" id="btn-share" title="复制页面分享说明">
        <svg class="icon icon-sm" viewBox="0 0 24 24"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><line x1="8.59" y1="13.51" x2="15.42" y2="17.49"/><line x1="15.41" y1="6.51" x2="8.59" y2="10.49"/></svg>
        <span id="share-text">共享网页</span>
      </button>
    </div>
  </div>
</header>

<main class="container" id="top">
  <!-- 首屏总览 -->
  <section class="hero">
    <div class="hero-top">
      <div>
        <h1>清北 + 华五四校 AI / 计算机考研历年全景对比与选校指南</h1>
        <p class="hero-sub">覆盖清华大学、北京大学、上海交通大学、复旦大学、浙江大学、中国科学技术大学 6 所顶尖高校，38 个核心专业方向（2022–2027 历年趋势与 408 统考全面梳理）。</p>
        <div class="hero-pills">
          <span class="school-pill"><i class="dot" style="background:#a78bfa"></i>清华大学（2027全面408）</span>
          <span class="school-pill"><i class="dot" style="background:#f87171"></i>北京大学（软微+深研+本部）</span>
          <span class="school-pill"><i class="dot" style="background:#60a5fa"></i>上海交通大学（计院扩招+AI特区）</span>
          <span class="school-pill"><i class="dot" style="background:#38bdf8"></i>复旦大学（300人22408大池）</span>
          <span class="school-pill"><i class="dot" style="background:#2dd4bf"></i>浙江大学（软院扩招+本部A+）</span>
          <span class="school-pill"><i class="dot" style="background:#818cf8"></i>中国科学技术大学（科软480人大池）</span>
        </div>
      </div>
    </div>

    <div class="kpi-grid">
      <div class="kpi-card">
        <div class="kpi-label">最大统考招生池（22408）</div>
        <div class="kpi-val">约 480 人</div>
        <div class="kpi-sub">中科大科软（2026院线回落至339分）</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">上海地区最大池（22408）</div>
        <div class="kpi-val">约 300 人</div>
        <div class="kpi-sub">复旦计算与智能创新学院电子信息专硕</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">清北最大统考池（11408）</div>
        <div class="kpi-val">225 人计划</div>
        <div class="kpi-sub">北大软微 01+02（2027大扩招 +55人）</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-label">2027 最大政策红利</div>
        <div class="kpi-val">清华全面 408</div>
        <div class="kpi-sub">清华深研计算机33人/AI 26人统一改考408</div>
      </div>
    </div>
  </section>

  <!-- ==================== TAB 1: 选校推荐决策 ==================== -->
  <section class="section active" id="sec-decision">
    <!-- 个性化匹配器 -->
    <div class="card">
      <div class="card-head">
        <div>
          <h2 class="card-title">
            <svg class="icon icon-lg" viewBox="0 0 24 24"><path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/></svg>
            第一步：根据你的条件，直接算出最值得报的学校与专业
          </h2>
          <p class="card-desc">选择你的数学路线、目标策略与意向城市，下方实时按综合上岸价值排序推荐。</p>
        </div>
      </div>

      <div class="matcher-grid">
        <div class="matcher-group">
          <label class="group-title">1. 你的数学与专业课路线</label>
          <div class="chip-group" data-filter="math">
            <button class="chip active" data-val="all">不限（数一/数二均可）</button>
            <button class="chip" data-val="数一">主攻 11408（数一+英一+408）</button>
            <button class="chip" data-val="数二">主攻 22408（数二+英二+408）</button>
          </div>
        </div>
        <div class="matcher-group">
          <label class="group-title">2. 你的报考核心策略</label>
          <div class="chip-group" data-filter="strategy">
            <button class="chip active" data-val="balanced">综合首选（名额+名气平衡）</button>
            <button class="chip" data-val="safe">求稳大池（名额优先、防爆冷）</button>
            <button class="chip" data-val="dream">顶配冲刺（清北/华五本部梦校）</button>
          </div>
        </div>
        <div class="matcher-group">
          <label class="group-title">3. 意向城市与就业圈</label>
          <div class="chip-group" data-filter="city">
            <button class="chip active" data-val="all">全国不限</button>
            <button class="chip" data-val="北京">北京</button>
            <button class="chip" data-val="上海">上海</button>
            <button class="chip" data-val="深圳">深圳</button>
            <button class="chip" data-val="江浙">杭州/宁波</button>
            <button class="chip" data-val="合肥">合肥/苏州</button>
          </div>
        </div>
      </div>

      <div class="rec-grid" id="rec-results"></div>
    </div>

    <!-- 四大梯队战略地图 -->
    <div class="card">
      <div class="card-head">
        <div>
          <h2 class="card-title">
            <svg class="icon icon-lg" viewBox="0 0 24 24"><polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/></svg>
            六校 AI 考研四大梯队战略结论（一句话避坑指南）
          </h2>
          <p class="card-desc">基于「统考可报规模 × 复试线水位 × 学科与大厂认可度」综合划分，直接帮你排除低性价比选项。</p>
        </div>
      </div>

      <div class="strategy-grid">
        <div class="strat-box" style="border-top:4px solid #047857">
          <h3 style="color:#047857">
            <svg class="icon icon-sm" viewBox="0 0 24 24"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>
            第一梯队：首选主力（大池稳健）
          </h3>
          <ul>
            <li><b>数二路线首选：</b>中科大科软（约480人，26线339）、复旦计算与智能专硕（约300人）</li>
            <li><b>数一路线首选：</b>上交计算机专硕（26扩至165人，复录比1.13）、北大软微 01+02（27计划225人）、浙大软院 AI/软工（85+125人）、清华深研计算机/AI（33/26人，27改408）</li>
          </ul>
        </div>
        <div class="strat-box" style="border-top:4px solid #1d4ed8">
          <h3 style="color:#1d4ed8">
            <svg class="icon icon-sm" viewBox="0 0 24 24"><polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/><polyline points="17 6 23 6 23 12"/></svg>
            第二梯队：高性价比信息差
          </h3>
          <ul>
            <li><b>中科大先研院（218）：</b>408 统考，2025 线仅 320–323 分，低门槛拿 C9 学历</li>
            <li><b>中科大 AI 与数据科学（229）：</b>新工科重点院系，11408 复试线友好</li>
            <li><b>北大深圳计算机/科学智能：</b>剩额 25 / 14 人，大湾区就业优势强</li>
            <li><b>清华深研大模型/AI赋能科学：</b>2027 刚改 408 或首招，存在窗口红利</li>
          </ul>
        </div>
        <div class="strat-box" style="border-top:4px solid #6d28d9">
          <h3 style="color:#6d28d9">
            <svg class="icon icon-sm" viewBox="0 0 24 24"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>
            第三梯队：顶配硬核冲刺
          </h3>
          <ul>
            <li><b>北大本部计算机：</b>剩额 19 人，2026 院线 340 分，实力派可冲</li>
            <li><b>清华本部计算机：</b>统招 13 人，2027 改 408 后预计极卷</li>
            <li><b>浙大本部计算机/专硕：</b>院线常年 375–385，高分段极度密集</li>
            <li><b>中科大计院（215）：</b>单科卡 408≥110 分，偏科慎入</li>
          </ul>
        </div>
        <div class="strat-box" style="border-top:4px solid #b91c1c">
          <h3 style="color:#b91c1c">
            <svg class="icon icon-sm" viewBox="0 0 24 24"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>
            第四梯队：极少名额慎报警示
          </h3>
          <ul>
            <li><b>上交 AI 学院学硕：</b>统考仅约 3 人（26 线 365）</li>
            <li><b>北大本部智能学院：</b>2026–2027 剩额缩至 4 人</li>
            <li><b>复旦计算机学硕：</b>统考仅约 6 人，绝大部分推免</li>
            <li><b>清华 GIX 智慧互联：</b>仅招 2 人；清华交叉信息无统招条目</li>
          </ul>
        </div>
      </div>
    </div>
  </section>

  <!-- ==================== TAB 2: 全景对比图表 ==================== -->
  <section class="section" id="sec-charts">
    <!-- 图表 1：四象限性价比气泡图 -->
    <div class="card">
      <div class="card-head">
        <div>
          <h2 class="card-title">
            <svg class="icon icon-lg" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><line x1="2" y1="12" x2="22" y2="12"/><line x1="12" y1="2" x2="12" y2="22"/></svg>
            图一：六校 AI 专业「统考名额 × 复试线」历年四象限性价比矩阵
          </h2>
          <p class="card-desc">默认展示<b>历年均分 + 上下波动区间（竖线越长说明大小年波动越大）</b>；可随时切换单年快照、开启 2024→2026 跨年位移轨迹箭头，或一键播放年份演变。</p>
        </div>
      </div>

      <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:10px;margin-bottom:10px;padding:12px 14px;background:var(--surface-2);border:1px solid var(--border);border-radius:11px;">
        <div class="chip-group" id="scatter-year-mode">
          <button class="chip active" data-mode="avg">历年均分 + 波动区间</button>
          <button class="chip" data-mode="2026">2026年</button>
          <button class="chip" data-mode="2025">2025年</button>
          <button class="chip" data-mode="2024">2024年</button>
          <button class="chip" data-mode="2023">2023年</button>
          <button class="chip" data-mode="2022">2022年</button>
          <button class="chip" data-mode="trajectory">2024→2026 位移轨迹</button>
        </div>
        <button class="tool-btn" id="btn-play-years" type="button">
          <svg class="icon icon-sm" viewBox="0 0 24 24"><polygon points="5 3 19 12 5 21 5 3"/></svg>
          <span>播放历年演变</span>
        </button>
      </div>

      <div class="chip-group" id="scatter-school-filter" style="margin-bottom:14px;">
        <button class="chip active" data-school="all">全部六校</button>
        <button class="chip" data-school="清华大学">仅看清华</button>
        <button class="chip" data-school="北京大学">仅看北大</button>
        <button class="chip" data-school="上海交通大学">仅看上交</button>
        <button class="chip" data-school="复旦大学">仅看复旦</button>
        <button class="chip" data-school="浙江大学">仅看浙大</button>
        <button class="chip" data-school="中国科学技术大学">仅看中科大</button>
      </div>
      <div class="chart-wrap" id="scatter-chart"></div>
      <div class="tooltip-box" id="scatter-info">
        <span>点击或将鼠标移至上方任意学校圆点，即可查看该专业的统考规模、复试线、考试科目与一句话点评。</span>
      </div>
    </div>

    <!-- 图表 2：统考规模排行榜 -->
    <div class="card">
      <div class="card-head">
        <div>
          <h2 class="card-title">
            <svg class="icon icon-lg" viewBox="0 0 24 24"><line x1="8" y1="6" x2="21" y2="6"/><line x1="8" y1="12" x2="21" y2="12"/><line x1="8" y1="18" x2="21" y2="18"/><line x1="3" y1="6" x2="3.01" y2="6"/><line x1="3" y1="12" x2="3.01" y2="12"/><line x1="3" y1="18" x2="3.01" y2="18"/></svg>
            图二：六校核心 AI/CS 专业「统考招生规模」横向排行榜
          </h2>
          <p class="card-desc">直观对比各校统考名额差距，支持按科目组合快速筛选。</p>
        </div>
        <div class="chip-group" id="rank-filter">
          <button class="chip active" data-val="all">全部核心项目</button>
          <button class="chip" data-val="11408">仅 11408（数一）</button>
          <button class="chip" data-val="22408">仅 22408（数二）</button>
        </div>
      </div>
      <div class="rank-list" id="rank-list"></div>
    </div>

    <!-- 图表 3：多专业历年趋势 PK 对比 -->
    <div class="card">
      <div class="card-head">
        <div>
          <h2 class="card-title">
            <svg class="icon icon-lg" viewBox="0 0 24 24"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>
            图三：自定义多专业 PK（2022–2027 历年招生名额 &amp; 复试线走势）
          </h2>
          <p class="card-desc">自由勾选 2–6 个你想对比的学校和专业，同屏直观对比历年扩招/缩招与分数线波动。</p>
        </div>
      </div>
      <div class="pk-selector" id="pk-selector"></div>
      <div class="pk-grid">
        <div class="pk-panel">
          <h3>历年统考计划 / 可报规模走势（人）</h3>
          <div class="chart-wrap" id="pk-quota-chart"></div>
        </div>
        <div class="pk-panel">
          <h3>历年院系复试线走势（分）</h3>
          <div class="chart-wrap" id="pk-line-chart"></div>
        </div>
      </div>
    </div>
  </section>

  <!-- ==================== TAB 3: 六校全量数据表 ==================== -->
  <section class="section" id="sec-table">
    <div class="card">
      <div class="card-head">
        <div>
          <h2 class="card-title">
            <svg class="icon icon-lg" viewBox="0 0 24 24"><rect x="3" y="3" width="18" height="18" rx="2"/><line x1="3" y1="9" x2="21" y2="9"/><line x1="9" y1="21" x2="9" y2="9"/></svg>
            六校全量专业历年招生数据总表（高可读大字版）
          </h2>
          <p class="card-desc">完整保留清北官方 PDF 原文链接，并融合上交、复旦、浙大、中科大已核口径。点击任意行可展开 2022–2027 完整 6 年数据明细。</p>
        </div>
      </div>

      <div class="filter-bar">
        <div class="filter-item">
          <label>选择学校</label>
          <select id="f-school">
            <option value="">全部六校（38项）</option>
            <option value="清华大学">清华大学</option>
            <option value="北京大学">北京大学</option>
            <option value="上海交通大学">上海交通大学</option>
            <option value="复旦大学">复旦大学</option>
            <option value="浙江大学">浙江大学</option>
            <option value="中国科学技术大学">中国科学技术大学</option>
          </select>
        </div>
        <div class="filter-item">
          <label>考试科目组合</label>
          <select id="f-exam">
            <option value="">全部科目</option>
            <option value="11408">11408（数一+英一+408）</option>
            <option value="22408">22408（数二+英二+408）</option>
            <option value="408">全部 408 专业</option>
            <option value="non408">非 408 / 自命题</option>
          </select>
        </div>
        <div class="filter-item">
          <label>推荐梯队</label>
          <select id="f-tier">
            <option value="">全部梯队</option>
            <option value="首选主力">首选主力</option>
            <option value="高性价比冲刺">高性价比冲刺</option>
            <option value="冲刺梦校">冲刺梦校</option>
            <option value="慎报/极少名额">慎报/极少名额</option>
          </select>
        </div>
        <div class="filter-item" style="flex:1; min-width:200px;">
          <label>关键字检索（院系 / 方向 / 备注）</label>
          <input type="text" id="f-kw" placeholder="如：大模型、深圳、软微、科软、复旦..." />
        </div>
      </div>

      <div style="margin-bottom:10px; font-size:var(--fs-sm); color:var(--muted);" id="table-count"></div>

      <div class="table-wrap">
        <table class="data-table">
          <thead>
            <tr>
              <th>学校与专业方向</th>
              <th>推荐梯队</th>
              <th>科目组合</th>
              <th>统考规模参考</th>
              <th>近期复试线</th>
              <th>地区 / 学位</th>
              <th>官方来源 / 明细</th>
            </tr>
          </thead>
          <tbody id="table-body"></tbody>
        </table>
      </div>
    </div>
  </section>

  <!-- ==================== TAB 4: 复习资料与真题库 ==================== -->
  <section class="section" id="sec-resources">
    <div class="hub-banner">
      <div>
        <h2 style="margin:0 0 6px; font-size:20px; display:flex; align-items:center; gap:8px;">
          <svg class="icon icon-lg" viewBox="0 0 24 24"><path d="M22 19a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h5l2 3h9a2 2 0 0 1 2 2z"/></svg>
          考研复习资料与历年真题共享中心（已接入 142 份真实资料）
        </h2>
        <p style="margin:0; font-size:var(--fs-sm); color:var(--text-2);">
          已完整接入 <b>408统考（2009–2025 真题+解析）、数学一（1987–2024）、英语一（1998–2026）、政治（2010–2025）、清华 826/912/914、北大 801–911</b> 及专题规划报告。点击任意文件可直接弹出大屏在线预览或下载。
        </p>
      </div>
      <div style="display:flex; gap:8px; flex-wrap:wrap;">
        <button class="tool-btn" id="btn-export-hub">
          <svg class="icon icon-sm" viewBox="0 0 24 24"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>
          导出资料清单 JSON
        </button>
      </div>
    </div>

    <!-- 六校拟录取均分 & 各科目标分拆解看板 -->
    <div class="score-plan-grid">
      <div class="card" style="margin-bottom:0;">
        <h3 style="margin:0 0 6px;font-size:17px;font-weight:800;display:flex;align-items:center;gap:7px;">
          <svg class="icon" viewBox="0 0 24 24"><path d="M12 20V10"/><path d="M18 20V4"/><path d="M6 20v-4"/></svg>
          330 / 350 / 370 / 390 / 410+ 五档各科目标分拆解
        </h3>
        <p style="margin:0 0 12px;font-size:13px;color:var(--muted);">政治 100 + 英语 100 + 数学 150 + 408 150 = 满分 500。下表按已核 24 个有公开复试线的专业统计过线数。</p>
        <div style="overflow-x:auto;">
          <table class="score-mini-table">
            <thead>
              <tr>
                <th>总分档</th>
                <th style="text-align:center;">408</th>
                <th style="text-align:center;">数学</th>
                <th style="text-align:center;">英语</th>
                <th style="text-align:center;">政治</th>
                <th>可过复试线数量与定位</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td><span class="tier-badge tag" style="background:#f1f5f9;color:#334155;">330 分档</span></td>
                <td class="num">95+</td>
                <td class="num">105+</td>
                <td class="num">68+</td>
                <td class="num">62+</td>
                <td>可过 <b>6 / 24</b> 个（中科大先研/AI院、北大本智、清华软专*等）</td>
              </tr>
              <tr>
                <td><span class="tier-badge tier-good">350 分档</span></td>
                <td class="num">105+</td>
                <td class="num">115+</td>
                <td class="num">70+</td>
                <td class="num">64+</td>
                <td>可过 <b>11 / 24</b> 个（近半数！解锁科软、北大本计/深计等）</td>
              </tr>
              <tr>
                <td><span class="tier-badge tier-good" style="background:#dbeafe;color:#1e40af;">370 分档</span></td>
                <td class="num">115+</td>
                <td class="num">122+</td>
                <td class="num">73+</td>
                <td class="num">65+</td>
                <td>可过 <b>18 / 24</b> 个（3/4 过线！解锁上交全系、中科大计院等）</td>
              </tr>
              <tr>
                <td><span class="tier-badge tier-best">390 分档</span></td>
                <td class="num">122+</td>
                <td class="num">130+</td>
                <td class="num">76+</td>
                <td class="num">68+</td>
                <td><b>24 / 24 全过线</b>！进入软微(86%录)/复旦/浙大/上交稳录区</td>
              </tr>
              <tr>
                <td><span class="tier-badge tier-dream">410+ 冲刺</span></td>
                <td class="num">128+</td>
                <td class="num">138+</td>
                <td class="num">80+</td>
                <td class="num">72+</td>
                <td>清北本部 / 浙大本部 / 软微近零淘汰绝对安全区</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <div class="card" style="margin-bottom:0;">
        <h3 style="margin:0 0 6px;font-size:17px;font-weight:800;display:flex;align-items:center;gap:7px;">
          <svg class="icon" viewBox="0 0 24 24"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>
          复试线 vs 拟录取均分（安全垫参考）
        </h3>
        <p style="margin:0 0 12px;font-size:13px;color:var(--muted);">复试线仅是入场券，顶尖名校拟录取均分通常比复试线高 <b>15–45 分</b>（压线进复试淘汰率高）。</p>
        <div style="overflow-x:auto;">
          <table class="score-mini-table">
            <thead>
              <tr>
                <th>代表院校与专业</th>
                <th style="text-align:center;">近期复试线</th>
                <th style="text-align:center;">拟录取均分参考</th>
              </tr>
            </thead>
            <tbody>
              <tr><td><b>北大软微·01+02</b>（408）</td><td class="num">378</td><td class="num" style="color:#b91c1c;">约 395–400分</td></tr>
              <tr><td><b>北大深圳·计算机</b>（408）</td><td class="num">347</td><td class="num" style="color:#b91c1c;">约 393.6分</td></tr>
              <tr><td><b>清华求真·数学与AI</b>（408）</td><td class="num">348</td><td class="num" style="color:#6d28d9;">约 407分</td></tr>
              <tr><td><b>浙大计算机/软院</b>（408）</td><td class="num">373–382</td><td class="num" style="color:#0f766e;">约 385–400分</td></tr>
              <tr><td><b>上交计算机专硕</b>（11408）</td><td class="num">360+</td><td class="num" style="color:#1d4ed8;">约 375–385分</td></tr>
              <tr><td><b>复旦计算与智能专硕</b>（22408）</td><td class="num">343→371</td><td class="num" style="color:#0284c7;">约 370–385分</td></tr>
              <tr><td><b>中科大科软</b>（22408）</td><td class="num">339–370</td><td class="num" style="color:#4338ca;">约 360–370分</td></tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- 动态分数段过线测算器 -->
    <div class="card" style="margin-bottom:20px;">
      <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px;margin-bottom:12px;">
        <div>
          <h3 style="margin:0 0 4px;font-size:17px;font-weight:800;display:flex;align-items:center;gap:7px;">
            <svg class="icon" viewBox="0 0 24 24"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>
            按分数查可进复试院校：330 / 350 / 370 / 390 分能过哪些学校？
          </h3>
          <p style="margin:0;font-size:13px;color:var(--muted);">点击档位按钮或拖动滑块，基于已收录 24 个有公开复试线的专业实时列出可过复试线名单（带 * 的清华项目往年为自命题，2027 改 408 后预计上浮）。</p>
        </div>
        <div class="chip-group" id="score-pass-btns">
          <button class="chip" data-score="330">330 分</button>
          <button class="chip active" data-score="350">350 分</button>
          <button class="chip" data-score="370">370 分</button>
          <button class="chip" data-score="390">390 分</button>
        </div>
      </div>
      <div style="display:flex;align-items:center;gap:14px;margin-bottom:14px;flex-wrap:wrap;">
        <label style="font-size:13.5px;font-weight:700;color:var(--text);">自定义模拟总分：<b id="pass-score-val" style="color:var(--accent);font-size:18px;">350</b> 分</label>
        <input type="range" id="pass-score-slider" min="320" max="410" step="1" value="350" style="flex:1;min-width:200px;max-width:360px;accent-color:var(--accent);" />
        <span id="pass-score-summary" style="font-size:14px;font-weight:700;color:#047857;"></span>
      </div>
      <div id="pass-score-list" style="display:flex;flex-wrap:wrap;gap:8px;"></div>
    </div>

    <div class="hub-toolbar">
      <div class="chip-group" id="hub-cat-filter">
        <button class="chip active" data-cat="all">全部资料</button>
        <button class="chip" data-cat="408统考">408统考 (34)</button>
        <button class="chip" data-cat="数学一">数学一 (38)</button>
        <button class="chip" data-cat="英语一">英语一 (31)</button>
        <button class="chip" data-cat="政治">政治 (12)</button>
        <button class="chip" data-cat="清北自命题">清北自命题 (21)</button>
        <button class="chip" data-cat="专题报告与数据">专题报告 (6)</button>
        <button class="chip" data-cat="待补充占位">待补充占位</button>
      </div>
      <input type="text" class="hub-search" id="hub-search" placeholder="搜索真题（如：2025、826、书签、解析...）" />
    </div>

    <div class="hub-grid" id="study-hub-root"></div>
  </section>

  <!-- 悬浮详情浮窗（跟随圆点） -->
  <div class="float-tip" id="scatter-float-tip" role="tooltip"></div>

  <!-- 在线文档预览弹窗 -->
  <div class="viewer-backdrop" id="doc-viewer" role="dialog" aria-modal="true" aria-label="文档在线预览">
    <div class="viewer-box">
      <div class="viewer-head">
        <div class="viewer-title" id="viewer-title">文档预览</div>
        <div style="display:flex; gap:8px; flex-shrink:0;">
          <a class="slot-btn" id="viewer-open" href="#" target="_blank" rel="noopener">新窗口打开</a>
          <a class="slot-btn" id="viewer-download" href="#" download>下载文件</a>
          <button class="slot-btn primary" id="viewer-close" type="button">关闭 (ESC)</button>
        </div>
      </div>
      <iframe class="viewer-frame" id="viewer-frame" title="真题在线预览"></iframe>
    </div>
  </div>

  <footer class="footer-note">
    <div><b>数据口径与免责说明：</b>清北 2022–2027 数据继承自已核官方硕士招生专业目录与院系复试通知（北大计划含拟推免，剩额 = 计划 − 拟推免；清华目录为统招计划）。上海交通大学、复旦大学、浙江大学、中国科学技术大学数据结合 2024–2026 官方复试基本线、院系复试细则与统考实录口径整理；标注“参考/约”的条目请以各校研招网每年 9 月发布的最新专业目录为准。</div>
    <div>本网页为完全独立单文件（零外部依赖），可直接发送给研友共享，电脑与手机浏览器均可直接打开查看。</div>
  </footer>
</main>

<script id="all-data" type="application/json">__ALL_DATA_JSON__</script>
<script id="study-hub-data" type="application/json">__STUDY_HUB_JSON__</script>

<script>
'use strict';

const DATA = JSON.parse(document.getElementById('all-data').textContent);
const HUB = JSON.parse(document.getElementById('study-hub-data').textContent);

const SCHOOL_COLORS = {
  '清华大学': '#6d28d9',
  '北京大学': '#b91c1c',
  '上海交通大学': '#1d4ed8',
  '复旦大学': '#0284c7',
  '浙江大学': '#0f766e',
  '中国科学技术大学': '#4338ca'
};

const TIER_CLASS = {
  '首选主力': 'tier-best',
  '高性价比冲刺': 'tier-good',
  '冲刺梦校': 'tier-dream',
  '慎报/极少名额': 'tier-warn',
  '参考对照': 'tag'
};

const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));

// ================= 1. 顶部导航与大字模式 =================
document.querySelectorAll('.nav-btn').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('.nav-btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    const tab = btn.dataset.tab;
    document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
    document.getElementById('sec-' + tab).classList.add('active');
    if (tab === 'charts') {
      renderScatter();
      renderRank();
      renderPK();
    }
  });
});

document.getElementById('btn-font').addEventListener('click', function() {
  document.body.classList.toggle('large-text');
  this.classList.toggle('active');
  this.querySelector('span').textContent = document.body.classList.contains('large-text') ? '恢复标准字号' : '大字模式';
});

document.getElementById('btn-share').addEventListener('click', () => {
  const txt = '清北+华五（上交/复旦/浙大/中科大）AI考研全景对比与选校指南：本文件为独立单页 HTML，直接发送文件或托管至 GitHub Pages / 静态空间即可共享查看。';
  if (navigator.clipboard) {
    navigator.clipboard.writeText(txt).then(() => {
      const el = document.getElementById('share-text');
      el.textContent = '已复制共享说明';
      setTimeout(() => el.textContent = '共享网页', 2000);
    });
  } else {
    alert(txt);
  }
});

// ================= 2. 选校决策匹配器 =================
const matcherState = { math: 'all', strategy: 'balanced', city: 'all' };

document.querySelectorAll('.matcher-group .chip').forEach(ch => {
  ch.addEventListener('click', () => {
    const grp = ch.closest('.chip-group');
    grp.querySelectorAll('.chip').forEach(c => c.classList.remove('active'));
    ch.classList.add('active');
    matcherState[grp.dataset.filter] = ch.dataset.val;
    renderRecommendations();
  });
});

function matchCity(itemCity, filterCity) {
  if (filterCity === 'all') return true;
  if (filterCity === '江浙') return itemCity.includes('杭州') || itemCity.includes('宁波');
  if (filterCity === '合肥') return itemCity.includes('合肥') || itemCity.includes('苏州');
  return itemCity.includes(filterCity);
}

function scoreItem(it) {
  const m = it.meta || {};
  if (m.tier === '参考对照') return -999;
  let score = 0;
  // 梯队基础分
  if (m.tier === '首选主力') score += 45;
  else if (m.tier === '高性价比冲刺') score += 34;
  else if (m.tier === '冲刺梦校') score += 26;
  else if (m.tier === '慎报/极少名额') score -= 15;

  const q = m.quotaEst || 0;
  const line = m.refLine || 365;

  if (matcherState.strategy === 'safe') {
    score += Math.min(45, Math.log10(q + 1) * 18);
    if (line <= 350) score += 16;
    if (q < 10) score -= 35;
  } else if (matcherState.strategy === 'dream') {
    if (it.school === '清华大学' || it.school === '北京大学') score += 26;
    if (m.tier === '冲刺梦校') score += 22;
    if (m.degree.includes('学硕')) score += 8;
  } else {
    // balanced
    score += Math.min(30, Math.log10(q + 1) * 12);
    if (line <= 355) score += 8;
  }
  return score;
}

function renderRecommendations() {
  const list = DATA.filter(it => {
    const m = it.meta || {};
    if (m.tier === '参考对照') return false;
    if (matcherState.math !== 'all') {
      if (!m.math || !m.math.includes(matcherState.math)) return false;
    }
    if (!matchCity(m.city || '', matcherState.city)) return false;
    return true;
  }).sort((a, b) => scoreItem(b) - scoreItem(a));

  const root = document.getElementById('rec-results');
  if (!list.length) {
    root.innerHTML = '<div style="grid-column:1/-1;padding:24px;text-align:center;color:var(--muted);">当前筛选条件下暂无匹配专业，请放宽数学路线或城市条件。</div>';
    return;
  }

  root.innerHTML = list.slice(0, 10).map((it, idx) => {
    const m = it.meta;
    const sc = SCHOOL_COLORS[it.school] || '#1d4ed8';
    const tcls = TIER_CLASS[m.tier] || 'tag';
    return `
      <div class="rec-card" style="--school-color:${sc}">
        <div class="rec-top">
          <div>
            <div class="rec-school">
              <i class="dot" style="background:${sc}"></i>
              <span>${esc(it.school)} · ${esc(m.city)} · ${esc(m.degree)}</span>
            </div>
            <h3 class="rec-title">${idx + 1}. ${esc(it.label)}</h3>
          </div>
          <span class="tier-badge ${tcls}">${esc(m.tier)}</span>
        </div>
        <div class="rec-metrics">
          <div class="rm-item">
            <div class="rm-k">统考可报规模</div>
            <div class="rm-v">${esc(m.quotaNote || '见明细')}</div>
          </div>
          <div class="rm-item">
            <div class="rm-k">参考复试线</div>
            <div class="rm-v">${m.refLine ? m.refLine + '分' : '待核'} <span style="font-size:12px;font-weight:500;color:var(--muted)">${esc(m.refLineYear || '')}</span></div>
          </div>
          <div class="rm-item">
            <div class="rm-k">初试科目</div>
            <div class="rm-v">${esc(m.examCombo)}</div>
          </div>
        </div>
        <p class="rec-verdict">${esc(m.verdict)}</p>
        <div class="tag-row">
          ${(m.tags || []).map(t => `<span class="tag ${t.includes('408') ? 'tag-408' : ''}">${esc(t)}</span>`).join('')}
        </div>
      </div>
    `;
  }).join('');
}

// ================= 3. 四象限散点图（零重叠短标 + 单校高亮 + 引导线） =================
const SHORT_NAMES = {
  '中科大科软·软件工程专硕': '中科大科软',
  '复旦计算与智能·电子信息专硕': '复旦AI专硕',
  '上交计算机·电子信息专硕': '上交计专',
  '北大软微·01+02': '北大软微',
  '浙大软院·电子信息软件工程': '浙大软工',
  '浙大软院·电子信息人工智能': '浙大软AI',
  '中科大先研院·电子信息AI与计算机': '中科大先研',
  '浙大计算机本部·电子信息专硕': '浙大本专',
  '中科大计算机学院·计算机与电子信息': '中科大计院',
  '复旦智能机器人·电子信息专硕': '复旦具身AI',
  '中科大人工智能与数据科学学院': '中科大AI院',
  '清华深研·计算机技术': '清华深计',
  '清华深研·人工智能': '清华深AI',
  '北大深圳·计算机': '北大深计',
  '北大本部·计算机': '北大本计',
  '北大数科院·S145300大数据': '北大数院',
  '浙大计算机本部·计算机学硕': '浙大本学',
  '清华深研·大数据': '清华深大数',
  '清华深研·大模型': '清华大模型',
  '上交AI学院·电子信息专硕': '上交AI专',
  '北大深圳·科学智能': '北大深智',
  '清华本部·计算机': '清华本计',
  '清华网研院·网络空间安全': '清华网研',
  '清华求真·数学与人工智能': '清华求真',
  '清华软件·专业学位': '清华软专',
  '北大机械·085500（数二+408）': '北大机械408',
  '清华深研·AI赋能科学': '清华AI4S',
  '上交计算机·计算机学硕': '上交计学',
  '复旦计算与智能·计算机学硕': '复旦计学',
  '北大本部·智能': '北大本智',
  '上交AI学院·计算机学硕': '上交AI学'
};

let scatterSchoolFilter = 'all';
let scatterYearMode = 'avg'; // 'avg' | '2022'..'2026' | 'trajectory'
let playTimer = null;

document.querySelectorAll('#scatter-school-filter .chip').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('#scatter-school-filter .chip').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    scatterSchoolFilter = btn.dataset.school;
    renderScatter();
  });
});

document.querySelectorAll('#scatter-year-mode .chip').forEach(btn => {
  btn.addEventListener('click', () => {
    if (playTimer) { clearInterval(playTimer); playTimer = null; updatePlayBtn(false); }
    document.querySelectorAll('#scatter-year-mode .chip').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    scatterYearMode = btn.dataset.mode;
    renderScatter();
  });
});

function updatePlayBtn(playing) {
  const btn = document.getElementById('btn-play-years');
  if (!btn) return;
  btn.classList.toggle('active', playing);
  btn.querySelector('span').textContent = playing ? '停止播放' : '播放历年演变';
}

document.getElementById('btn-play-years').addEventListener('click', () => {
  if (playTimer) {
    clearInterval(playTimer);
    playTimer = null;
    updatePlayBtn(false);
    return;
  }
  const seq = ['2022', '2023', '2024', '2025', '2026', 'avg'];
  let step = 0;
  updatePlayBtn(true);
  const tick = () => {
    const mode = seq[step];
    scatterYearMode = mode;
    document.querySelectorAll('#scatter-year-mode .chip').forEach(b => {
      b.classList.toggle('active', b.dataset.mode === mode);
    });
    renderScatter();
    step++;
    if (step >= seq.length) {
      clearInterval(playTimer);
      playTimer = null;
      updatePlayBtn(false);
    }
  };
  tick();
  playTimer = setInterval(tick, 1400);
});

function getYearMetricVal(it, key, year) {
  const m = (it.metrics || []).find(x => x.key === key);
  if (!m) return null;
  const c = (m.values || []).find(v => v.year === year);
  return (c && typeof c.value === 'number') ? c.value : null;
}

function getQuotaForYear(it, year) {
  if (it.school === '北京大学') {
    const left = getYearMetricVal(it, 'left_num', year);
    if (left !== null) return left;
  }
  const plan = getYearMetricVal(it, 'plan_num', year);
  if (plan !== null) return plan;
  return it.meta?.quotaEst || null;
}

function getLineHistory(it) {
  const yrs = [2022, 2023, 2024, 2025, 2026];
  const hist = [];
  yrs.forEach(y => {
    const v = getYearMetricVal(it, 'line', y);
    if (v !== null) hist.push({ year: y, val: v });
  });
  return hist;
}

function renderScatter() {
  const basePts = DATA.filter(it => it.meta && it.meta.quotaEst && it.meta.tier !== '参考对照');
  const filteredBase = scatterSchoolFilter === 'all' ? basePts : basePts.filter(it => it.school === scatterSchoolFilter);

  const isSingleYear = /^\d{4}$/.test(scatterYearMode);
  const selYear = isSingleYear ? Number(scatterYearMode) : null;

  // 根据当前年份模式构造有效散点
  const pts = [];
  filteredBase.forEach(it => {
    const hist = getLineHistory(it);
    if (isSingleYear) {
      const yLine = getYearMetricVal(it, 'line', selYear);
      const yQuota = getQuotaForYear(it, selYear);
      if (yLine !== null && yQuota !== null) {
        pts.push({ it, q: yQuota, line: yLine, hist, modeLabel: `${selYear}年实线` });
      }
    } else if (scatterYearMode === 'trajectory') {
      // 至少需要两个不同年份的真实复试线来画位移箭头（优先 2024→2026，否则取最早→最新）
      if (hist.length >= 2) {
        const startRec = hist.find(h => h.year === 2024) || hist[0];
        const endRec = hist[hist.length - 1];
        if (startRec.year !== endRec.year) {
          const qStart = getQuotaForYear(it, startRec.year) || it.meta.quotaEst;
          const qEnd = getQuotaForYear(it, endRec.year) || it.meta.quotaEst;
          pts.push({
            it, q: qEnd, line: endRec.val,
            qStart, lineStart: startRec.val, startYear: startRec.year, endYear: endRec.year,
            hist, modeLabel: `${startRec.year}→${endRec.year}位移`
          });
        }
      }
    } else {
      // 'avg' 模式：有历年实线的取历年均分 + min/max 波动区间；无实线的保留参考估线（空心虚线边框）
      if (hist.length > 0) {
        const vals = hist.map(h => h.val);
        const avg = Math.round(vals.reduce((a, b) => a + b, 0) / vals.length);
        pts.push({
          it, q: it.meta.quotaEst, line: avg,
          minLine: Math.min(...vals), maxLine: Math.max(...vals),
          hist, isEst: false, modeLabel: `${hist.length}年均分`
        });
      } else if (it.meta.refLine) {
        pts.push({
          it, q: it.meta.quotaEst, line: it.meta.refLine,
          minLine: null, maxLine: null,
          hist: [], isEst: true, modeLabel: '参考估线(无公开历年线)'
        });
      }
    }
  });

  const W = 1120, H = 648;
  const pad = { l: 92, r: 64, t: 54, b: 78 };
  const plotW = W - pad.l - pad.r;
  const plotH = H - pad.t - pad.b;

  const xMin = Math.log10(2), xMax = Math.log10(680);
  const xOf = q => pad.l + ((Math.log10(Math.max(2, q)) - xMin) / (xMax - xMin)) * plotW;

  const yMin = 305, yMax = 395;
  const yOf = v => pad.t + plotH - ((v - yMin) / (yMax - yMin)) * plotH;

  const midX = xOf(25);
  const midY = yOf(360);

  let svg = `<svg viewBox="0 0 ${W} ${H}" style="min-width:780px;" role="img" aria-label="统考名额与复试线历年四象限性价比矩阵">`;
  svg += `<defs><marker id="arrowHead" markerWidth="8" markerHeight="8" refX="6" refY="3.5" orient="auto"><polygon points="0 0, 7 3.5, 0 7" fill="#475569" opacity="0.75"/></marker></defs>`;

  // 四象限底色
  svg += `<rect x="${midX}" y="${midY}" width="${pad.l + plotW - midX}" height="${pad.t + plotH - midY}" fill="#ecfdf5" opacity="0.78"/>`;
  svg += `<rect x="${midX}" y="${pad.t}" width="${pad.l + plotW - midX}" height="${midY - pad.t}" fill="#eff6ff" opacity="0.6"/>`;
  svg += `<rect x="${pad.l}" y="${pad.t}" width="${midX - pad.l}" height="${midY - pad.t}" fill="#fef2f2" opacity="0.58"/>`;
  svg += `<rect x="${pad.l}" y="${midY}" width="${midX - pad.l}" height="${pad.t + plotH - midY}" fill="#f8fafc" opacity="0.88"/>`;

  // 当前模式大水印徽章
  const modeTitle = isSingleYear
    ? `${selYear} 年单年真实快照（仅显示当年已公开复试线的 ${pts.length} 个专业）`
    : (scatterYearMode === 'trajectory'
      ? `跨年位移轨迹（空心圆为起点年份 → 箭头指向最新年份，往右下移动 = 扩招且降分）`
      : `历年均分 + 波动区间（上下竖线代表 2022–2026 最高/最低分极差，空心虚线圆为暂无公开历年线）`);
  svg += `<text x="${pad.l}" y="26" font-size="13.5" font-weight="800" fill="#1e3a8a">${esc(modeTitle)}</text>`;

  // 象限水印标题
  svg += `<text x="${pad.l + plotW - 14}" y="${pad.t + plotH - 14}" text-anchor="end" font-size="14" font-weight="800" fill="#047857">黄金甜蜜区（名额大 + 分数相对友好）</text>`;
  svg += `<text x="${pad.l + plotW - 14}" y="${pad.t + 22}" text-anchor="end" font-size="14" font-weight="800" fill="#1d4ed8">热门主力高分区（名额大但分数卷）</text>`;
  svg += `<text x="${pad.l + 14}" y="${pad.t + 22}" text-anchor="start" font-size="14" font-weight="800" fill="#b91c1c">地狱卷王区（名额极少 + 高分竞争）</text>`;
  svg += `<text x="${pad.l + 14}" y="${pad.t + plotH - 14}" text-anchor="start" font-size="14" font-weight="800" fill="#475569">小众信息差区（名额少但门槛适中）</text>`;

  // 网格线与完整坐标刻度
  [320, 340, 360, 380].forEach(v => {
    const y = yOf(v);
    svg += `<line x1="${pad.l}" y1="${y}" x2="${pad.l + plotW}" y2="${y}" stroke="#cbd5e1" stroke-dasharray="4 4"/>`;
    svg += `<text x="${pad.l - 12}" y="${y + 5}" text-anchor="end" font-size="13.5" fill="#334155" font-weight="700">${v}分</text>`;
  });
  [3, 10, 25, 60, 150, 300, 500].forEach(q => {
    const x = xOf(q);
    svg += `<line x1="${x}" y1="${pad.t}" x2="${x}" y2="${pad.t + plotH}" stroke="#cbd5e1" stroke-dasharray="4 4"/>`;
    svg += `<text x="${x}" y="${pad.t + plotH + 24}" text-anchor="middle" font-size="13.5" fill="#334155" font-weight="700">${q}人</text>`;
  });

  // 象限中轴线
  svg += `<line x1="${midX}" y1="${pad.t}" x2="${midX}" y2="${pad.t + plotH}" stroke="#64748b" stroke-width="1.5"/>`;
  svg += `<line x1="${pad.l}" y1="${midY}" x2="${pad.l + plotW}" y2="${midY}" stroke="#64748b" stroke-width="1.5"/>`;

  // 坐标轴标题（留足底部空间绝不裁切）
  const yAxisTitle = isSingleYear ? `${selYear}年复试线（分）` : (scatterYearMode === 'trajectory' ? '复试线跨年变化（分）' : '历年平均复试线与波动区间（分）');
  svg += `<text x="${pad.l + plotW / 2}" y="${H - 18}" text-anchor="middle" font-size="14" font-weight="800" fill="#0f172a">统考可报规模（人数，对数刻度，越靠右名额越大）</text>`;
  svg += `<text x="24" y="${pad.t + plotH / 2}" text-anchor="middle" font-size="14" font-weight="800" fill="#0f172a" transform="rotate(-90 24 ${pad.t + plotH / 2})">${esc(yAxisTitle)}</text>`;

  if (!pts.length) {
    svg += `<text x="${pad.l + plotW / 2}" y="${pad.t + plotH / 2}" text-anchor="middle" font-size="16" font-weight="700" fill="#64748b">当前筛选年份暂无已公开复试线的专业数据，请切换其他年份或选择「历年均分」</text>`;
    svg += '</svg>';
    document.getElementById('scatter-chart').innerHTML = svg;
    return;
  }

  const LABEL_INIT = {
    '北大软微': [0, -24],
    '上交计专': [16, 28],
    '清华深计': [26, -24],
    '清华深AI': [-8, -32],
    '北大深计': [0, 26],
    '复旦具身AI': [10, -24],
    '北大数院': [-42, -4],
    '清华深大数': [42, -4],
    '北大深智': [-46, 2],
    '清华大模型': [2, -26],
    '上交AI专': [-54, 4],
    '北大机械408': [0, 22],
    '清华AI4S': [0, -22],
    '清华软专': [0, -24],
    '清华网研': [34, -18],
    '清华求真': [32, 16],
    '上交计学': [-30, -20],
    '复旦计学': [-32, 16]
  };

  const nodes = pts.map((p, i) => {
    const it = p.it;
    const x = xOf(p.q);
    const y = yOf(p.line);
    const r = Math.max(7, Math.min(18, 5.5 + Math.log10(p.q + 1) * 4.5));
    const baseName = SHORT_NAMES[it.id] || it.id.slice(0, 6);
    const label = isSingleYear ? `${baseName} ${p.line}` : baseName;
    const lw = label.length * 10.6 + 14;
    const lh = 20;
    const preset = LABEL_INIT[baseName];
    return {
      i, p, it, x, y, r, label, baseName, lw, lh,
      lx: x + (preset ? preset[0] : 0),
      ly: y + (preset ? preset[1] : -(r + 16))
    };
  });

  for (let iter = 0; iter < 220; iter++) {
    for (let a = 0; a < nodes.length; a++) {
      for (let b = a + 1; b < nodes.length; b++) {
        const na = nodes[a], nb = nodes[b];
        const minDx = (na.lw + nb.lw) * 0.5 + 8;
        const minDy = (na.lh + nb.lh) * 0.5 + 6;
        const dx = nb.lx - na.lx;
        const dy = nb.ly - na.ly;
        if (Math.abs(dx) < minDx && Math.abs(dy) < minDy) {
          const ovX = minDx - Math.abs(dx);
          const ovY = minDy - Math.abs(dy);
          if (ovY <= ovX) {
            const push = ovY * 0.55;
            if (dy >= 0) { na.ly -= push; nb.ly += push; }
            else { na.ly += push; nb.ly -= push; }
          } else {
            const push = ovX * 0.55;
            if (dx >= 0) { na.lx -= push; nb.lx += push; }
            else { na.lx += push; nb.lx -= push; }
          }
        }
      }
    }
    for (let a = 0; a < nodes.length; a++) {
      const na = nodes[a];
      for (let b = 0; b < nodes.length; b++) {
        const nb = nodes[b];
        const minDx = na.lw * 0.5 + nb.r + 7;
        const minDy = na.lh * 0.5 + nb.r + 7;
        const dx = na.lx - nb.x;
        const dy = na.ly - nb.y;
        if (Math.abs(dx) < minDx && Math.abs(dy) < minDy) {
          const ovX = minDx - Math.abs(dx);
          const ovY = minDy - Math.abs(dy);
          if (ovY <= ovX) {
            na.ly += (dy >= 0 ? ovY * 0.7 : -ovY * 0.7);
          } else {
            na.lx += (dx >= 0 ? ovX * 0.7 : -ovX * 0.7);
          }
        }
      }
      if (iter < 120) {
        const preset = LABEL_INIT[na.baseName];
        const tx = na.x + (preset ? preset[0] : 0);
        const ty = na.y + (preset ? preset[1] : -(na.r + 16));
        na.lx += (tx - na.lx) * 0.025;
        na.ly += (ty - na.ly) * 0.025;
      }
      na.lx = Math.max(pad.l + na.lw / 2 + 4, Math.min(pad.l + plotW - na.lw / 2 - 4, na.lx));
      na.ly = Math.max(pad.t + 38, Math.min(pad.t + plotH - 36, na.ly));
    }
  }

  // 图层 1：历年均分模式下的“上下波动范围棒” 或 轨迹模式下的“位移箭头”
  if (scatterYearMode === 'avg') {
    nodes.forEach(n => {
      if (n.p.minLine !== null && n.p.maxLine !== null && n.p.maxLine > n.p.minLine) {
        const col = SCHOOL_COLORS[n.it.school] || '#1d4ed8';
        const yTop = yOf(n.p.maxLine);
        const yBot = yOf(n.p.minLine);
        svg += `<line x1="${n.x}" y1="${yTop}" x2="${n.x}" y2="${yBot}" stroke="${col}" stroke-opacity="0.48" stroke-width="3" stroke-linecap="round"/>`;
        svg += `<line x1="${n.x - 6}" y1="${yTop}" x2="${n.x + 6}" y2="${yTop}" stroke="${col}" stroke-opacity="0.65" stroke-width="2"/>`;
        svg += `<line x1="${n.x - 6}" y1="${yBot}" x2="${n.x + 6}" y2="${yBot}" stroke="${col}" stroke-opacity="0.65" stroke-width="2"/>`;
      }
    });
  } else if (scatterYearMode === 'trajectory') {
    nodes.forEach(n => {
      const col = SCHOOL_COLORS[n.it.school] || '#1d4ed8';
      const x1 = xOf(n.p.qStart), y1 = yOf(n.p.lineStart);
      const x2 = n.x, y2 = n.y;
      svg += `<circle cx="${x1}" cy="${y1}" r="5.5" fill="#ffffff" stroke="${col}" stroke-width="2" stroke-opacity="0.7"/>`;
      svg += `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${col}" stroke-width="2.2" stroke-opacity="0.68" stroke-dasharray="4 3" marker-end="url(#arrowHead)"/>`;
    });
  }

  // 图层 2：标签引导线
  nodes.forEach(n => {
    const col = SCHOOL_COLORS[n.it.school] || '#1d4ed8';
    const dist = Math.hypot(n.lx - n.x, n.ly - n.y);
    if (dist > n.r + 8) {
      svg += `<line x1="${n.x}" y1="${n.y}" x2="${n.lx}" y2="${n.ly}" stroke="${col}" stroke-opacity="0.4" stroke-width="1.2" stroke-dasharray="2 2"/>`;
    }
  });

  // 图层 3：气泡圆点
  nodes.forEach(n => {
    const col = SCHOOL_COLORS[n.it.school] || '#1d4ed8';
    if (n.p.isEst) {
      svg += `<g class="sc-pt" data-idx="${n.i}" style="cursor:pointer">
        <circle cx="${n.x}" cy="${n.y}" r="${n.r}" fill="${col}" fill-opacity="0.22" stroke="${col}" stroke-width="2" stroke-dasharray="3 2"/>
      </g>`;
    } else {
      svg += `<g class="sc-pt" data-idx="${n.i}" style="cursor:pointer">
        <circle cx="${n.x}" cy="${n.y}" r="${n.r}" fill="${col}" fill-opacity="0.88" stroke="#ffffff" stroke-width="2.2"/>
      </g>`;
    }
  });

  // 图层 4：白底胶囊标签
  nodes.forEach(n => {
    const col = SCHOOL_COLORS[n.it.school] || '#1d4ed8';
    svg += `<g class="sc-pt" data-idx="${n.i}" style="cursor:pointer">
      <rect x="${n.lx - n.lw / 2}" y="${n.ly - n.lh / 2}" width="${n.lw}" height="${n.lh}" rx="5" fill="#ffffff" fill-opacity="0.95" stroke="${col}" stroke-opacity="0.55" stroke-width="1.2"/>
      <text x="${n.lx}" y="${n.ly + 4.5}" text-anchor="middle" font-size="11.8" font-weight="700" fill="#0f172a">${esc(n.label)}</text>
    </g>`;
  });
  svg += '</svg>';

  const wrap = document.getElementById('scatter-chart');
  wrap.innerHTML = svg;

  const floatTip = document.getElementById('scatter-float-tip');

  function positionFloatTip(e) {
    if (!floatTip || !floatTip.classList.contains('show')) return;
    const padEdge = 14;
    const rect = floatTip.getBoundingClientRect();
    let left = e.clientX + 18;
    let top = e.clientY + 16;
    if (left + rect.width > window.innerWidth - padEdge) {
      left = Math.max(padEdge, e.clientX - rect.width - 18);
    }
    if (top + rect.height > window.innerHeight - padEdge) {
      top = Math.max(padEdge, e.clientY - rect.height - 16);
    }
    floatTip.style.left = left + 'px';
    floatTip.style.top = top + 'px';
  }

  wrap.querySelectorAll('.sc-pt').forEach(g => {
    const buildDetail = () => {
      const p = pts[Number(g.dataset.idx)];
      const it = p.it;
      const m = it.meta;
      const sc = SCHOOL_COLORS[it.school] || '#1d4ed8';
      const yrs5 = [2022, 2023, 2024, 2025, 2026];
      const yrMap = Object.fromEntries(p.hist.map(h => [h.year, h.val]));
      const rangeStr = (p.minLine !== null && p.maxLine !== null && p.maxLine > p.minLine)
        ? `波动 ${p.minLine}–${p.maxLine}分（极差 ${p.maxLine - p.minLine}分）`
        : (p.startYear ? `${p.startYear}→${p.endYear} 变化 ${p.line - p.lineStart >= 0 ? '+' : ''}${p.line - p.lineStart}分` : '');

      return { p, it, m, sc, yrs5, yrMap, rangeStr };
    };

    const showBottom = (d) => {
      const { p, it, m, sc, rangeStr } = d;
      const histHtml = p.hist.length
        ? p.hist.map(h => `<span class="tag" style="background:#fff;border-color:#cbd5e1;">${h.year}年: <b>${h.val}分</b></span>`).join(' ')
        : `<span class="tag">暂无公开历年单列院线（参考估线 ${m.refLine || '—'}分）</span>`;
      document.getElementById('scatter-info').innerHTML = `
        <div style="flex:1;min-width:280px;">
          <strong style="color:${sc};font-size:16px;">${esc(it.label)}</strong>
          <span class="ft-city" style="margin-left:8px;">地区：${esc(m.city || '—')}</span>
          <span class="tier-badge ${TIER_CLASS[m.tier]}" style="margin-left:6px;">${esc(m.tier)}</span>
          <div style="margin-top:6px;display:flex;flex-wrap:wrap;gap:6px;align-items:center;">${histHtml}</div>
          <div style="margin-top:6px;color:var(--text-2);font-size:13.5px;">${esc(m.verdict)}</div>
        </div>
        <div style="text-align:right;white-space:nowrap;">
          <div>当前点：<b>${p.q}人</b> · <b>${p.line}分</b>（${esc(p.modeLabel)}）</div>
          <div style="font-size:13px;color:var(--muted);margin-top:3px;">${esc(m.degree || '')} · ${esc(m.examCombo)}${rangeStr ? ' · ' + rangeStr : ''}</div>
        </div>
      `;
    };

    const showFloat = (e) => {
      const d = buildDetail();
      showBottom(d);
      if (!floatTip) return;
      const { p, it, m, sc, yrs5, yrMap, rangeStr } = d;
      floatTip.style.borderTopColor = sc;
      floatTip.innerHTML = `
        <div class="ft-head">
          <div class="ft-title" style="color:${sc}">${esc(it.label)}</div>
          <span class="tier-badge ${TIER_CLASS[m.tier]}">${esc(m.tier)}</span>
        </div>
        <div class="ft-meta">
          <span class="ft-city">
            <svg class="icon icon-sm" viewBox="0 0 24 24" style="width:13px;height:13px;vertical-align:-2px;"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg>
            ${esc(m.city || '—')}
          </span>
          <span class="tag">${esc(m.degree || '硕士')}</span>
          <span class="tag tag-408">${esc(m.examCombo || '408')}</span>
          <span class="tag">${esc(m.quotaNote || (p.q + '人'))}</span>
        </div>
        <div style="font-size:12px;font-weight:700;color:var(--text-2);">历年院系复试线（2022–2026）${rangeStr ? ' · ' + esc(rangeStr) : ''}</div>
        <div class="ft-years">
          ${yrs5.map(y => `
            <div>
              <div class="ft-y-k">${y}年</div>
              <div class="ft-y-v ${yrMap[y] ? '' : 'empty'}">${yrMap[y] ? yrMap[y] + '分' : '留空'}</div>
            </div>
          `).join('')}
        </div>
        ${m.avgScore ? `<div style="font-size:12.5px;font-weight:700;color:#047857;background:#ecfdf5;border:1px solid #a7f3d0;border-radius:6px;padding:5px 8px;margin-bottom:6px;">拟录取均分参考：${esc(m.avgScore)}</div>` : ''}
        <div class="ft-verdict">${esc(m.verdict)}</div>
      `;
      floatTip.classList.add('show');
      positionFloatTip(e);
    };

    g.addEventListener('mouseenter', showFloat);
    g.addEventListener('mousemove', positionFloatTip);
    g.addEventListener('mouseleave', () => { if (floatTip) floatTip.classList.remove('show'); });
    g.addEventListener('click', (e) => { showBottom(buildDetail()); positionFloatTip(e); });
  });
}

// ================= 4. 横向规模排行榜 =================
let rankFilterVal = 'all';
document.querySelectorAll('#rank-filter .chip').forEach(c => {
  c.addEventListener('click', () => {
    document.querySelectorAll('#rank-filter .chip').forEach(x => x.classList.remove('active'));
    c.classList.add('active');
    rankFilterVal = c.dataset.val;
    renderRank();
  });
});

function renderRank() {
  const items = DATA.filter(it => {
    const m = it.meta;
    if (!m || !m.quotaEst || m.tier === '参考对照') return false;
    if (rankFilterVal === '11408') return m.examCombo === '11408';
    if (rankFilterVal === '22408') return m.examCombo === '22408';
    return true;
  }).sort((a, b) => b.meta.quotaEst - a.meta.quotaEst);

  const maxQ = Math.max(...items.map(i => i.meta.quotaEst), 1);
  document.getElementById('rank-list').innerHTML = items.map(it => {
    const m = it.meta;
    const sc = SCHOOL_COLORS[it.school] || '#1d4ed8';
    const pct = Math.max(8, Math.round((m.quotaEst / maxQ) * 100));
    return `
      <div class="rank-row">
        <div>
          <div class="rank-name"><i class="dot" style="background:${sc};margin-right:6px;"></i>${esc(it.id)}</div>
          <div class="rank-sub">${esc(it.school)} · ${esc(m.examCombo)} · ${esc(m.quotaNote)}</div>
        </div>
        <div class="rank-bar-bg">
          <div class="rank-bar-fill" style="width:${pct}%;background:${sc};"></div>
        </div>
        <div class="rank-val" style="color:${sc};">${m.quotaEst} 人<div style="font-size:12px;font-weight:500;color:var(--muted);">线${m.refLine ? m.refLine + '分' : '待核'}</div></div>
      </div>
    `;
  }).join('');
}

// ================= 5. 多专业历年 PK 对比器 =================
const PK_CANDIDATES = [
  '中科大科软·软件工程专硕',
  '复旦计算与智能·电子信息专硕',
  '上交计算机·电子信息专硕',
  '浙大软院·电子信息人工智能',
  '北大本部·计算机',
  '北大本部·智能',
  '清华本部·计算机',
  '北大软微·01+02',
  '北大深圳·计算机',
  '清华深研·计算机技术',
  '清华深研·人工智能',
  '浙大计算机本部·电子信息专硕',
  '中科大计算机学院·计算机与电子信息'
];
const pkSelected = new Set([
  '中科大科软·软件工程专硕',
  '复旦计算与智能·电子信息专硕',
  '上交计算机·电子信息专硕',
  '浙大软院·电子信息人工智能',
  '北大本部·计算机'
]);

function renderPK() {
  const selEl = document.getElementById('pk-selector');
  selEl.innerHTML = PK_CANDIDATES.map(id => {
    const it = DATA.find(x => x.id === id);
    if (!it) return '';
    const sc = SCHOOL_COLORS[it.school];
    const active = pkSelected.has(id);
    const lineCount = (it.metrics.find(m => m.key === 'line')?.values || []).filter(v => typeof v.value === 'number').length;
    return `<button class="pk-pill ${active ? 'selected' : ''}" data-id="${esc(id)}" title="${lineCount > 0 ? '已收录 ' + lineCount + ' 年官方/实录复试线' : '官方未公开历年单列复试线，对应年份将显示留空'}">
      <i class="dot" style="background:${sc}"></i>${esc(id)}${lineCount === 0 ? '<span style="font-size:11px;opacity:0.72;">(无公开线)</span>' : (lineCount <= 1 ? '<span style="font-size:11px;opacity:0.72;">(仅1年线)</span>' : '')}
    </button>`;
  }).join('');

  selEl.querySelectorAll('.pk-pill').forEach(btn => {
    btn.addEventListener('click', () => {
      const id = btn.dataset.id;
      if (pkSelected.has(id)) {
        if (pkSelected.size > 1) pkSelected.delete(id);
      } else {
        if (pkSelected.size >= 6) {
          alert('为保证图表清晰易读，最多同时对比 6 个专业，请先取消一个再添加。');
          return;
        }
        pkSelected.add(id);
      }
      renderPK();
    });
  });

  drawPKChart('pk-quota-chart', 'plan_num', '人');
  drawPKChart('pk-line-chart', 'line', '分');
}

function drawPKChart(containerId, metricKey, unit) {
  const years = [2022, 2023, 2024, 2025, 2026, 2027];
  const palette = ['#4338ca', '#0284c7', '#1d4ed8', '#0f766e', '#6d28d9', '#b91c1c'];
  const items = [...pkSelected].map(id => DATA.find(x => x.id === id)).filter(Boolean);

  const series = items.map((it, idx) => {
    let mObj = it.metrics.find(m => m.key === metricKey);
    if (metricKey === 'plan_num') {
      const leftObj = it.metrics.find(m => m.key === 'left_num');
      if (leftObj && it.school === '北京大学' && leftObj.values.some(v => typeof v.value === 'number')) {
        mObj = leftObj;
      }
    }
    const vals = years.map(y => {
      const cell = mObj ? mObj.values.find(v => v.year === y) : null;
      return cell && typeof cell.value === 'number' ? cell.value : null;
    });
    const validYears = years.filter((y, i) => vals[i] !== null);
    const missingYears = years.filter((y, i) => vals[i] === null && !(metricKey === 'line' && y === 2027));
    return {
      it,
      color: SCHOOL_COLORS[it.school] || palette[idx % palette.length],
      vals,
      validYears,
      missingYears
    };
  });

  const allNums = series.flatMap(s => s.vals).filter(v => v !== null);
  const maxV = allNums.length ? Math.max(...allNums) : 100;
  const minV = metricKey === 'line' ? Math.max(280, Math.min(...allNums, 315) - 15) : 0;
  const topV = metricKey === 'line' ? Math.max(395, maxV + 12) : Math.ceil(maxV * 1.15);

  const W = 600, H = 320;
  const pad = { l: 56, r: 34, t: 26, b: 42 };
  const pw = W - pad.l - pad.r, ph = H - pad.t - pad.b;
  const xOf = i => pad.l + (i / (years.length - 1)) * pw;
  const yOf = v => pad.t + ph - ((v - minV) / (topV - minV || 1)) * ph;

  let svg = `<svg viewBox="0 0 ${W} ${H}" style="min-width:460px;">`;
  for (let k = 0; k <= 4; k++) {
    const v = Math.round(minV + (topV - minV) * (k / 4));
    const y = yOf(v);
    svg += `<line x1="${pad.l}" y1="${y}" x2="${pad.l + pw}" y2="${y}" stroke="#e2e8f0"/>`;
    svg += `<text x="${pad.l - 8}" y="${y + 4}" text-anchor="end" font-size="12" fill="#64748b">${v}${unit}</text>`;
  }
  years.forEach((y, i) => {
    svg += `<text x="${xOf(i)}" y="${H - 12}" text-anchor="middle" font-size="12.5" font-weight="700" fill="#334155">${y}</text>`;
  });

  if (!allNums.length) {
    svg += `<text x="${pad.l + pw / 2}" y="${pad.t + ph / 2}" text-anchor="middle" font-size="14" font-weight="700" fill="#64748b">当前所选专业该指标暂无公开历年数据（已留空）</text>`;
  }

  // 实线走势（遇到留空年份自动断开，不错误连接）+ 防重叠标签
  const labelPos = years.map(() => []);
  series.forEach((s, si) => {
    if (!s.validYears.length) return;
    let d = '';
    let prevValid = false;
    s.vals.forEach((v, i) => {
      if (v !== null) {
        d += (prevValid ? ' L ' : ' M ') + `${xOf(i)} ${yOf(v)}`;
        prevValid = true;
        labelPos[i].push({ si, v, cx: xOf(i), cy: yOf(v), color: s.color });
      } else {
        prevValid = false;
      }
    });
    if (d) svg += `<path d="${d.trim()}" fill="none" stroke="${s.color}" stroke-width="2.8" stroke-linecap="round"/>`;
  });

  labelPos.forEach(arr => {
    arr.sort((a, b) => a.cy - b.cy);
    arr.forEach(p => {
      svg += `<circle cx="${p.cx}" cy="${p.cy}" r="4.8" fill="${p.color}" stroke="#fff" stroke-width="1.6"/>`;
    });
    const placedY = [];
    arr.forEach((p, idx) => {
      let ly = (idx % 2 === 0) ? (p.cy - 13) : (p.cy + 18);
      if (ly < pad.t + 10) ly = p.cy + 18;
      if (ly > pad.t + ph - 6) ly = p.cy - 13;
      for (let t = 0; t < 6; t++) {
        const hit = placedY.some(oy => Math.abs(oy - ly) < 16);
        if (!hit) break;
        ly += (idx % 2 === 0 ? -16 : 16);
      }
      placedY.push(ly);
      const txt = String(p.v);
      const tw = txt.length * 7.5 + 8;
      svg += `<rect x="${p.cx - tw / 2}" y="${ly - 10}" width="${tw}" height="14" rx="3" fill="#ffffff" fill-opacity="0.9"/>`;
      svg += `<text x="${p.cx}" y="${ly + 1}" text-anchor="middle" font-size="11.5" font-weight="800" fill="${p.color}">${txt}</text>`;
    });
  });
  svg += '</svg>';

  const leg = `<div style="display:flex;flex-wrap:wrap;gap:10px;margin-top:8px;font-size:12.5px;">` +
    series.map(s => {
      let suffix = '';
      if (!s.validYears.length) {
        suffix = ` <span style="color:#b91c1c;">(暂无公开数据·已留空)</span>`;
      } else if (metricKey === 'line' && s.missingYears.length) {
        suffix = ` <span style="color:var(--muted);">(${s.validYears.join('/')}有线，余年留空)</span>`;
      }
      return `<span style="display:inline-flex;align-items:center;gap:5px;"><i class="dot" style="background:${s.color}"></i>${esc(s.it.id)}${suffix}</span>`;
    }).join('') +
    `</div>`;

  const partialMissing = series.filter(s => !s.validYears.length || (metricKey === 'line' && s.missingYears.length));
  const noteHtml = (metricKey === 'line' && partialMissing.length)
    ? `<div style="margin-top:8px;padding:8px 10px;border-radius:8px;background:#fff;border:1px dashed #cbd5e1;font-size:12.5px;color:var(--muted);">数据留空说明：未公开分方向院线的年份已严格留空（不补造假数）。注：清华 2022–2026 复试线对应当时自命题（912/826/827），2027 起全面改考 408，2027 复试线尚未产生。</div>`
    : '';

  document.getElementById(containerId).innerHTML = svg + leg + noteHtml;
}

// ================= 6. 六校全量高可读数据表 =================
function getLatestMetric(it, key) {
  const m = it.metrics.find(x => x.key === key);
  if (!m) return null;
  for (let i = m.values.length - 1; i >= 0; i--) {
    const v = m.values[i];
    if (v.value !== null && v.display && !['未核到','尚未产生','未列','待公布','未核/参考'].includes(v.display)) {
      return v;
    }
  }
  return null;
}

function renderTable() {
  const fSch = document.getElementById('f-school').value;
  const fExam = document.getElementById('f-exam').value;
  const fTier = document.getElementById('f-tier').value;
  const fKw = document.getElementById('f-kw').value.trim().toLowerCase();

  const rows = DATA.filter(it => {
    const m = it.meta || {};
    if (fSch && it.school !== fSch) return false;
    if (fTier && m.tier !== fTier) return false;
    if (fExam === '11408' && m.examCombo !== '11408') return false;
    if (fExam === '22408' && m.examCombo !== '22408') return false;
    if (fExam === '408' && !it.is408) return false;
    if (fExam === 'non408' && it.is408) return false;
    if (fKw) {
      const hay = (it.id + ' ' + it.label + ' ' + it.school + ' ' + it.note + ' ' + (m.city || '') + ' ' + (m.verdict || '')).toLowerCase();
      if (!hay.includes(fKw)) return false;
    }
    return true;
  });

  document.getElementById('table-count').textContent = `当前共展示 ${rows.length} 个专业方向（点击任意行可展开 2022–2027 历年完整数据）`;

  const tbody = document.getElementById('table-body');
  tbody.innerHTML = rows.map((it, idx) => {
    const m = it.meta || {};
    const sc = SCHOOL_COLORS[it.school] || '#1d4ed8';
    const planLatest = getLatestMetric(it, 'plan_num');
    const lineLatest = getLatestMetric(it, 'line');
    const src = (planLatest && planLatest.source) || it.source_url || '';

    // 展开的 6 年卡片
    const years = [2022, 2023, 2024, 2025, 2026, 2027];
    const planM = it.metrics.find(x => x.key === 'plan_num');
    const leftM = it.metrics.find(x => x.key === 'left_num');
    const lineM = it.metrics.find(x => x.key === 'line');
    const paperM = it.metrics.find(x => x.key === 'paper_code');

    const stripHtml = years.map(y => {
      const pv = planM?.values.find(v => v.year === y)?.display || '—';
      const lv = leftM?.values.find(v => v.year === y)?.display;
      const lineV = lineM?.values.find(v => v.year === y)?.display || '—';
      const papV = paperM?.values.find(v => v.year === y)?.display || '—';
      return `<div class="year-cell">
        <div class="yc-y">${y} 招生</div>
        <div class="yc-v">计划 ${esc(pv)}</div>
        ${lv && lv !== pv ? `<div class="yc-s">剩额 ${esc(lv)}</div>` : ''}
        <div class="yc-s">线：${esc(lineV)}</div>
        <div class="yc-s" style="color:var(--accent)">${esc(papV)}</div>
      </div>`;
    }).join('');

    return `
      <tr class="main-row" data-det="det-${idx}" style="cursor:pointer;">
        <td>
          <div style="font-weight:800;color:var(--text);display:flex;align-items:center;gap:7px;">
            <i class="dot" style="background:${sc}"></i>${esc(it.label)}
          </div>
          <div style="font-size:13px;color:var(--muted);margin-top:2px;">${esc(it.school)}</div>
        </td>
        <td><span class="tier-badge ${TIER_CLASS[m.tier] || 'tag'}">${esc(m.tier || '参考')}</span></td>
        <td><span class="tag ${it.is408 ? 'tag-408' : ''}">${esc(m.examCombo || (it.is408 ? '408' : '自命题'))}</span></td>
        <td class="num-cell">${esc(m.quotaNote || (planLatest ? planLatest.year + '年 ' + planLatest.display + '人' : '—'))}</td>
        <td class="num-cell">${m.refLine ? m.refLine + '分' : (lineLatest ? lineLatest.display + '分' : '未核到')} <div style="font-size:12px;font-weight:500;color:var(--muted)">${esc(m.refLineYear || (lineLatest ? lineLatest.year + '年' : ''))}</div></td>
        <td>${esc(m.city || '—')} / ${esc(m.degree || '—')}</td>
        <td>
          ${src ? `<a class="link-ext" href="${esc(src)}" target="_blank" rel="noopener" onclick="event.stopPropagation()">官方目录</a> · ` : ''}
          <span style="color:var(--accent);font-weight:600;">展开6年</span>
        </td>
      </tr>
      <tr class="detail-row" id="det-${idx}" hidden>
        <td colspan="7">
          <div style="font-size:var(--fs-sm);color:var(--text);margin-bottom:6px;"><b>选校点评：</b>${esc(m.verdict || it.note)}</div>
          <div style="font-size:13px;color:var(--muted);margin-bottom:8px;"><b>官方口径备注：</b>${esc(it.note)}</div>
          <div class="year-strip">${stripHtml}</div>
        </td>
      </tr>
    `;
  }).join('');

  tbody.querySelectorAll('.main-row').forEach(tr => {
    tr.addEventListener('click', () => {
      const det = document.getElementById(tr.dataset.det);
      if (det) det.hidden = !det.hidden;
    });
  });
}

['f-school', 'f-exam', 'f-tier', 'f-kw'].forEach(id => {
  document.getElementById(id).addEventListener('input', renderTable);
  document.getElementById(id).addEventListener('change', renderTable);
});

// ================= 7. 复习资料与真题中心（142份真实真题 + 在线预览弹窗 + 占位挂载） =================
const localUploads = {};
let hubCat = 'all';
let hubKw = '';

document.querySelectorAll('#hub-cat-filter .chip').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('#hub-cat-filter .chip').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    hubCat = btn.dataset.cat;
    renderStudyHub();
  });
});

document.getElementById('hub-search').addEventListener('input', e => {
  hubKw = e.target.value.trim().toLowerCase();
  renderStudyHub();
});

const viewerEl = document.getElementById('doc-viewer');
const viewerFrame = document.getElementById('viewer-frame');
const viewerTitle = document.getElementById('viewer-title');
const viewerOpen = document.getElementById('viewer-open');
const viewerDownload = document.getElementById('viewer-download');

function openViewer(title, href) {
  viewerTitle.textContent = title;
  viewerFrame.src = href;
  viewerOpen.href = href;
  viewerDownload.href = href;
  viewerEl.classList.add('open');
}
function closeViewer() {
  viewerEl.classList.remove('open');
  viewerFrame.src = 'about:blank';
}
document.getElementById('viewer-close').addEventListener('click', closeViewer);
viewerEl.addEventListener('click', e => { if (e.target === viewerEl) closeViewer(); });
document.addEventListener('keydown', e => { if (e.key === 'Escape' && viewerEl.classList.contains('open')) closeViewer(); });

function renderStudyHub() {
  const root = document.getElementById('study-hub-root');
  const filteredSecs = HUB.filter(sec => hubCat === 'all' || sec.cat === hubCat);

  const html = filteredSecs.map(sec => {
    let bodyHtml = '';
    if (sec.mode === 'paired') {
      const items = sec.items.filter(p => !hubKw || p.title.toLowerCase().includes(hubKw) || p.files.some(f => f.name.toLowerCase().includes(hubKw)));
      if (!items.length) return '';
      bodyHtml = `<div class="file-grid">` + items.map(p => `
        <div class="file-card">
          <div class="file-main">
            <div class="file-name">${esc(p.title)}</div>
            <div class="file-sub">
              ${p.files.map(f => `<span>${esc(f.role)} ${esc(f.size)}</span>`).join('<span>·</span>')}
            </div>
          </div>
          <div class="file-actions">
            ${p.files.map(f => `
              <button class="slot-btn ${f.role === '真题' ? 'primary' : ''}" type="button" data-preview-title="${esc(f.name)}" data-preview-href="${esc(f.href)}">
                预览${esc(f.role)}
              </button>
            `).join('')}
          </div>
        </div>
      `).join('') + `</div>`;
    } else if (sec.mode === 'list') {
      const items = sec.items.filter(f => !hubKw || f.name.toLowerCase().includes(hubKw) || (f.tag && f.tag.toLowerCase().includes(hubKw)));
      if (!items.length) return '';
      bodyHtml = `<div class="file-grid">` + items.map(f => `
        <div class="file-card ${f.highlight ? 'highlight' : ''}">
          <div class="file-main">
            <div class="file-name" title="${esc(f.name)}">${esc(f.name)}</div>
            <div class="file-sub">
              <span class="ext-badge ext-${esc(f.ext)}">${esc(f.ext)}</span>
              ${f.tag ? `<span class="tag">${esc(f.tag)}</span>` : ''}
              <span>${esc(f.size)}</span>
            </div>
          </div>
          <div class="file-actions">
            <button class="slot-btn primary" type="button" data-preview-title="${esc(f.name)}" data-preview-href="${esc(f.href)}">在线预览</button>
            <a class="slot-btn" href="${esc(f.href)}" target="_blank" rel="noopener">新窗口</a>
          </div>
        </div>
      `).join('') + `</div>`;
    } else {
      const items = sec.items.filter(pl => !hubKw || pl.name.toLowerCase().includes(hubKw));
      if (!items.length) return '';
      bodyHtml = `<div class="slot-grid">` + items.map((pl, idx) => {
        const key = `${sec.id}_${idx}`;
        const up = localUploads[key];
        return `
          <div class="slot-card ${up ? 'uploaded' : ''}" data-key="${key}">
            <div class="slot-info">
              <div class="slot-title">${esc(up ? up.fileName : pl.name)}</div>
              <div class="slot-meta">
                <span>类型：${esc(pl.type)}</span>
                <span>覆盖：${esc(pl.year)}</span>
                ${up ? `<span>大小：${up.sizeKb} KB</span>` : '<span>状态：已留占位，待后续补充</span>'}
              </div>
            </div>
            <div style="display:flex;align-items:center;gap:8px;flex-shrink:0;">
              <span class="slot-status">${up ? '已挂载' : esc(pl.tag)}</span>
              ${up
                ? `<button class="slot-btn primary" type="button" data-preview-title="${esc(up.fileName)}" data-preview-href="${esc(up.url)}">预览</button>`
                : `<label class="slot-btn" style="cursor:pointer;">本地挂入<input type="file" hidden data-key="${key}" /></label>`
              }
            </div>
          </div>
        `;
      }).join('') + `</div>`;
    }

    return `
      <div class="hub-card">
        <div class="hub-head">
          <div>
            <h3 style="margin:0;font-size:19px;font-weight:800;color:var(--text);">${esc(sec.title)}</h3>
            <p style="margin:4px 0 0;font-size:var(--fs-sm);color:var(--muted);">${esc(sec.desc)}</p>
          </div>
          <span class="hub-badge">${esc(sec.badge)}</span>
        </div>
        ${sec.targetScore ? `
          <div class="target-box">
            <div class="tb-head">
              <svg class="icon icon-sm" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/></svg>
              本科目目标分：${esc(sec.targetScore)}
            </div>
            <p class="tb-tip">${esc(sec.targetTip || '')}</p>
          </div>
        ` : ''}
        ${sec.recommended && sec.recommended.length ? `
          <div class="rec-books">
            <h4>备考与刷题建议</h4>
            <ul>${sec.recommended.map(r => `<li>${esc(r)}</li>`).join('')}</ul>
          </div>
        ` : ''}
        ${bodyHtml}
      </div>
    `;
  }).filter(Boolean).join('');

  root.innerHTML = html || '<div class="card" style="text-align:center;color:var(--muted);">没有找到匹配的真题文件，请换个关键字试试。</div>';

  root.querySelectorAll('[data-preview-href]').forEach(btn => {
    btn.addEventListener('click', () => openViewer(btn.dataset.previewTitle, btn.dataset.previewHref));
  });
  root.querySelectorAll('input[type="file"]').forEach(inp => {
    inp.addEventListener('change', e => {
      const f = e.target.files[0];
      if (!f) return;
      const key = inp.dataset.key;
      localUploads[key] = {
        fileName: f.name,
        sizeKb: Math.max(1, Math.round(f.size / 1024)),
        url: URL.createObjectURL(f)
      };
      renderStudyHub();
    });
  });
}

document.getElementById('btn-export-hub').addEventListener('click', () => {
  const blob = new Blob([JSON.stringify(HUB, null, 2)], { type: 'application/json' });
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = '考研复习资料与真题目录配置.json';
  a.click();
});

// 动态分数段过线测算器
function renderScorePass(score) {
  const valEl = document.getElementById('pass-score-val');
  const sumEl = document.getElementById('pass-score-summary');
  const listEl = document.getElementById('pass-score-list');
  if (!valEl || !listEl) return;
  valEl.textContent = score;

  const withLine = [];
  DATA.forEach(it => {
    const m = it.meta || {};
    if (m.tier === '参考对照') return;
    const lm = (it.metrics || []).find(x => x.key === 'line');
    if (!lm) return;
    let latest = null;
    for (let i = lm.values.length - 1; i >= 0; i--) {
      if (typeof lm.values[i].value === 'number') {
        latest = { year: lm.values[i].year, val: lm.values[i].value };
        break;
      }
    }
    if (latest) withLine.push({ it, year: latest.year, val: latest.val });
  });
  withLine.sort((a, b) => a.val - b.val);

  const passed = withLine.filter(x => x.val <= score);
  const schools = new Set(passed.map(x => x.it.school));
  sumEl.textContent = `可过 ${passed.length} / ${withLine.length} 个专业复试线（覆盖 ${schools.size} 所高校）`;

  listEl.innerHTML = withLine.map(x => {
    const ok = x.val <= score;
    const sc = SCHOOL_COLORS[x.it.school] || '#1d4ed8';
    const isThuSelf = x.it.school === '清华大学';
    return `<div style="padding:7px 11px;border-radius:9px;border:1px solid ${ok ? sc : '#e2e8f0'};background:${ok ? '#ffffff' : '#f8fafc'};opacity:${ok ? '1' : '0.45'};display:inline-flex;align-items:center;gap:6px;font-size:13px;">
      <i class="dot" style="background:${sc}"></i>
      <b style="color:${ok ? 'var(--text)' : 'var(--muted)'}">${esc(SHORT_NAMES[x.it.id] || x.it.id)}</b>
      <span style="font-variant-numeric:tabular-nums;font-weight:800;color:${ok ? '#047857' : '#94a3b8'};">${x.val}分${isThuSelf ? '*' : ''}</span>
      <span style="font-size:11.5px;color:var(--muted);">(${x.year})</span>
    </div>`;
  }).join('');
}

document.querySelectorAll('#score-pass-btns .chip').forEach(btn => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('#score-pass-btns .chip').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    const s = Number(btn.dataset.score);
    document.getElementById('pass-score-slider').value = s;
    renderScorePass(s);
  });
});

const passSlider = document.getElementById('pass-score-slider');
if (passSlider) {
  passSlider.addEventListener('input', e => {
    const s = Number(e.target.value);
    document.querySelectorAll('#score-pass-btns .chip').forEach(b => {
      b.classList.toggle('active', Number(b.dataset.score) === s);
    });
    renderScorePass(s);
  });
}

// 初始化渲染
renderRecommendations();
renderTable();
renderStudyHub();
renderScorePass(350);
</script>
</body>
</html>
'''

final_html = (
    HTML_TEMPLATE
    .replace("__ALL_DATA_JSON__", json.dumps(ALL_DATA, ensure_ascii=False))
    .replace("__STUDY_HUB_JSON__", json.dumps(STUDY_HUB, ensure_ascii=False))
)

OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
OUT_HTML.write_text(final_html, encoding="utf-8")
shutil.copy2(OUT_HTML, OUT_DOWNLOADS)
print(f"Generated successfully: {OUT_HTML} ({len(final_html)} chars, {len(ALL_DATA)} items)")
print(f"Copied to: {OUT_DOWNLOADS}")
