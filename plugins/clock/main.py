"""报时插件：当前时间 / 时区 / 星期。仅标准库。"""
import json, sys
from datetime import datetime, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

INTENTS = ["clock", "time", "报时", "时间"]

# M16: 常用城市 UTC 偏移兜底表（Windows 不带 tzdata 时 ZoneInfo 会失败）
# 值取该城市当前标准时 UTC 偏移（小时）；夏令时由 IANA 成功时负责，兜底表取标准时。
CITY_TZ = {
    "北京": "Asia/Shanghai", "上海": "Asia/Shanghai", "广州": "Asia/Shanghai",
    "深圳": "Asia/Shanghai", "香港": "Asia/Hong_Kong", "台北": "Asia/Taipei",
    "东京": "Asia/Tokyo", "首尔": "Asia/Seoul", "新加坡": "Asia/Singapore",
    "曼谷": "Asia/Bangkok", "迪拜": "Asia/Dubai", "莫斯科": "Europe/Moscow",
    "伦敦": "Europe/London", "巴黎": "Europe/Paris", "柏林": "Europe/Berlin",
    "纽约": "America/New_York", "洛杉矶": "America/Los_Angeles",
    "芝加哥": "America/Chicago", "悉尼": "Australia/Sydney",
    "墨尔本": "Australia/Melbourne", "奥克兰": "Pacific/Auckland",
}
# 城市名 -> 标准时 UTC 偏移（小时），ZoneInfo 不可用时的最终兜底
CITY_UTC_OFFSET = {
    "Asia/Shanghai": 8, "Asia/Hong_Kong": 8, "Asia/Taipei": 8,
    "Asia/Tokyo": 9, "Asia/Seoul": 9, "Asia/Singapore": 8, "Asia/Bangkok": 7,
    "Asia/Dubai": 4, "Europe/Moscow": 3, "Europe/London": 0,
    "Europe/Paris": 1, "Europe/Berlin": 1,
    "America/New_York": -5, "America/Los_Angeles": -8, "America/Chicago": -6,
    "Australia/Sydney": 10, "Australia/Melbourne": 10, "Pacific/Auckland": 12,
}

def _now(tz_name=None):
    now = datetime.now().astimezone()
    if not tz_name or tz_name.lower() in ("local", "本机"):
        return now, str(now.tzinfo)
    # M16: 中文城市名先映射到 IANA 时区名
    zone = CITY_TZ.get(tz_name, tz_name)
    if zone.upper() == "utc":
        return now.astimezone(timezone.utc), "UTC"
    try:
        return now.astimezone(ZoneInfo(zone)), tz_name
    except (ZoneInfoNotFoundError, ValueError):
        # M16: ZoneInfo 失败（Windows 无 tzdata）时用内置 UTC 偏移兜底
        hours = CITY_UTC_OFFSET.get(zone)
        if hours is not None:
            from datetime import timedelta  # C1: 顶层已删，这里局部导入
            return now.astimezone(timezone(timedelta(hours=hours))), tz_name
        return now, str(now.tzinfo) + "（时区无效，已用本机）"

def handle(msg):
    t = msg.get("t")
    if t == "hello":
        return {"t": "reply", "ok": True, "intents": INTENTS, "description": "告诉她现在几点"}
    if t != "ask":
        return {"t": "reply", "ok": False, "error": "未知消息类型"}
    intent = msg.get("intent", "")
    args = msg.get("args") or {}
    # H5: 兼容宿主把 timezone/tz 放在顶层的调用方式
    for _k in ("timezone", "tz", "city"):
        if _k in msg and _k not in args:
            args[_k] = msg[_k]
    if intent not in INTENTS:
        return {"t": "reply", "ok": False, "error": "不支持的意图：" + str(intent)}
    target, label = _now(args.get("timezone") or args.get("tz") or args.get("city"))
    weekday = "星期" + "一二三四五六日"[target.weekday()]
    text = f"现在是 {target.strftime('%Y年%m月%d日 %H:%M:%S')}，{weekday}（{label}）"
    return {"t": "reply", "ok": True, "text": text,
            "iso": target.isoformat(timespec="seconds"), "timezone": label,
            "timestamp": int(target.timestamp())}

if __name__ == "__main__":
    try:
        line = sys.stdin.readline()
        msg = json.loads(line) if line.strip() else {}
        reply = handle(msg)
    except Exception as exc:
        reply = {"t": "reply", "ok": False, "error": f"{type(exc).__name__}: {exc}"}
    sys.stdout.write(json.dumps(reply, ensure_ascii=False) + "\n")
