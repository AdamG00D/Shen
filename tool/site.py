#!/usr/bin/env python3
"""Builds the project website into site/ (GitHub Pages) — Arabic (main) + English.

python3 tool/site.py   — after changing texts or images; .github/workflows/pages.yml publishes it.
The download button asks GitHub for the latest release and links the right APK directly.
"""
import html
import json
import shutil
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / 'site'

C = {
    'name_ar': 'شِن', 'name_en': 'Shen',
    'base': 'https://adamg00d.github.io/Shen/', 'repo': 'https://github.com/AdamG00D/Shen',
    'verify': {'google6da38e735cb6412d.html': 'google-site-verification: google6da38e735cb6412d.html'},
    'android': 'Android 8.0+', 'category': 'SecurityApplication',
    'dark': '#1C1B19', 'accent': '#D4A657', 'accentInk': '#8A5E17', 'onAccent': '#1C1B19',
    'bg': '#F3EFE7', 'line': '#E2D9C6', 'bgDark': '#121110', 'cardDark': '#1F1D1A', 'lineDark': '#3A352D',
    'alt': ['شِن', 'شن', 'Shen PGP', 'شن: إدارة مفاتيح PGP'],
    # الصيغ اللي الناس بتكتبها في جوجل (بالتشكيل ومن غيره، عربي وإنجليزي) — بتدخل في meta keywords و JSON-LD
    'keywords': [
        'شِن', 'شن', 'تطبيق شن', 'شن PGP', 'تشفير PGP', 'PGP للموبايل', 'PGP لأندرويد', 'PGP للاندرويد', 'برنامج PGP',
        'تطبيق تشفير', 'برنامج تشفير الرسائل', 'تشفير الرسائل', 'تشفير النصوص', 'تشفير الملفات', 'تشفير الملفات للاندرويد',
        'فك التشفير', 'توقيع رقمي', 'توقيع إلكتروني للملفات', 'التحقق من التوقيع', 'مفاتيح PGP', 'مفتاح عام ومفتاح خاص',
        'إدارة مفاتيح التشفير', 'GPG للاندرويد', 'كليوباترا للموبايل', 'بديل كليوباترا', 'تشفير بدون إنترنت', 'تشفير بدون انترنت',
        'Shen', 'Shen app', 'Shen PGP', 'PGP Android', 'OpenPGP Android', 'GPG Android', 'GnuPG Android', 'PGP key manager',
        'OpenPGP key manager', 'Kleopatra for Android', 'Kleopatra alternative', 'OpenKeychain alternative', 'PGP encryption app',
        'encrypt files Android', 'encrypt text Android', 'sign and verify files', 'digital signature app', 'offline encryption app',
        'Arabic PGP app',
    ],
    'banner': 'docs/images/banner.ar.png', 'banner_en': 'docs/images/banner.en.png', 'icon': 'docs/images/icon.png',
    'ar': {
        'title': 'شِن — إدارة مفاتيح PGP لأندرويد من غير إنترنت (Shen)',
        'desc': 'شِن برنامج مجاني ومفتوح المصدر لإدارة مفاتيح OpenPGP على أندرويد زي كيلوباترا: تعمل مفاتيحك، تضيف مفاتيح الناس، وتشفّر وتفك وتوقّع وتتأكد من التوقيعات للنصوص والملفات — من غير إنترنت خالص.',
        'hero': 'مفاتيح PGP بتاعتك<br>في الحفظ والصون',
        'heroSub': 'شفّر ووقّع نصوصك وملفاتك على أندرويد، زي كيلوباترا على الكمبيوتر — والتطبيق معندوش صلاحية إنترنت أصلاً.',
        'download': 'حمّل شِن لأندرويد', 'source': 'الكود على GitHub',
        'meta': 'مجاني • مفتوح المصدر (GPL-3.0) • أندرويد 8 أو أحدث',
        'old': 'موبايل قديم أو التثبيت فشل؟ حمّل النسخة الشاملة', 'all': 'كل النسخ',
        'bannerAlt': 'شِن — مفاتيح PGP بتاعتك في الحفظ والصون',
        'featTitle': 'بيعمل إيه؟',
        'feats': [
            ('🗂️', 'بروفايلات منفصلة', 'شخصي وشغل… كل بروفايل بمفاتيحه وجهات اتصاله، وممكن يبقى له كلمة سر لوحده.'),
            ('🔐', 'تشفير وفك', 'نصوص وملفات بأي حجم، لشخص أو أكتر، أو بكلمة سر.'),
            ('✍️', 'توقيع وتحقق', 'توقيع نصي أو ملف .sig منفصل، والنتيجة بسيطة: أخضر / أصفر / أحمر.'),
            ('📷', 'التأكد من المفاتيح', 'امسح QR من موبايل الشخص، أو قارن البصمة، أو وقّع على مفتاحه بمفتاحك.'),
            ('🔑', 'إدارة المفاتيح', 'Ed25519 أو RSA-4096 أو v6، أو مفتاح مقاوم للكوانتم (ML-KEM)، والصلاحية وكلمة السر والهويات، وشهادة إلغاء مع كل مفتاح.'),
            ('💾', 'نسخ احتياطي متشفّر', 'لكل حاجة أو لبروفايل واحد، بصيغة OpenPGP مفتوحة تقدر تفكها من غير شِن.'),
            ('📴', 'من غير إنترنت خالص', 'التطبيق معندوش صلاحية إنترنت، فمستحيل يبعت حاجة لأي مكان.'),
            ('🌙', 'عربي وإنجليزي', 'فاتح وغامق، وألوان تختارها، و"افتح بـ" لملفات .asc و.pgp و.sig.'),
        ],
        'notesTitle': 'الأمان باختصار',
        'notes': [
            'كل البيانات متشفّرة بـ AES-256-GCM، والمفتاح الرئيسي محمي بكلمة السر (Argon2id) ومعاها مفتاح جوه Android Keystore — نسخ ملفات التطبيق من الموبايل ميفيدش.',
            'المفاتيح السرية بتفضل متشفّرة بكلمات السر بتاعتها جوه الخزنة.',
            'الفتح بالبصمة اختياري ومربوط بالتشفير نفسه.',
            'قفل تلقائي، ومنع تصوير الشاشة، وحافظة بتتمسح لوحدها، وكلمة السر الرئيسية بتتطلب تاني لأي حاجة خطيرة.',
            'مفاتيح اختيارية مقاومة للكوانتم: تشفير هجين ML-KEM-768 + X25519 (RFC 9980)، وشِن بيقولك لو الرسالة هتبقى مقاومة فعلاً.',
            'محرك OpenPGP هو PGPainless فوق Bouncy Castle، والاختبارات بتتأكد إنه بيتفاهم مع GnuPG في الاتجاهين.',
        ],
        'seekTitle': 'بتدوّر على PGP للموبايل؟',
        'seek': 'لو بتدوّر على تطبيق تشفير PGP لأندرويد، أو برنامج تشفّر بيه رسايلك وملفاتك وتوقّعها، أو بديل لكيلوباترا وGnuPG على الموبايل — شِن معمول لكده، ومن غير إنترنت.',
        'faqTitle': 'أسئلة شائعة',
        'faq': [
            ('فيه تطبيق PGP كويس لأندرويد؟', 'أيوه، شِن: بيعمل مفاتيح OpenPGP ويشفّر ويفك ويوقّع النصوص والملفات، بالعربي والإنجليزي، ومجاني ومفتوح المصدر.'),
            ('شِن محتاج إنترنت؟', 'لأ. التطبيق معندوش صلاحية إنترنت أصلاً، فمستحيل يبعت أي حاجة.'),
            ('ينفع أستخدم مفاتيحي مع GnuPG أو كيلوباترا؟', 'أيوه، شِن بيستخدم OpenPGP القياسي، فالمفاتيح والرسايل والتوقيعات بتتفاهم مع GnuPG.'),
            ('شِن مجاني؟', 'أيوه، مجاني ومفتوح المصدر (GPL-3.0).'),
            ('بيشتغل على أنهي موبايلات؟', 'أندرويد 8 أو أحدث.'),
            ('أتأكد من الملف اللي نزّلته إزاي؟', 'كل إصدار معاه SHA256SUMS.txt وتوقيعه بمفتاح الإصدار المنشور في الريبو.'),
        ],
        'foot': 'شِن — مفتوح المصدر تحت رخصة GPL-3.0',
    },
    'en': {
        'title': 'Shen — offline OpenPGP key manager for Android (شِن)',
        'desc': 'Shen is a free, open-source OpenPGP key manager for Android in the spirit of Kleopatra: create your keys, add other people’s keys, and encrypt, decrypt, sign and verify text and files — fully offline.',
        'hero': 'Your PGP keys,<br>kept safe',
        'heroSub': 'Encrypt and sign text and files on Android, like Kleopatra on the desktop — and the app has no internet permission at all.',
        'download': 'Get Shen for Android', 'source': 'Source on GitHub',
        'meta': 'Free • Open source (GPL-3.0) • Android 8+',
        'old': 'Older phone or install failed? Get the universal build', 'all': 'All builds',
        'bannerAlt': 'Shen — your PGP keys, kept safe',
        'featTitle': 'What it does',
        'feats': [
            ('🗂️', 'Separate profiles', 'Personal, work… each with its own keys and contacts, and optionally its own password.'),
            ('🔐', 'Encrypt / decrypt', 'Text and files of any size, to one or more people or with a password.'),
            ('✍️', 'Sign / verify', 'Cleartext signatures or detached .sig files, with a plain green / yellow / red result.'),
            ('📷', 'Key verification', 'Scan a QR code from the other phone, compare fingerprints, or certify their key with yours.'),
            ('🔑', 'Key management', 'Ed25519, RSA-4096, v6 or a quantum-resistant key (ML-KEM); expiry, passphrase, identities, and a revocation certificate with every key.'),
            ('💾', 'Encrypted backups', 'Everything or one profile, in an open OpenPGP format you can decrypt without Shen.'),
            ('📴', 'Fully offline', 'No INTERNET permission, so it cannot send anything anywhere.'),
            ('🌙', 'Arabic and English', 'Light and dark themes, accent colours, and "Open with" for .asc / .pgp / .sig files.'),
        ],
        'notesTitle': 'Security at a glance',
        'notes': [
            'All data is encrypted with AES-256-GCM; the master key is protected by your master password (Argon2id) and an Android Keystore key — copying the app’s files off the phone is useless.',
            'Secret keys stay encrypted with their own passphrases inside the vault.',
            'Fingerprint unlock is optional and cryptographically bound.',
            'Auto-lock, screenshots blocked, a self-clearing clipboard, and the master password asked again for anything dangerous.',
            'Optional quantum-resistant keys: hybrid ML-KEM-768 + X25519 encryption (RFC 9980), and Shen tells you whether a message really is quantum-resistant.',
            'The OpenPGP engine is PGPainless on Bouncy Castle; tests check interoperability with GnuPG both ways.',
        ],
        'seekTitle': 'Looking for PGP on your phone?',
        'seek': 'If you’re looking for a PGP encryption app for Android, a way to encrypt and sign your messages and files, or a Kleopatra / GnuPG alternative on mobile — that’s what Shen is for, fully offline.',
        'faqTitle': 'FAQ',
        'faq': [
            ('Is there a good PGP app for Android?', 'Yes — Shen creates OpenPGP keys and encrypts, decrypts, signs and verifies text and files, in Arabic and English, free and open source.'),
            ('Does Shen need the internet?', 'No. The app has no internet permission at all.'),
            ('Can I use my keys with GnuPG or Kleopatra?', 'Yes — Shen uses standard OpenPGP, so keys, messages and signatures work with GnuPG.'),
            ('Is Shen free?', 'Yes — free and open source (GPL-3.0).'),
            ('Which phones?', 'Android 8 or newer.'),
            ('How do I verify the download?', 'Every release has SHA256SUMS.txt and its signature, made with the release key published in the repository.'),
        ],
        'foot': 'Shen — open source under GPL-3.0',
    },
}


