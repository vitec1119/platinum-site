#!/usr/bin/env python3
"""
Збирає сайт Platinum Group зі шматків у папці _src/pages.

  python3 _src/build.py            -> готовий сайт у корені репозиторію (для GitHub Pages)
  python3 _src/build.py --preview  -> версія для перегляду в папці _preview
                                       (картинки беруться з Wix, посилання з .html)

Шапка, меню, підвал і форми описані нижче в цьому файлі — змінюєте тут,
запускаєте скрипт, і зміни з'являються на всіх сторінках.
"""
import html
import os
import re
import sys
from datetime import date
from urllib.parse import quote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "_src", "pages")
PREVIEW = "--preview" in sys.argv
OUT = os.path.join(ROOT, "_preview") if PREVIEW else ROOT

# ------------------------------------------------------------------
# Основні дані сайту
# ------------------------------------------------------------------
SITE_URL = "https://www.platinum-group.com.ua"
SITE_NAME = "Platinum Group"
PHONE = "+380 98 267 85 61"
PHONE_LINK = "+380982678561"
EMAIL = "platinumdevelomtgroup@gmail.com"
ADDRESS_CITY = "м. Івано-Франківськ"
ADDRESS_STREET = "вул. Галицька 34б, офіс 402"
INSTAGRAM = "https://www.instagram.com/_platinum_group"
FACEBOOK = "https://www.facebook.com/share/16LzxYKhBp/"
TIKTOK = ""  # вставте посилання на TikTok, якщо є — іконка з'явиться автоматично
TELEGRAM = "https://t.me/+380982678561"
VIBER = "viber://chat?number=%2B380982678561"
HOURS = "Пн–Пт 9:00–19:00, Сб 9:00–17:00"
LEGAL = "ТОВ «ПЛАТИНУМ Д. ГРУП», ЄДРПОУ 45410676"
# Логотип і значок сайту лежать у assets/img (оригінальні кольори бренду)
LOGO_FILE = "assets/img/logo.png"
FAVICON_FILE = "assets/img/favicon.png"
TOUCH_ICON_FILE = "assets/img/apple-touch-icon.png"

LOGO = "1720d3_ead55cbf546f4a678245f264983ea3d7~mv2.png"
LOGO_FOOTER = "1720d3_5910539cebe447a69bbe18cce5285b88~mv2.png"
FAVICON = "1720d3_de7e397cecdc4cbaacc306e2f5f1bfff~mv2.jpg"
OG_IMAGE = "1720d3_7f7c3e5f649c4ba0b0b2f13b71546f3b~mv2.jpg"
# Код підтвердження Google Search Console (перенесено зі старого сайту на Wix)
GOOGLE_VERIFICATION = "itsN2GfAQeixX29yjSEuui7RHOpDVwnNfjvy1Thdy6c"
# Google Analytics 4 (ресурс «Platinum Group — сайт platinum-group.com.ua», створено 18.12.2026)
GA4_ID = "G-L65Y2ZFQ8P"

# Пакети: назва -> ціна за м² у $ (використовує калькулятор)
PACKAGES = [("Базовий", 350, "роботи без матеріалів"), ("Стандартний", 650, "роботи + матеріали"), ("Преміум", 880, "+ меблі та 3D-дизайн")]

# Головне меню (повноекранне)
MENU = [
    ("/", "Ремонт під ключ"),
    ("/ціни-на-ремонт-квартир", "Ціни на ремонт"),
    ("/ремонт-у-новобудові", "Ремонт у новобудові"),
    ("/ремонт-вторинного-житла", "Ремонт вторинного житла"),
    ("/будівництво", "Будівництво під ключ"),
    ("/калькулятор-ремонту", "Розрахувати вартість"),
    ("/дизайн-проєкт", "Дизайн-проєкт"),
    ("/ремонтні-роботи", "Роботи. Технагляд"),
    ("/матеріали-для-ремонту", "Матеріали"),
    ("/portfolio", "Ідеї інтер'єрів"),
    ("/про-компанію", "Про компанію"),
    ("/відгуки", "Відгуки"),
    ("/питання-відповідь", "Питання-відповідь"),
    ("/blog", "Блог"),
]

# Бокове меню на сторінках «Дизайн-проєкт», «Технагляд», «Матеріали»
SIDEBAR = [
    ("/дизайн-проєкт", "Проєкт"),
    ("/матеріали-для-ремонту", "Матеріали"),
    ("/#dogovir", "Договір"),
    ("/portfolio", "Ідеї"),
    ("/калькулятор-ремонту", "Калькулятор"),
    ("/#kontakty", "Контакти"),
    ("/ремонтні-роботи", "Роботи. Технагляд"),
]

