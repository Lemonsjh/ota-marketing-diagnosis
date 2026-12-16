"""Keep only aggregate report indicators, never raw operational records."""
import math
import re

from .report_groups import RULES, MEITUAN_CONFIG_GROUPS
from .channel_score_totals import _item_score

CT_NAMES = {7: "YOYO 卡 / 扫码住", 8: "信息完整度", 9: "推广数据 · 金字塔", 10: "页面展示和入口基础",
            11: "房型名称与售卖房型", 12: "口碑分析", 14: "积分联盟", 15: "优享会", 16: "商旅专享价",
            17: "闪住", 18: "钟点房", 19: "旅拍", 20: "详情页视频", 21: "挂牌 / 委托分销"}
STATES = {"OPEN": "已开通", "CLOSED": "未开通"}
GOOD = {"已开通", "已报名", "已参与", "已参加", "已上传", "已配置", "已达标", "正常展示"}
BAD = {"未开通", "未报名", "未参与", "未参加", "未上传", "未配置", "未达标", "未展示"}
# Increment a channel/item version when its scoring formula changes.
VERSIONS = {}


def metric(label, value, unit="", direction=None):
    if value is None or isinstance(value, (list, dict)) or str(value).strip() in (
            "", "—", "-", "暂无数据", "待接入", "待补充", "未输入", "缺失", "未知"):
        return None
    text = str(value).strip()
    if text.endswith("%"):
        unit = "%"
    if text.startswith("¥"):
        unit = "元"
    try:
        n = round(float(text.strip("¥%项").replace(",", "")), 2)
        if not math.isfinite(n):
            return None
        display = f"{n:,g}" if abs(n) < 1000 else f"{n:,.2f}".rstrip("0").rstrip(".")
        display += unit
    except ValueError:
        display = STATES.get(text, text)
        n = 1 if display in GOOD else 0 if display in BAD else None
        if re.fullmatch(r"\d+/\d+", text) and ("排名" in label or "视频" in label):
            n = int(text.split("/")[0])
            unit = "名" if "排名" in label else "个"
    if direction is None:
        if re.search("同行均值|竞争圈平均|投入|服务费|房价|ADR|大盘入住|客房数|可售|本地|异地|新客|老客", label):
            direction = 0
        elif re.search("未回复|低效|差评|排名|扣分|流失|缺失", label):
            direction = -1
        elif display in GOOD | BAD or re.search("点评|评分|订单|转化|曝光|访客|浏览|份额|回复率|房费|间夜|出租率|RevPAR|ROI|信息分|平均分|HOS|合格|完整度|视频|权益|成交金额", label):
            direction = 1
        else:
            direction = 0
    return [display, n, unit, direction]


def indicators(row, channel, num):
    out = {}

    def add(label, val, unit="", direction=None):
        entry = metric(label, val, unit, direction)
        if entry:
            out[label] = entry

    for field in row.get("fields") or []:
        label = re.sub(r"（取值日：.*?）", "", field.get("label") or "")
        if not label or re.match(r"^\d{4}-\d\d-\d\d|展示|统计日期|统计月份|状态含义|覆盖平台|是否有|人工输入|计分月份|同期月份", label):
            continue
        val = field.get("value")
        if channel == "meituan" and num == 12:
            label += " · 流失订单"
        if isinstance(val, (int, float)) and ("占比" in label or "转化率" in label or label == "月度YOY") and "排名" not in label:
            add(label, val if channel == "ctrip" and num == 5 else val * 100, "%")
        elif channel == "ctrip" and num == 5 and "出租率" in label:
            add(label, val, "%")
        else:
            add(label, val)
    if num == 1:
        for month in row.get("trend_periods") or []:
            for m in month.get("metrics", []):
                add(f'{month["period_key"]} · {m["label"]}', m.get("current"), "%" if m.get("key") == "occupancy" else "元")
    if num == 2:
        rooms = row.get("records") or []
        for r in rooms:
            if r.get("room_type_name"):
                for key, title, unit in (("revpar", "RevPAR", "元"), ("occupancy_points", "出租率", "%"),
                                         ("room_nights", "间夜", ""), ("room_revenue", "房费", "元")):
                    add(f'{r["room_type_name"]} · {title}', r.get(key), unit)
    if channel == "ctrip" and num == 3:
        for sub in (row.get("platforms") or {}).get("ctrip", {}).get("subitems", []):
            for m in sub.get("metrics", []):
                add(m["label"], m.get("hotel_value"), "%" if m.get("value_type") == "percent" else "")
    if channel == "ctrip" and num == 12:
        for p in row.get("platforms") or []:
            if p.get("platform_key") not in ("ctrip", "qunar", "zhixing"):
                continue
            for key, title in (("rating", "评分"), ("review_count", "点评条数"), ("unreplied_review_count", "未回复"),
                               ("negative_review_count", "差评"), ("reply_rate", "回复率"), ("yesterday_new_review_count", "昨日新增点评")):
                v = p.get(key)
                pct = key == "reply_rate" and isinstance(v, (int, float))
                add(p["platform_name"] + " · " + title, v * 100 if pct and abs(v) <= 1 else v, "%" if pct else "")
    return out


