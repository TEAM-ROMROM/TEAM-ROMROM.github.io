#!/usr/bin/env python3
"""문서 페이지 생성: _pages/*.html 본문 + 공통 머리·바닥 > index.html, privacy/, account-deletion/"""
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
<p><a href="/privacy/">개인정보처리방침</a> · <a href="/account-deletion/">계정·데이터 삭제</a> · <a href="https://jasper-organ-4fb.notion.site/32124dde98fb801599cbc8555d9b62e0">서비스 이용약관</a></p>
<p>TEAM ROMROM</p>
</footer>
</body>
</html>
"""

for output_path, (body_file, title) in PAGES.items():
    body = (ROOT / "_pages" / body_file).read_text(encoding="utf-8")
    (ROOT / output_path).write_text(LAYOUT.format(title=title, body=body), encoding="utf-8")
    print("built", output_path)