# Статті блогу (нові — додавайте нагору списку і створіть файл у _src/pages/post/)
POSTS = [
    ("квартира-в-новобудові-що-перевірити-до-ремонту", "Квартира в новобудові: що перевірити, перш ніж починати ремонт", "1720d3_e8f9209719b1467885529f48cfe35f7a~mv2.jpg"),
    ("як-самому-монтувати-теплу-підлогу", "Як самому монтувати теплу підлогу", "1720d3_5c7bbcd3b16d4b9b8deaeb8821879589~mv2.jpg"),
    ("як-правильно-обирати-плитку", "Як правильно обирати плитку", "1720d3_0532b9c962934b908d153b7c1b01dbda~mv2.jpeg"),
    ("як-самому-укласти-плитку-покрокова-інструкція", "Як самому укласти плитку: покрокова інструкція", "1720d3_81adbbd5838049148d162676dd00287b~mv2.jpeg"),
    ("як-підібрати-шпаклівку-для-стін-основні-критерії-та-поради", "Як підібрати шпаклівку для стін: основні критерії та поради", "1720d3_0879b7fd2453411c8fba0629fce24243~mv2.jpg"),
    ("економний-ремонт-як-оновити-квартиру-без-великих-витрат", "Економний ремонт: як оновити квартиру без великих витрат", "1720d3_8d09c12c56f14ca4a3f99134ae955aaa~mv2.jpeg"),
    ("ремонт-без-стресу-як-правильно-планувати-та-уникати-помилок", "Ремонт без стресу: як правильно планувати та уникати помилок", "1720d3_144be80c1eec489b95871520699e3b07~mv2.jpg"),
]

# ------------------------------------------------------------------
# Картинки
# ------------------------------------------------------------------
USED_IMAGES = set()


IMG_MAX = 1920
IMG_BUCKETS = (400, 800, 1200)  # зменшені копії: <назва>-w<N>.webp


def bucket_for(width):
    """Найменша зменшена копія, якої досить для такої ширини (None — потрібен повний розмір)."""
    for b in IMG_BUCKETS:
        if width <= b:
            return b
    return None


def img_file(wix_id):
    return wix_id.replace("~", "-")


def img_web_file(wix_id, width=IMG_MAX):
    """Файл для сторінки: стиснута WebP-копія, якщо _tools/optimize-images.py її зробив."""
    base = img_file(wix_id)
    stem = base.rsplit(".", 1)[0]
    b = bucket_for(width)
    if b and os.path.exists(os.path.join(ROOT, "images", f"{stem}-w{b}.webp")):
        return f"{stem}-w{b}.webp"
    if os.path.exists(os.path.join(ROOT, "images", stem + ".webp")):
        return stem + ".webp"
    return base


def img_url(wix_id, prefix, width=IMG_MAX):
    USED_IMAGES.add(wix_id)
    if PREVIEW:
        return f"https://static.wixstatic.com/media/{wix_id}/v1/fit/w_{width},h_{width},q_85/{wix_id}"
    return f"{prefix}images/{img_web_file(wix_id, width)}"


def abs_img(wix_id):
    USED_IMAGES.add(wix_id)
    return f"{SITE_URL}/images/{quote(img_file(wix_id))}"


# ------------------------------------------------------------------
# Іконки
# ------------------------------------------------------------------
ICON_IG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.2c3.2 0 3.6 0 4.8.1 3.2.1 4.8 1.7 4.9 4.9.1 1.3.1 1.6.1 4.8s0 3.6-.1 4.8c-.1 3.2-1.7 4.8-4.9 4.9-1.3.1-1.6.1-4.8.1s-3.6 0-4.8-.1c-3.3-.1-4.8-1.7-4.9-4.9C2.2 15.6 2.2 15.2 2.2 12s0-3.6.1-4.8C2.4 3.9 3.9 2.4 7.2 2.3 8.4 2.2 8.8 2.2 12 2.2zM12 0C8.7 0 8.3 0 7.1.1 2.7.3.3 2.7.1 7.1 0 8.3 0 8.7 0 12s0 3.7.1 4.9c.2 4.4 2.6 6.8 7 7 1.2.1 1.6.1 4.9.1s3.7 0 4.9-.1c4.4-.2 6.8-2.6 7-7 .1-1.2.1-1.6.1-4.9s0-3.7-.1-4.9c-.2-4.4-2.6-6.8-7-7C15.7 0 15.3 0 12 0zm0 5.8a6.2 6.2 0 100 12.4 6.2 6.2 0 000-12.4zM12 16a4 4 0 110-8 4 4 0 010 8zm6.4-11.8a1.4 1.4 0 100 2.9 1.4 1.4 0 000-2.9z"/></svg>'
ICON_FB = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 8H6v4h3v12h5V12h3.6l.4-4h-4V6.3c0-1 .2-1.3 1.1-1.3H18V0h-3.8C10.6 0 9 1.6 9 4.6V8z"/></svg>'
ICON_TT = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M19.6 6.7a4.8 4.8 0 01-3.8-4.2V2h-3.4v13.7a2.9 2.9 0 01-5.2 1.7 2.9 2.9 0 013.2-4.5V9.4a6.3 6.3 0 00-5.4 10.7 6.3 6.3 0 0010.8-4.4V8.7a8.2 8.2 0 004.8 1.5V6.8a4.8 4.8 0 01-1-.1z"/></svg>'
ICON_TG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" aria-hidden="true"><path d="M21 4L3 11l6 2 2 6 3-4 5 4z"/><path d="M9 13l12-9"/></svg>'
ICON_VB = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3c5 0 8 2.5 8 7.5S17 18 12 18c-1 0-2-.1-3-.4L5 20l.7-3.6C4.6 15 4 13 4 10.5 4 5.5 7 3 12 3z"/><path d="M9.5 8.5c.3 2 1.8 3.7 4 4.2"/></svg>'
ICON_PHONE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" aria-hidden="true"><path d="M5 4h4l2 5-3 2a11 11 0 0 0 5 5l2-3 5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/></svg>'
ICON_MENU = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>'
ICON_CALC = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 7h8M8 12h2M14 12h2M8 16h2M14 16h2"/></svg>'