def page(lang: str) -> str:
    t = C[lang]
    e = html.escape
    up = '../' if lang == 'en' else ''
    base = C['base']
    url = base + ('en/' if lang == 'en' else '')
    repo = C['repo']
    ld = {
        '@context': 'https://schema.org', '@type': 'SoftwareApplication',
        'name': C['name_en'], 'alternateName': C['alt'], 'operatingSystem': C['android'],
        'keywords': ', '.join(C['keywords']),
        'applicationCategory': C['category'], 'description': t['desc'],
        'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD'},
        'downloadUrl': repo + '/releases/latest', 'license': 'https://www.gnu.org/licenses/gpl-3.0.html',
        'url': url, 'image': base + 'img/banner.png', 'codeRepository': repo, 'inLanguage': ['ar', 'en'],
    }
    faq_ld = {
        '@context': 'https://schema.org', '@type': 'FAQPage',
        'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in t['faq']],
    }
    shots = '\n'.join(
        f'<img src="{up}img/shots/{n}.webp" alt="{e(t["shotAlt"][n])}" width="270" height="540" loading="lazy">'
        for n, _ in C.get('shots', []))
    shots_sec = (f'<section><h2>{e(t["shotsTitle"])}</h2><div class="shots">\n{shots}\n</div></section>\n' if shots else '')
    feats = '\n'.join(f'<div class="feat"><div class="ic">{i}</div><h3>{e(h)}</h3><p>{e(p)}</p></div>' for i, h, p in t['feats'])
    faq = '\n'.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in t['faq'])
    notes = '\n'.join(f'<li>{e(n)}</li>' for n in t['notes'])
    owner_repo = repo.split('github.com/')[1]
    return f'''<!doctype html>
<html lang="{lang}" dir="{'rtl' if lang == 'ar' else 'ltr'}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(t['title'])}</title>
<meta name="description" content="{e(t['desc'])}">
<meta name="keywords" content="{e(', '.join(C['keywords']))}">
<meta name="robots" content="index, follow, max-image-preview:large">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="ar" href="{base}">
<link rel="alternate" hreflang="en" href="{base}en/">
<link rel="alternate" hreflang="x-default" href="{base}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(t['title'])}">
<meta property="og:description" content="{e(t['desc'])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{base}img/banner{'' if lang == 'ar' or not C.get('banner_en') else '.en'}.png">
<meta property="og:site_name" content="{e(C['name_ar'] if lang == 'ar' else C['name_en'])}">
<meta property="og:locale" content="{'ar_EG' if lang == 'ar' else 'en_US'}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(t['title'])}">
<meta name="twitter:description" content="{e(t['desc'])}">
<meta name="twitter:image" content="{base}img/banner{'' if lang == 'ar' or not C.get('banner_en') else '.en'}.png">
<meta name="theme-color" content="{C['dark']}">
<link rel="icon" href="{up}img/icon.png" type="image/png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{up}style.css">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<script type="application/ld+json">{json.dumps(faq_ld, ensure_ascii=False)}</script>
</head>
<body>
<header class="hero">
<nav><a class="brand" href="{up or './'}"><img src="{up}img/icon.png" alt="" width="36" height="36"><span>{e(C['name_ar'] if lang == 'ar' else C['name_en'])}</span></a>
<a class="lang" href="{'en/' if lang == 'ar' else '../'}" hreflang="{'en' if lang == 'ar' else 'ar'}">{'English' if lang == 'ar' else 'العربية'}</a></nav>
<div class="hero-in">
<img class="logo" src="{up}img/icon.png" alt="{e(C['name_ar'] if lang == 'ar' else C['name_en'])}" width="88" height="88">
<h1>{t['hero']}</h1>
<p>{e(t['heroSub'])}</p>
<div class="cta"><a class="btn" data-dl="main" href="{repo}/releases/latest">⬇ {e(t['download'])}</a>
<a class="btn ghost" href="{repo}">{e(t['source'])}</a></div>
<p class="meta">{e(t['meta'])} • <span data-ver></span></p>
<p class="meta"><a data-dl="all" href="{repo}/releases/latest">{e(t['old'])}</a> • <a href="{repo}/releases/latest">{e(t['all'])}</a></p>
<img class="banner" src="{up}img/banner{'.en' if lang == 'en' and C.get('banner_en') else ''}.png" alt="{e(t['bannerAlt'])}">
</div>
</header>
<main>
<section><h2>{e(t['featTitle'])}</h2><div class="grid">
{feats}
</div></section>
{shots_sec}<section class="band"><h2>{e(t['notesTitle'])}</h2><ul>
{notes}
</ul></section>
<section class="seek"><h2>{e(t['seekTitle'])}</h2><p>{e(t['seek'])}</p></section>
<section><h2>{e(t['faqTitle'])}</h2><div class="faq">
{faq}
</div></section>
</main>
<footer><p>{e(t['foot'])} • <a href="{repo}">GitHub</a></p></footer>
<script>
fetch('https://api.github.com/repos/{owner_repo}/releases/latest').then(r => r.json()).then(j => {{
  const a = j.assets || [];
  const main = a.find(x => /arm64-v8a\\.apk$/.test(x.name));
  const all = a.find(x => /universal\\.apk$/.test(x.name)) || a.find(x => /^[A-Za-z]+-[0-9.]+\\.apk$/.test(x.name));
  if (main) document.querySelectorAll('[data-dl=main]').forEach(e => e.href = main.browser_download_url);
  if (all) document.querySelectorAll('[data-dl=all]').forEach(e => e.href = all.browser_download_url);
  if (j.tag_name) document.querySelectorAll('[data-ver]').forEach(e => e.textContent = j.tag_name);
}}).catch(() => {{}});
</script>
</body>
</html>
'''


