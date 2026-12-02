#!/usr/bin/env python3
"""
Daily auto-updater for Top Lords 132 Server Guide (runs at 00:00 KST via GitHub Actions).
Checks Top Lords Wiki gift codes JSON and updates index.html if a newer active code is found.
"""
import json
import re
import urllib.request
from datetime import datetime, timezone, timedelta

KST = timezone(timedelta(hours=9))
TODAY = datetime.now(KST).strftime("%Y-%m-%d")
INDEX_PATH = "index.html"
GIFT_CODES_URL = "https://toplordswiki.com/legacy/gift-codes.json"


def fetch_gift_codes():
    req = urllib.request.Request(GIFT_CODES_URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main():
    with open(INDEX_PATH, "r", encoding="utf-8") as f:
        html = f.read()

    original = html
    changes = []

    try:
        data = fetch_gift_codes()
        codes = data if isinstance(data, list) else data.get("codes", data.get("giftCodes", []))
        active = [c for c in codes if c.get("expires", "9999-12-31") >= TODAY]
        if active:
            latest = active[0]
            code = latest.get("code", "").strip()
            expires = latest.get("expires", "미정")
            if code:
                m = re.search(r'id="coupon-text">([^<]+)</span>', html)
                if m and m.group(1).strip() != code:
                    html = re.sub(
                        r'id="coupon-text">[^<]+</span>',
                        f'id="coupon-text">{code}</span>',
                        html,
                        count=1,
                    )
                    changes.append(f"신규 쿠폰 코드 <code>{code}</code> (마감: {expires}) 반영")
    except Exception as e:
        print(f"Gift code check skipped due to error: {e}")

    # Update timestamp badge if there were content changes
    if changes:
        html = re.sub(
            r'id="last-updated">[^<]+</span>',
            f'id="last-updated">🔄 최종 업데이트: {TODAY}</span>',
            html,
            count=1,
        )
        log_entry = f'          <li><strong>{TODAY} (자동 갱신)</strong>: ' + " · ".join(changes) + "</li>\n"
        html = html.replace(
            '<ul class="clean" id="update-log">\n',
            f'<ul class="clean" id="update-log">\n{log_entry}',
            1,
        )

    if html != original:
        with open(INDEX_PATH, "w", encoding="utf-8") as f:
            f.write(html)
        print("Updated index.html:", changes)
    else:
        print(f"[{TODAY}] No new updates detected.")


if __name__ == "__main__":
    main()