_SV = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
ICONS = {
    "tool": _SV + '<path d="M14.7 6.3a4 4 0 0 0-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 0 0 5.4-5.4l-2.6 2.6-2.4-.6-.6-2.4z"/></svg>',
    "wall": _SV + '<rect x="3" y="4" width="18" height="16" rx="1"/><path d="M3 9h18M3 14h18M9 4v5M15 9v5M9 14v6"/></svg>',
    "bolt": _SV + '<path d="M13 2L4 14h7l-1 8 9-12h-7z"/></svg>',
    "drop": _SV + '<path d="M12 3s6 6.5 6 11a6 6 0 0 1-12 0c0-4.5 6-11 6-11z"/></svg>',
    "brush": _SV + '<path d="M18 3l3 3-9 9-3-3z"/><path d="M9 12c-3 0-4 2-4 4s-1 3-2 3c2 2 8 2 9-3"/></svg>',
    "plus": _SV + '<path d="M12 5v14M5 12h14"/></svg>',
    "check": _SV + '<path d="M5 12.5l4.5 4.5L19 7.5"/></svg>',
    "box": _SV + '<path d="M3 7l9-4 9 4v10l-9 4-9-4z"/><path d="M3 7l9 4 9-4M12 11v10"/></svg>',
    "sofa": _SV + '<path d="M4 11V8a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v3"/><path d="M2 13a2 2 0 0 1 4 0v2h12v-2a2 2 0 0 1 4 0v5H2z"/><path d="M5 18v2M19 18v2"/></svg>',
    "plug": _SV + '<path d="M9 2v6M15 2v6M6 8h12v3a6 6 0 0 1-12 0zM12 17v5"/></svg>',
    "alert": _SV + '<path d="M12 3l10 18H2z"/><path d="M12 10v5M12 18v.5"/></svg>',
}


def socials():
    out = [f'<a href="{INSTAGRAM}" target="_blank" rel="noopener" aria-label="Instagram">{ICON_IG}</a>',
           f'<a href="{FACEBOOK}" target="_blank" rel="noopener" aria-label="Facebook">{ICON_FB}</a>']
    if TIKTOK:
        out.append(f'<a href="{TIKTOK}" target="_blank" rel="noopener" aria-label="TikTok">{ICON_TT}</a>')
    return '<div class="socials">' + "".join(out) + "</div>"


# ------------------------------------------------------------------
# Форми
# ------------------------------------------------------------------
def phone_field(fid, label=True, ph="Номер телефону"):
    lab = f'<label for="{fid}">Телефон <span class="req">*</span></label>' if label else f'<label class="visually-hidden" for="{fid}">Телефон</label>'
    return ('<div class="field">' + lab + '<div class="phone-field"><span class="phone-field__prefix">🇺🇦 +380</span>'
            f'<input class="input" id="{fid}" name="phone" type="tel" inputmode="tel" autocomplete="tel-national" '
            f'placeholder="{ph}" required pattern="[0-9 ()\\-]{{9,14}}" title="9 цифр, наприклад 98 123 45 67"></div></div>')


_form_n = [0]


def consult_form(subject="Консультація", button="Надіслати", labels=False):
    _form_n[0] += 1
    n = _form_n[0]
    name_lab = f'<label for="name{n}">Ім\'я <span class="req">*</span></label>' if labels else f'<label class="visually-hidden" for="name{n}">Ім\'я</label>'
    com_lab = f'<label for="com{n}">Коментар</label>' if labels else f'<label class="visually-hidden" for="com{n}">Коментар</label>'
    return f'''<form class="form" data-lead-form>
  <input type="hidden" name="subject" value="{html.escape(subject)}">
  <input type="checkbox" name="botcheck" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">
  <div class="field">{name_lab}<input class="input" id="name{n}" name="name" autocomplete="name" placeholder="Ім'я" required></div>
  {phone_field(f"tel{n}", labels)}
  <div class="field">{com_lab}<textarea class="textarea" id="com{n}" name="comment" placeholder="Коментар"></textarea></div>
  <p class="form__status" role="status"></p>
  <button class="btn btn--primary" type="submit">{button}</button>
</form>
<div class="form-success" hidden><h3>Дякуємо за заявку!</h3><p>Наш фахівець зв'яжеться з вами найближчим часом.</p></div>'''