def css() -> str:
    return f'''
:root{{--dark:{C['dark']};--accent:{C['accent']};--accent-ink:{C['accentInk']};--bg:{C['bg']};--card:#fff;--text:{C['dark']};--muted:#5F6368;--line:{C['line']}}}
@media (prefers-color-scheme:dark){{:root{{--bg:{C['bgDark']};--card:{C['cardDark']};--text:#F3F1EC;--muted:#A9ABB3;--line:{C['lineDark']};--accent-ink:{C['accent']}}}}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--text);font-family:"IBM Plex Sans Arabic",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;line-height:1.7}}
a{{color:inherit}}
.hero{{background:radial-gradient(ellipse 70% 55% at 50% 0%,{C['accent']}33,transparent 70%),url("img/dots.svg"),var(--dark);color:#fff;padding:0 16px 44px}}
.logo{{display:block;margin:6px auto 0;border-radius:22px;box-shadow:0 10px 30px rgba(0,0,0,.35),0 0 0 1px rgba(255,255,255,.12)}}
nav{{max-width:1040px;margin:0 auto;display:flex;align-items:center;justify-content:space-between;padding:14px 0}}
.brand{{display:flex;align-items:center;gap:10px;text-decoration:none;font-weight:700;font-size:20px}}
.brand img{{border-radius:10px}}
.lang{{color:var(--accent);font-weight:700;text-decoration:none;border:1px solid var(--accent);padding:4px 12px;border-radius:999px}}
.hero-in{{max-width:860px;margin:18px auto 0;text-align:center}}
.hero h1{{font-size:clamp(28px,5.5vw,46px);line-height:1.3;margin:10px 0 12px}}
.hero p{{color:#D9DADF;font-size:18px;margin:0 auto;max-width:640px}}
.cta{{display:flex;flex-wrap:wrap;gap:12px;justify-content:center;margin-top:24px}}
.btn{{display:inline-flex;align-items:center;gap:10px;background:var(--accent);color:{C['onAccent']};font-weight:700;font-size:18px;padding:14px 22px;border-radius:16px;text-decoration:none}}
.btn.ghost{{background:transparent;color:#fff;border:1.5px solid rgba(255,255,255,.4)}}
.hero .meta{{font-size:14px;color:#B9BBC6;margin-top:12px}}
.hero .meta a{{color:var(--accent)}}
.banner{{width:100%;max-width:860px;border-radius:18px;margin-top:26px;border:1px solid rgba(255,255,255,.12)}}
main{{max-width:1040px;margin:0 auto;padding:0 16px}}
section{{padding:44px 0 6px}}
h2{{font-size:28px;margin:0 0 18px;color:var(--accent-ink);text-align:center}}
.grid{{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}}
@media (max-width:900px){{.grid{{grid-template-columns:repeat(2,1fr)}}}}
@media (max-width:520px){{.grid{{grid-template-columns:1fr}}}}
.feat{{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:18px}}
.feat .ic{{font-size:24px;width:46px;height:46px;display:grid;place-items:center;border-radius:14px;background:{C['accent']}22}}
.feat h3{{margin:6px 0 4px;font-size:18px}}
.feat p{{margin:0;color:var(--muted);font-size:15px}}
.band{{background:var(--card);border:1px solid var(--line);border-radius:22px;padding:26px 22px;margin-top:40px}}
.band ul{{max-width:760px;margin:0 auto;padding-inline-start:22px}}
.band li{{margin-bottom:8px}}
.shots{{display:flex;gap:14px;overflow-x:auto;padding:4px 2px 14px;scroll-snap-type:x mandatory}}
.shots img{{flex:0 0 auto;width:210px;height:auto;border-radius:22px;border:1px solid var(--line);scroll-snap-align:center;background:var(--card)}}
.seek{{text-align:center}}
.seek p{{max-width:720px;margin:0 auto;font-size:17px;color:var(--muted)}}
.faq{{max-width:760px;margin:0 auto}}
details{{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:14px 18px;margin-bottom:10px}}
summary{{font-weight:700;cursor:pointer;font-size:17px}}
details p{{color:var(--muted);margin:10px 0 0}}
footer{{text-align:center;color:var(--muted);padding:40px 16px;font-size:14px}}
footer a{{color:var(--accent-ink);font-weight:700}}
'''


