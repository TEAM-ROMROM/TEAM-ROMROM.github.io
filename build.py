#!/usr/bin/env python3
"""문서 페이지 생성: _pages/*.html 본문 + 공통 머리·바닥 > index.html, privacy/, account-deletion/, terms/

약관 원본과 예정 시행일: RomRom-FE 의 assets/terms/service.json 하나 (TERMS_SOURCE 로 다른 파일 지정 가능)
시행일 당일 이후 다시 실행하면 '바뀔 예정' 이 본문으로 바뀜
"""
import datetime
import html
import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).parent
# 출력 경로 > (본문 파일, 문서 제목)
PAGES = {
    "index.html": ("home.html", "롬롬(RomRom) - 물물교환 앱"),
    "privacy/index.html": ("privacy.html", "롬롬 개인정보처리방침"),
    "account-deletion/index.html": ("account-deletion.html", "롬롬 계정 및 데이터 삭제 안내"),
}
LAYOUT = """<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<link rel="icon" href="/assets/logo.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/style.css">
</head>
<body>
<header><a class="home" href="/"><img src="/assets/logo.svg" alt="" width="28" height="28">롬롬</a></header>
<main>
{body}</main>
<footer>
<p><a href="/privacy/">개인정보처리방침</a> · <a href="/account-deletion/">계정·데이터 삭제</a> · <a href="/terms/">서비스 이용약관</a></p>
<p>TEAM ROMROM</p>
</footer>
</body>
</html>
"""

APP_REPOSITORY = ROOT.parent / "RomRom-FE"
TERMS_PATH_IN_APP = "assets/terms/service.json"
ENGLISH_TERMS_URL = "https://jasper-organ-4fb.notion.site/32124dde98fb801599cbc8555d9b62e0"


def load_terms():
    """앱 main 에 병합된 약관 원본"""
    if os.environ.get("TERMS_SOURCE"):
        return json.loads(Path(os.environ["TERMS_SOURCE"]).read_text(encoding="utf-8"))
    subprocess.run(["git", "-C", str(APP_REPOSITORY), "fetch", "-q", "origin", "main"], check=True)
    source = subprocess.check_output(["git", "-C", str(APP_REPOSITORY), "show", f"origin/main:{TERMS_PATH_IN_APP}"])
    return json.loads(source)


def korean_date(iso_date):
    date = datetime.date.fromisoformat(iso_date)
    return f"{date.year}년 {date.month}월 {date.day}일"


def render_terms(terms):
    """약관 본문: 시행 전에는 현재 문구 + '바뀔 예정', 시행일부터는 새 문구"""
    upcoming = terms["upcoming"]
    today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date()
    is_upcoming_effective = today >= datetime.date.fromisoformat(upcoming["effectiveDate"])
    content = terms["content"]
    for change in upcoming["changes"]:
        assert change["next"] in content, f"약관 본문에 없는 변경 문장: {change['title']}"
    # 본문에 적힌 날짜와 upcoming 날짜 불일치 > 중단
    for iso_date in (upcoming["noticeDate"], upcoming["effectiveDate"]):
        assert korean_date(iso_date) in content, f"약관 본문의 날짜가 upcoming 과 다름: {iso_date}"

    paragraphs = []
    for paragraph in (line.strip() for line in content.split("\n")):
        if not paragraph or paragraph.startswith("[서비스 이용약관]"):
            continue
        escaped = html.escape(paragraph)
        if not is_upcoming_effective:
            for change in upcoming["changes"]:
                if paragraph == change["next"]:
                    # 현재 문구 없는 항목(광고 식별자): 방침 링크만
                    escaped = (html.escape(change["current"]) if change["current"]
                               else '광고 식별자 수집은 <a href="/privacy/">개인정보처리방침</a>에 있습니다.')
        paragraphs.append(f"<p>{escaped}</p>")

    notice = korean_date(upcoming["noticeDate"])
    effective = korean_date(upcoming["effectiveDate"])
    if is_upcoming_effective:
        header = f"<p>시행일: {effective} ({notice} 공지) · 최초 시행: {korean_date(terms['effectiveDate'])}</p>"
        upcoming_section = ""
    else:
        header = f'<p>현재 시행일: {korean_date(terms["effectiveDate"])} · <a href="#upcoming">바뀔 예정({effective})</a></p>'
        items = "\n".join(f"<li><strong>{html.escape(change['title'])}</strong>: {html.escape(change['next'])}</li>"
                          for change in upcoming["changes"])
        upcoming_section = (f'<h2 id="upcoming">바뀔 예정 ({effective} 시행, {notice} 공지)</h2>\n'
                            f"<p>아래는 아직 시행 전입니다.</p>\n<ul>\n{items}\n</ul>\n")
    english_note = ('<p lang="en"><a href="%s">English version</a>: the Korean terms prevail, and the upcoming changes '
                    "are not yet reflected in the English version.</p>" % ENGLISH_TERMS_URL)
    return "\n".join(["<h1>서비스 이용약관</h1>", header, upcoming_section + "\n".join(paragraphs), english_note]) + "\n"


PAGES["terms/index.html"] = (None, "롬롬 서비스 이용약관")

for output_path, (body_file, title) in PAGES.items():
    body = render_terms(load_terms()) if body_file is None else (ROOT / "_pages" / body_file).read_text(encoding="utf-8")
    (ROOT / output_path).parent.mkdir(exist_ok=True)
    # 약관과 같은 예정 날짜 사용 (방침 본문의 자리표시자)
    upcoming = load_terms()["upcoming"]
    body = body.replace("{upcomingEffectiveDate}", korean_date(upcoming["effectiveDate"]))
    body = body.replace("{upcomingNoticeDate}", korean_date(upcoming["noticeDate"]))
    (ROOT / output_path).write_text(LAYOUT.format(title=title, body=body), encoding="utf-8")
    print("built", output_path)