def calc_form():
    """Калькулятор: одразу показує орієнтовну ціну, потім надсилає заявку разом із сумою."""
    rooms = "".join(f'<label class="chip"><input type="radio" name="rooms" value="{r}"><span>{r}</span></label>'
                    for r in ["Студія", "1", "2", "3", "4", "5"])
    pk = "".join(f'<label class="chip chip--pkg"><input type="radio" name="repair_type" value="{n}" data-price="{p}"{" checked" if n == "Стандартний" else ""}><span>{n}<small>{p} $/м²</small></span></label>'
                 for n, p, _ in PACKAGES)
    return f'''<form class="form" data-lead-form data-calc>
  <input type="hidden" name="subject" value="Розрахунок ремонту (калькулятор)">
  <input type="hidden" name="estimate" value="" data-calc-estimate>
  <input type="checkbox" name="botcheck" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">
  <div class="field"><label for="c-area">Площа квартири, м² <span class="req">*</span></label>
    <div class="calc-area"><input type="range" min="20" max="200" step="1" value="64" aria-label="Площа квартири, повзунок" data-calc-range>
    <input class="input" id="c-area" name="area" type="number" min="10" max="2000" step="1" inputmode="numeric" value="64" required data-calc-area></div></div>
  <fieldset class="field" style="border:0;padding:0;margin:0"><legend class="field__label">Пакет ремонту</legend><div class="chips">{pk}</div></fieldset>
  <div class="calc-total" aria-live="polite"><div><small>Орієнтовна вартість</small><strong data-calc-total>≈ 41 600 $</strong></div><span data-calc-formula>64 м² × 650 $</span></div>
  <fieldset class="field" style="border:0;padding:0;margin:0"><legend class="field__label">Кількість кімнат</legend><div class="chips">{rooms}</div></fieldset>
  <div class="form__row">
    <div class="field"><label for="c-name">Ім'я <span class="req">*</span></label><input class="input" id="c-name" name="name" autocomplete="name" placeholder="Ваше ім'я" required></div>
    {phone_field("c-tel", True, "98 123 45 67")}
  </div>
  <p class="form__status" role="status"></p>
  <button class="btn btn--primary" type="submit">Отримати точний кошторис</button>
  <p class="calc-note">Надішлемо в Telegram, Viber або на пошту перелік робіт і матеріалів. Ціна залежить від стану квартири й матеріалів; остаточна сума фіксується в договорі.</p>
</form>
<div class="form-success" hidden><h3>Дякуємо! Заявку отримано.</h3><p>Передзвонимо за 15 хвилин у робочий час ({HOURS}) і підготуємо точний кошторис.</p></div>'''


def posts_grid(prefix, limit=None):
    items = POSTS[:limit] if limit else POSTS
    cards = []
    for slug, title, img in items:
        cards.append(f'<a class="post-card" href="{prefix}post/{slug}"><img src="{img_url(img, prefix, 900)}" alt="{html.escape(title)}" loading="lazy" width="600" height="450"><h3>{html.escape(title)}</h3><time datetime="2025-04-21">21 квітня 2025</time></a>')
    return '<div class="posts">' + "".join(cards) + "</div>"


# ------------------------------------------------------------------
# Шаблон сторінки
# ------------------------------------------------------------------
def nav_links(items, prefix, current):
    out = []
    for path, label in items:
        cur = ' aria-current="page"' if path == current else ""
        out.append(f'<a href="{link(path, prefix)}"{cur}>{label}</a>')
    return "".join(out)


def link(path, prefix):
    """Внутрішнє посилання: відносне, щоб сайт працював і на github.io/назва-репо, і на своєму домені."""
    if path.startswith("http") or path.startswith("mailto:") or path.startswith("tel:"):
        return path
    anchor = ""
    if "#" in path:
        path, anchor = path.split("#", 1)
        anchor = "#" + anchor
    p = path.strip("/")
    if p == "":
        target = "index.html" if PREVIEW else "./"
        if prefix and not PREVIEW:
            target = prefix
        elif prefix:
            target = prefix + "index.html"
        return target + anchor
    return prefix + p + (".html" if PREVIEW else "") + anchor