def snapshot(result, channel):
    mt = {int(r["standard_item_id"]): r for r in result.get("visual_diagnosis", {}).get("items", [])}
    rows = mt if channel == "meituan" else {**{k: v for k, v in mt.items() if k <= 2},
                                            **{int(k): v for k, v in result.get("ctrip_items", {}).items()}}
    groups = [list(g) for g in RULES[channel]]
    if channel == "meituan":
        for g, nums in MEITUAN_CONFIG_GROUPS.items():
            groups[g].extend(nums)
    items = {}
    for group, nums in enumerate(groups):
        for num in nums:
            row = rows.get(num)
            if not row:
                continue
            full = row.get("full_score", row.get("base_score"))
            scored = row.get("participates_in_score") is not False and full != 0 and not (
                channel == "meituan" and num == 22 or channel == "ctrip" and num == 21)
            score = _item_score(row) if scored else None
            version = [VERSIONS.get((channel, num), 1), full, scored,
                       row.get("rule_version") or result.get("visual_diagnosis", {}).get("rule_version")]
            if channel == "ctrip" and num == 12:
                version.append(sorted((p.get("platform_key", ""), p.get("full_score")) for p in row.get("platforms", [])))
            name = row.get("item_name") or row.get("title") or CT_NAMES.get(num, str(num))
            items[str(num)] = dict(name=name, group=group, score=score, rule=version,
                                   metrics=indicators(row, channel, num))
    if not items:
        return None
    opening = result.get("report_opening") or {}
    for p in (opening.get("reviews") or {}).get("platforms", []):
        if p.get("platform") == channel:
            rate = p.get("rate")
            metrics = {"昨日点评率": metric("点评率", rate * 100, "%") if rate is not None else None,
                       "昨日退房订单": metric("订单", p.get("checkout_orders")),
                       "昨日新增评论": metric("点评", p.get("review_count"))}
            items["reviews"] = dict(name="昨日点评率", group=4, score=None, rule=None, metrics=metrics)
    if channel == "ctrip" and result.get("ctrip_business_radar"):
        factors = result["ctrip_business_radar"].get("factors") or {}
        metrics = {name: metric(name, factors.get(k), "", 0 if k == "service_fee_score" else 1)
                   for k, name in zip(("info_score", "friendliness_score", "quality_score", "popularity_score", "service_fee_score"),
                                      ("信息分", "友好度", "品质度", "欢迎度", "服务费"))}
        items["radar"] = dict(name="综合经营表现", group=7, score=None, rule=None, metrics=metrics)
    price = ((result.get("metrics") or {}).get("price_ladder") or {}).get("by_platform", {}).get(channel)
    if price:
        metrics = {name: metric(name, price.get(k), unit, 0) for k, name, unit in (
            ("min_price", "最低商品价", "元"), ("max_price", "最高商品价", "元"),
            ("price_span", "价差", "元"), ("product_count", "商品数", ""), ("room_type_count", "房型数", ""))}
        items["price"] = dict(name="商品价格与房型", group=3, score=None, rule=None, metrics=metrics)
    return items
