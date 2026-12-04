"""
探花社区云端签到 (GitHub Actions 版, 2026-12 改版适配 thsq.info)
cookie 直接内置（记住我 cookie 有效期到 2028 年），失效后本地登录更新这里的三行。
"""
import re
import sys

import requests
import urllib3

urllib3.disable_warnings()

SITE = "https://thsq.info"
USERNAME = "vasilii"

# 2026-12-04 更新：新站 thsq.info 的 cookie（失效后更新这里的三行）
XF = "eyJpdiI6ImtjeWF4TjZNdWpJdGxhOEdUMHRCUUE9PSIsInZhbHVlIjoibmowbWJxQlBQMDQ5ZDI3VS80ejhVMFRDMWRzMlhwZnNzUXgvZnhDeXdnZDkxVGtEdlY4bCtMV1ZidjY5cUNQaHFJRXBjd1VGVUlWOU1OanQxOUN0MHZMbnI2dTAvZnVCUll6Y0hBeENZbVdnRXphUlZabkZhdkZJOXkwaVlUU0UiLCJtYWMiOiIxZjFhYWQyNGUyYTE1Y2VhMTM0YzE0NTUwNjFiYzZjMzY5Zjk2MDQxNjgyOWYzMzZkYjhjODU1NGFiNTk0NzQ5IiwidGFnIjoiIn0%3D"
SESSION = "eyJpdiI6ImxSYTBvRzhKWkRXM0pmSXgzbmpNNnc9PSIsInZhbHVlIjoiZGVxSngzYlBQRXZPRm9uL3FPQlpSZGlWTXpFRGRpMzgxUk9KcTVCMlBFL2FRSkZtUys3TWZ3dzdqdFFXaDlSYVk4K0NGTlp6MzdVemZ3OWg2NFBXQ3M0d01RVEt1Q1poWHA1STZkSHl1U0FpVmtvblFqbUZ0aVJJSmU1RTZOWUUiLCJtYWMiOiI4ZTQ4NjkxMTE1MTQ3OWQxZDg3MjI2MjMzOGNiNTc1YzI2NDNlOTc1MjQ3MDhkMDI3NThmZTI0ZWY5YTc1MjI3IiwidGFnIjoiIn0%3D"
RMB = "eyJpdiI6ImZiajU3ZlZIUm53Mk1KTUtNaVJqdEE9PSIsInZhbHVlIjoibUFVaDB4QmxjWnlxZFJLRE55cUJQbS8reElnY1cxcnVxanB5WEJ5MjlmRjA1L2R5MTNCeUpIUUFGMjRRamtlbktvbXZrTWQ4ZVoxYTZiZnpGZmpwNXd3ZmFrYmR2c2M1YW9LWDFxSVBBZHJkSWlUSUdjeG5jKzQ4UXZ2WHpMT3U0ZHRLb3pBQTM5YWNUd00wLzd1c0Q5K0J1R0MzNml0TkRiY2I2aHlwUkRKNVdqOUFVb3FNY09zUUFwSk5pbGhEaDBTcW0wZnFScE5qTGdjL3BEYkNYeWgrYm1xRUc1NW9IbndvdU1ESm9EZz0iLCJtYWMiOiJlNTc3MGQzMTdjMTc5MzE0N2U0MGZmYjVlYTM2NDc5NzAwYTI4NDQ3MTc1YzRhMDgyZDdlMDBhMDU0YzQ1NGM5IiwidGFnIjoiIn0%3D"

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"


def log(msg):
    print(msg, flush=True)


def main():
    s = requests.Session()
    s.headers.update({"User-Agent": UA, "Referer": f"{SITE}/", "Accept-Language": "zh-CN,zh;q=0.9"})
    s.verify = False
    s.cookies.set("_xf", XF, domain="thsq.info", path="/")
    s.cookies.set("thlt_session", SESSION, domain="thsq.info", path="/")
    s.cookies.set("rmb_17e2faf2be32d4e90cc5", RMB, domain="thsq.info", path="/")

    # 1) 首页验证登录态（记住我 cookie 会自动换取新会话）
    r = s.get(f"{SITE}/", timeout=30)
    html = r.text
    log(f"首页: HTTP {r.status_code}, 长度 {len(html)}")
    if "退出" not in html and "logout" not in html:
        log("STATUS=COOKIE_EXPIRED")
        log("结论: Cookie 已失效，需本地重新登录后更新脚本里的 XF / SESSION / RMB")
        sys.exit(1)
    log("Cookie 有效，已登录")

    if "今日已签到" in html:
        m = re.search(r"连续签到\s*(\d+)\s*天", html)
        log("STATUS=ALREADY_SIGNED")
        log(f"结论: 今日已签到，连签 {m.group(1) if m else '?'} 天")
        return

    # 2) 签到：POST /checkin + _t token
    m = re.search(r'name="_t"\s+value="([^"]+)"', html)
    if not m:
        log("STATUS=NO_TOKEN")
        log("结论: 首页未找到 _t token")
        sys.exit(1)
    r2 = s.post(f"{SITE}/checkin", data={"_t": m.group(1)}, timeout=30)
    log(f"签到: HTTP {r2.status_code}")

    html2 = s.get(f"{SITE}/", timeout=30).text
    if "今日已签到" in html2:
        m2 = re.search(r"连续签到\s*(\d+)\s*天", html2)
        g = re.search(r"今日已签到\s*(?:<b[^>]*>)?\s*\+(\d+)", html2)
        log("STATUS=SUCCESS")
        log(f"结论: 签到成功 +{g.group(1) if g else '?'} 分，连签 {m2.group(1) if m2 else '?'} 天")
    else:
        log("STATUS=FAILED")
        log(f"结论: 签到后未见已签状态, 响应片段: {r2.text[:200]}")
        sys.exit(1)


if __name__ == "__main__":
    main()