# Старі адреси сторінок -> нові. Для кожної старої адреси скрипт створює сторінку-перенаправлення
# (GitHub Pages не вміє справжній 301, тому миттєвий meta refresh + canonical — Google вважає це постійним переходом).
REDIRECTS = {
    "/копія-дизайн-проект-1": "/ремонтні-роботи",
    "/копія-технічний-нагляд": "/матеріали-для-ремонту",
    "/розразувати-вартість-ремонту": "/калькулятор-ремонту",
    "/дизайн-проект": "/дизайн-проєкт",
    # старі адреси Wix, які ще є в пошуку Google
    "/portfolio-collections/my-portfolio": "/portfolio",
    "/portfolio-collections/my-portfolio/project-title-4": "/portfolio",
}


def redirect_page(new_path):
    url = SITE_URL + quote(new_path)
    return f'''<!DOCTYPE html>
<html lang="uk">
<head>
<meta charset="utf-8">
<title>Сторінка переїхала | {SITE_NAME}</title>
<link rel="canonical" href="{url}">
<meta http-equiv="refresh" content="0; url={url}">
<script>location.replace({url!r} + location.hash);</script>
</head>
<body><p>Сторінка переїхала: <a href="{url}">{url}</a></p></body>
</html>
'''


def lastmod(fn):
    """Дата останньої зміни сторінки з історії git (щоб у sitemap не було однакових дат)."""
    import subprocess
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", fn], cwd=ROOT,
                             capture_output=True, text=True).stdout.strip()
        if out and subprocess.run(["git", "diff", "--quiet", "HEAD", "--", fn], cwd=ROOT).returncode == 0:
            return out
    except Exception:
        pass
    return date.today().isoformat()


HEADER_NAV = [("/#ceny", "Ціни"), ("/#etapy", "Як ми працюємо"), ("/portfolio", "Ідеї"), ("/відгуки", "Відгуки"), ("/будівництво", "Будівництво")]


def header(prefix, current):
    hnav = "".join(f'<a href="{link(p, prefix)}">{t}</a>' for p, t in HEADER_NAV)
    return f'''<a class="visually-hidden" href="#main">Перейти до змісту</a>
<header class="site-header">
  <div class="container site-header__inner">
    <a class="logo" href="{link('/', prefix)}" aria-label="Platinum Group — на головну"><img src="{prefix}{LOGO_FILE}" alt="Логотип Platinum Group" width="106" height="56"></a>
    <nav class="header-nav" aria-label="Швидкі посилання">{hnav}</nav>
    <div class="header-actions">
      <a class="header-phone" href="tel:{PHONE_LINK}">{PHONE}</a>
      <a class="btn btn--primary header-cta" href="{link('/калькулятор-ремонту', prefix)}">Розрахувати ціну</a>
      <button class="menu-toggle" type="button" data-menu-open aria-controls="site-menu" aria-expanded="false">{ICON_MENU}<span>Меню</span></button>
    </div>
  </div>
</header>
<div class="menu-backdrop" data-menu-close></div>
<aside class="menu-drawer" id="site-menu" aria-hidden="true" aria-label="Меню сайту">
  <div class="menu-drawer__top">
    <span class="menu-drawer__title">Меню</span>
    <button class="menu-close" type="button" data-menu-close aria-label="Закрити меню">
      <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
    </button>
  </div>
  <nav class="menu-drawer__nav" aria-label="Головне меню">{nav_links(MENU, prefix, current)}</nav>
  <a class="btn btn--primary menu-drawer__cta" href="{link('/калькулятор-ремонту', prefix)}">Розрахувати ціну</a>
  <div class="menu-drawer__messengers"><a class="btn btn--outline" href="{TELEGRAM}" target="_blank" rel="noopener">{ICON_TG} Telegram</a><a class="btn btn--outline" href="{VIBER}">{ICON_VB} Viber</a></div>
  <div class="menu-drawer__contacts">
    <a class="menu-drawer__phone" href="tel:{PHONE_LINK}">{PHONE}</a>
    <span class="menu-drawer__hours">{HOURS}</span>
    <a href="mailto:{EMAIL}">{EMAIL}</a>
    <span>{ADDRESS_CITY}, {ADDRESS_STREET}</span>
    {socials()}
  </div>
</aside>'''


