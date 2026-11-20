#!/usr/bin/env python3
"""Готовит publish-ready копии локальных черновиков.

НЕ выгружает файлы на хостинг и НЕ меняет исходники в drafts/.
Создаёт папку publish-ready/ с исправленными относительными путями:
  drafts/*.html      -> publish-ready/*.html
  drafts/draft.css   -> publish-ready/draft.css
  drafts/blog/*      -> publish-ready/blog/*

Запуск: python3 tools/prepare_publish.py
"""
import os
import re
import shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "drafts")
OUT = os.path.join(ROOT, "publish-ready")

SERVICE_PAGES = ["design-project.html", "remont-pod-klyuch.html", "ceny.html"]
BLOG_PAGES = [
    "index.html",
    "dizayn-proekt-chto-vhodit.html",
    "remont-pod-klyuch-etapy.html",
    "kak-vybrat-dizaynera.html",
    "s-chego-nachat-remont.html",
]
BLOG_ASSETS = ["blog.css"]

SERVICE_REPLACEMENTS = [
    ('../index.html', 'index.html'),
    ('../portfolio.html', 'portfolio.html'),
    ('../personal.html', 'personal.html'),
    ('../ceny.html', 'ceny.html'),
    ('../design-project.html', 'design-project.html'),
    ('../remont-pod-klyuch.html', 'remont-pod-klyuch.html'),
    ('../media/', 'media/'),
]

BLOG_REPLACEMENTS = [
    ('../../index.html', '../index.html'),
    ('../../portfolio.html', '../portfolio.html'),
    ('../../personal.html', '../personal.html'),
    ('../../ceny.html', '../ceny.html'),
    ('../../design-project.html', '../design-project.html'),
    ('../../remont-pod-klyuch.html', '../remont-pod-klyuch.html'),
    ('../../media/', '../media/'),
]


def rewrite(path, replacements):
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    for old, new in replacements:
        text = text.replace(old, new)
    # Убираем маркеры черновика: это уже публикуемые копии.
    text = re.sub(r'^\s*<!-- ЧЕРНОВИК:.*?-->\n', '', text, flags=re.M)
    text = re.sub(r'^\s*<meta name="robots" content="noindex, nofollow"\s*/>\n', '', text, flags=re.M)
    text = re.sub(r'^\s*<div class="draft-bar".*?</div>\n', '', text, flags=re.M)
    text = re.sub(r'\s*<div class="proto-note"[^>]*>\s*<b>Статус:</b>.*?</div>', '', text, flags=re.S)
    return text


def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, "blog"), exist_ok=True)

    for name in SERVICE_PAGES:
        src = os.path.join(SRC, name)
        with open(os.path.join(OUT, name), "w", encoding="utf-8") as fh:
            fh.write(rewrite(src, SERVICE_REPLACEMENTS))
        print("service:", name)

    for name in ["draft.css"]:
        shutil.copy(os.path.join(SRC, name), os.path.join(OUT, name))
        print("asset:", name)

    for name in BLOG_PAGES:
        src = os.path.join(SRC, "blog", name)
        with open(os.path.join(OUT, "blog", name), "w", encoding="utf-8") as fh:
            fh.write(rewrite(src, BLOG_REPLACEMENTS))
        print("blog:", name)

    for name in BLOG_ASSETS:
        shutil.copy(os.path.join(SRC, "blog", name), os.path.join(OUT, "blog", name))
        print("blog asset:", name)

    print("\nГотово:", OUT, "— НЕ выгружать автоматически.")


if __name__ == "__main__":
    main()
