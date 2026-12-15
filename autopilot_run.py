"""Запуск автопилота магазина из GitHub Actions: правила из connector/funpay_mcp.py, отчёт в Discord.

Переменные: GOLDEN_KEY (обязательно), AUTOPILOT_APPLY=1 (без неё сухой прогон),
DISCORD_WEBHOOK_URL (необязательно), AUTOPILOT_FAQ (необязательно, JSON-список {keywords, answer}).
"""
import os
import sys

import requests

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "connector"))
import funpay_mcp as fp  # noqa: E402

report = fp.autopilot(apply=os.environ.get("AUTOPILOT_APPLY") == "1")
summary = fp.autopilot_summary(report)
print(summary)
print({k: len(v) for k, v in report.items() if isinstance(v, list)})

webhook = os.environ.get("DISCORD_WEBHOOK_URL", "").strip()
noisy = report["answers"] or report["reminders"] or report["tickets"] or report["needs_human"] or report["errors"]
if webhook and noisy:
    try:
        requests.post(webhook, json={"content": summary[:1900]}, timeout=20)
    except requests.RequestException as exc:
        print(f"Discord не принял отчёт: {type(exc).__name__}")