def footer(prefix):
    year = date.today().year
    L = lambda p: link(p, prefix)
    return f'''<footer class="site-footer" id="kontakty" data-hide-float>
  <div class="container">
    <div class="site-footer__grid">
      <div>
        <img class="site-footer__logo" src="{prefix}{LOGO_FILE}" alt="Platinum Group" width="121" height="64" loading="lazy">
        <p>Ремонт квартир під ключ і будівництво будинків в Івано-Франківській області, Львові та на Закарпатті.</p>
        {socials()}
      </div>
      <div>
        <h4>Ремонт</h4>
        <ul>
          <li><a href="{L('/')}">Ремонт під ключ</a></li>
          <li><a href="{L('/калькулятор-ремонту')}">Калькулятор вартості</a></li>
          <li><a href="{L('/дизайн-проєкт')}">Дизайн-проєкт</a></li>
          <li><a href="{L('/ремонтні-роботи')}">Роботи. Технагляд</a></li>
          <li><a href="{L('/матеріали-для-ремонту')}">Матеріали</a></li>
          <li><a href="{L('/будівництво')}">Будівництво під ключ</a></li>
        </ul>
      </div>
      <div>
        <h4>Компанія</h4>
        <ul>
          <li><a href="{L('/про-компанію')}">Про компанію</a></li>
          <li><a href="{L('/portfolio')}">Ідеї інтер'єрів</a></li>
          <li><a href="{L('/відгуки')}">Відгуки</a></li>
          <li><a href="{L('/питання-відповідь')}">Питання-відповідь</a></li>
          <li><a href="{L('/blog')}">Блог</a></li>
        </ul>
        <h4 style="margin-top:24px">Де працюємо</h4>
        <ul>
          <li><a href="{L('/ремонт-квартир-львів')}">Ремонт квартир у Львові</a></li>
          <li><a href="{L('/ремонт-квартир-закарпаття')}">Ремонт квартир на Закарпатті</a></li>
          <li><a href="{L('/будівництво-будинків-львів')}">Будівництво у Львові</a></li>
          <li><a href="{L('/будівництво-будинків-закарпаття')}">Будівництво на Закарпатті</a></li>
        </ul>
      </div>
      <div>
        <h4>Контакти</h4>
        <p><a href="tel:{PHONE_LINK}" style="font-size:1.25rem;font-weight:800">{PHONE}</a><br>{HOURS}</p>
        <p>{ADDRESS_CITY}<br>{ADDRESS_STREET}</p>
        <p><a href="mailto:{EMAIL}">{EMAIL}</a></p>
        <div class="site-footer__msg"><a href="{TELEGRAM}" target="_blank" rel="noopener">Telegram</a><a href="{VIBER}">Viber</a></div>
      </div>
    </div>
    <div class="site-footer__bottom">© Platinum Group {year}. Використання матеріалів сайту дозволяється лише за попередньою згодою правовласників.<div class="site-footer__legal">Юридична особа: {LEGAL}</div></div>
  </div>
</footer>
<div class="float-msg" data-float-msg>
  <a class="is-vb" href="{VIBER}" aria-label="Написати у Viber" title="Viber">{ICON_VB}</a>
  <a class="is-tg" href="{TELEGRAM}" target="_blank" rel="noopener" aria-label="Написати в Telegram" title="Telegram">{ICON_TG}</a>
</div>
<nav class="mobile-bar" aria-label="Швидкий зв'язок">
  <a href="tel:{PHONE_LINK}">{ICON_PHONE}Дзвінок</a>
  <a href="{TELEGRAM}" target="_blank" rel="noopener">{ICON_TG}Telegram</a>
  <a href="{VIBER}">{ICON_VB}Viber</a>
  <a class="is-main" href="{L('/калькулятор-ремонту')}">Ціна<br>за 30 с</a>
</nav>'''


def modal():
    return f'''<div class="modal" id="lead-modal" role="dialog" aria-modal="true" aria-labelledby="lead-modal-title">
  <div class="modal__box">
    <button class="modal__close" type="button" data-modal-close aria-label="Закрити">×</button>
    <h3 id="lead-modal-title" data-modal-title>Залиште заявку</h3>
    <p class="text-soft">Залиште контакти — ми передзвонимо, відповімо на запитання та розрахуємо вартість.</p>
    {consult_form("Заявка з сайту", "Надіслати заявку")}
  </div>
</div>
<div class="lightbox" id="lightbox" aria-hidden="true"><img alt=""><button class="lightbox__close" type="button" aria-label="Закрити">✕</button><button class="lightbox__prev" type="button" aria-label="Попереднє фото">‹</button><button class="lightbox__next" type="button" aria-label="Наступне фото">›</button></div>'''


def sidebar(prefix, current):
    return f'''<aside class="sidebar">
  <nav aria-label="Розділи">{nav_links(SIDEBAR, prefix, current)}</nav>
  {socials()}
</aside>'''