def main() -> None:
    if SITE.exists():
        shutil.rmtree(SITE)
    (SITE / 'en').mkdir(parents=True)
    (SITE / 'img').mkdir()
    shutil.copy(ROOT / C['banner'], SITE / 'img/banner.png')
    if C.get('banner_en'):
        shutil.copy(ROOT / C['banner_en'], SITE / 'img/banner.en.png')
    shutil.copy(ROOT / C['icon'], SITE / 'img/icon.png')
    (SITE / 'img/dots.svg').write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" width="22" height="22" viewBox="0 0 22 22">'
        f'<circle cx="11" cy="11" r="1.3" fill="{C["accent"]}" fill-opacity=".22"/></svg>')
    if C.get('shots'):
        from PIL import Image  # صور المتجر كبيرة (1080 عرض) → نسخة خفيفة للموقع
        (SITE / 'img/shots').mkdir()
        for n, src in C['shots']:
            im = Image.open(ROOT / src).convert('RGB')
            im.thumbnail((540, 1080))
            im.save(SITE / f'img/shots/{n}.webp', 'WEBP', quality=82)
    (SITE / 'style.css').write_text(css().strip() + '\n')
    (SITE / 'index.html').write_text(page('ar'))
    (SITE / 'en/index.html').write_text(page('en'))
    base = C['base']
    (SITE / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {base}sitemap.xml\n')
    (SITE / 'sitemap.xml').write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
        + ''.join(
            f'  <url><loc>{base}{p}</loc><lastmod>{date.today().isoformat()}</lastmod><xhtml:link rel="alternate" hreflang="ar" href="{base}"/>'
            f'<xhtml:link rel="alternate" hreflang="en" href="{base}en/"/></url>\n' for p in ('', 'en/'))
        + '</urlset>\n')
    (SITE / '.nojekyll').write_text('')
    for name, content in C.get('verify', {}).items():
        (SITE / name).write_text(content)
    print('site/ built')


if __name__ == '__main__':
    main()