def structured_data(meta, canonical, og_img):
    """Розмітка schema.org — допомагає Google показувати компанію, хлібні крихти та статті."""
    import json
    path = meta["path"]
    blocks = []
    business = {
        "@type": "HomeAndConstructionBusiness",
        "@id": SITE_URL + "/#business",
        "name": "Platinum Group",
        "alternateName": ["Platinum Development Group", "Платинум Девелопмент Груп"],
        "url": SITE_URL + "/",
        "logo": SITE_URL + "/" + LOGO_FILE,
        "image": abs_img(OG_IMAGE),
        "telephone": PHONE_LINK,
        "email": EMAIL,
        "priceRange": "$$",
        "address": {"@type": "PostalAddress", "streetAddress": "вул. Галицька, 34б, офіс 402",
                    "addressLocality": "Івано-Франківськ", "addressCountry": "UA"},
        "areaServed": [{"@type": "City", "name": "Івано-Франківськ"}, {"@type": "AdministrativeArea", "name": "Івано-Франківська область"}, {"@type": "City", "name": "Львів"}, {"@type": "AdministrativeArea", "name": "Закарпатська область"}],
        "sameAs": [u for u in [INSTAGRAM, FACEBOOK, TIKTOK] if u],
        "openingHours": ["Mo-Fr 09:00-19:00", "Sa 09:00-17:00"],
        "foundingDate": "2020",
        "numberOfEmployees": {"@type": "QuantitativeValue", "value": 32},
        "hasOfferCatalog": {"@type": "OfferCatalog", "name": "Послуги Platinum Group", "itemListElement": [
            {"@type": "Offer", "itemOffered": {"@type": "Service", "name": n, "url": SITE_URL + "/" + quote(u.strip("/"))}}
            for n, u in [("Ремонт квартир під ключ", "/"), ("Ремонт у новобудові", "/ремонт-у-новобудові"),
                         ("Ремонт вторинного житла", "/ремонт-вторинного-житла"), ("Будівництво будинків під ключ", "/будівництво"),
                         ("Дизайн-проєкт квартири", "/дизайн-проєкт")]]},
        "legalName": "ТОВ «ПЛАТИНУМ Д. ГРУП»",
    }
    if path in ("/", "/про-компанію"):
        blocks.append(business)
        blocks.append({"@type": "WebSite", "@id": SITE_URL + "/#website", "name": SITE_NAME,
                       "url": SITE_URL + "/", "inLanguage": "uk", "publisher": {"@id": SITE_URL + "/#business"}})
    elif path != "/404":
        crumbs = [{"@type": "ListItem", "position": 1, "name": "Головна", "item": SITE_URL + "/"}]
        if path.startswith("/post/"):
            crumbs.append({"@type": "ListItem", "position": 2, "name": "Блог", "item": SITE_URL + "/blog"})
        crumbs.append({"@type": "ListItem", "position": len(crumbs) + 1,
                       "name": meta.get("crumb") or meta["title"].split(" | ")[0], "item": canonical})
        blocks.append({"@type": "BreadcrumbList", "itemListElement": crumbs})
    if path == "/будівництво":
        blocks.append(business)
    if meta.get("ogtype") == "article":
        blocks.append({"@type": "BlogPosting", "headline": meta["title"].split(" | ")[0],
                       "description": meta.get("description", ""), "image": og_img,
                       "datePublished": meta.get("date", "2025-04-21"), "dateModified": meta.get("date", "2025-04-21"),
                       "inLanguage": "uk", "mainEntityOfPage": canonical,
                       "author": {"@type": "Organization", "name": SITE_NAME, "url": SITE_URL + "/"},
                       "publisher": {"@type": "Organization", "name": SITE_NAME, "logo": {"@type": "ImageObject", "url": SITE_URL + "/" + LOGO_FILE}}})
    if not blocks:
        return ""
    data = {"@context": "https://schema.org", "@graph": blocks}
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + "</script>"


def asset_ver():
    """Номер версії стилів і скриптів: змінюється разом із файлами, щоб браузери не брали стару копію з кешу."""
    import hashlib
    h = hashlib.md5()
    for f in ["assets/css/style.css", "assets/js/config.js", "assets/js/main.js", "assets/js/forms.js", "assets/js/reviews.js"]:
        h.update(open(os.path.join(ROOT, f), "rb").read())
    return h.hexdigest()[:8]


V = None


def ga4_tag():
    if not GA4_ID:
        return ""
    return (f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA4_ID}"></script>\n'
            f"<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}gtag('js',new Date());gtag('config','{GA4_ID}');</script>")


def page(meta, body, prefix):
    global V
    V = V or asset_ver()
    path = meta["path"]
    title = meta["title"]
    desc = meta.get("description", "")
    canonical = SITE_URL + (quote(path) if path != "/" else "/")
    og_img = abs_img(meta["og"]) if meta.get("og") else abs_img(OG_IMAGE)
    body_class = meta.get("bodyclass", "")
    layout = meta.get("layout", "default")
    if layout == "sidebar":
        crumbs = f'<div class="breadcrumbs"><a href="{link("/", prefix)}">Platinum Group</a> / {html.escape(meta.get("crumb", title))}</div>'
        main = f'<div class="container with-sidebar">{sidebar(prefix, path)}<div>{crumbs}{body}</div></div>'
    else:
        main = body
    extra_head = meta.get("head", "")
    return f'''<!DOCTYPE html>
<html lang="uk">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{ga4_tag()}
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{canonical}">
<meta name="robots" content="{meta.get('robots', 'index, follow, max-image-preview:large')}">
<meta name="google-site-verification" content="{GOOGLE_VERIFICATION}">
<meta property="og:type" content="{meta.get('ogtype', 'website')}">
<meta property="og:site_name" content="{SITE_NAME}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{og_img}">
<meta property="og:locale" content="uk_UA">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="{prefix}{FAVICON_FILE}">
<link rel="apple-touch-icon" href="{prefix}{TOUCH_ICON_FILE}">
<meta name="theme-color" content="#1D1C1A">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{prefix}assets/css/style.css?v={V}">
{structured_data(meta, canonical, og_img)}
{extra_head}
</head>
<body class="{body_class}">
{header(prefix, path)}
<main id="main">
{main}
</main>
{footer(prefix)}
{modal()}
<script src="{prefix}assets/js/config.js?v={V}"></script>
<script src="{prefix}assets/js/main.js?v={V}" defer></script>
<script src="{prefix}assets/js/forms.js?v={V}" defer></script>
<script src="{prefix}assets/js/reviews.js?v={V}" defer></script>
</body>
</html>
'''


# ------------------------------------------------------------------
# Обробка шматків сторінок
# ------------------------------------------------------------------
def parse(fn):
    raw = open(fn, encoding="utf-8").read()
    head, body = raw.split("\n---\n", 1)
    meta = {}
    for line in head.strip().splitlines():
        k, v = line.split(":", 1)
        meta[k.strip()] = v.strip()
    return meta, body


def render_body(body, prefix):
    body = re.sub(r"\{\{img:([^}|]+)(?:\|(\d+))?\}\}", lambda m: img_url(m.group(1).strip(), prefix, int(m.group(2) or 1920)), body)
    body = re.sub(r"\{\{link:([^}]+)\}\}", lambda m: link(m.group(1).strip(), prefix), body)
    body = re.sub(r"\{\{form:consult(?:\|([^}|]*))?(?:\|([^}]*))?\}\}", lambda m: consult_form(m.group(1) or "Консультація", m.group(2) or "Надіслати"), body)
    body = body.replace("{{form:calc}}", calc_form())
    body = re.sub(r"\{\{posts(?::(\d+))?\}\}", lambda m: posts_grid(prefix, int(m.group(1)) if m.group(1) else None), body)
    body = body.replace("{{telegram}}", TELEGRAM).replace("{{viber}}", VIBER).replace("{{hours}}", HOURS)
    body = re.sub(r"\{\{asset:([^}]+)\}\}", lambda m: prefix + m.group(1).strip(), body)
    body = re.sub(r"\{\{i:(\w+)\}\}", lambda m: ICONS[m.group(1)], body)
    body = body.replace("{{icon:tg}}", ICON_TG).replace("{{icon:vb}}", ICON_VB)
    body = body.replace("{{phone}}", PHONE).replace("{{phone_link}}", PHONE_LINK).replace("{{email}}", EMAIL)
    return body


def out_file(path):
    p = path.strip("/")
    return "index.html" if p == "" else p + ".html"


def main():
    pages = []
    for dirpath, _, files in os.walk(SRC):
        for f in sorted(files):
            if f.endswith(".html"):
                pages.append(os.path.join(dirpath, f))
    sitemap = []
    for fn in pages:
        meta, body = parse(fn)
        path = meta["path"]
        depth = path.strip("/").count("/")
        prefix = "../" * depth
        if meta.get("absolute") == "yes" and not PREVIEW:
            prefix = "/"
        _form_n[0] = 0
        html_out = page(meta, render_body(body, prefix), prefix)
        target = os.path.join(OUT, out_file(path))
        os.makedirs(os.path.dirname(target), exist_ok=True)
        open(target, "w", encoding="utf-8").write(html_out)
        if meta.get("sitemap", "yes") != "no":
            sitemap.append((SITE_URL + (quote(path) if path != "/" else "/"), lastmod(fn)))
        print("  ✓", out_file(path))

    if not PREVIEW:
        for old, new in REDIRECTS.items():
            target = os.path.join(OUT, out_file(old))
            os.makedirs(os.path.dirname(target), exist_ok=True)
            open(target, "w", encoding="utf-8").write(redirect_page(new))
            print("  ↪", out_file(old), "→", new)
        sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
        sm += [f"  <url><loc>{u}</loc><lastmod>{d}</lastmod></url>" for u, d in sitemap]
        sm.append("</urlset>")
        open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8").write("\n".join(sm) + "\n")
        # Список картинок для скрипта завантаження
        with open(os.path.join(ROOT, "_tools", "image-list.txt"), "w", encoding="utf-8") as f:
            for i in sorted(USED_IMAGES):
                f.write(f"https://static.wixstatic.com/media/{i}/v1/fit/w_1920,h_1920,q_85/{i}\t{img_file(i)}\n")
    else:
        # для перегляду копіюємо стилі та скрипти
        import shutil
        shutil.copytree(os.path.join(ROOT, "assets"), os.path.join(OUT, "assets"), dirs_exist_ok=True)
    print(f"Готово: {len(pages)} сторінок, {len(USED_IMAGES)} картинок → {OUT}")


if __name__ == "__main__":
    main()
