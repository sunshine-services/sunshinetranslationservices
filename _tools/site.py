#!/usr/bin/env python3
"""Sunshine sites: keep shared parts in one place and check everything before publishing.

Run from the repository root (folders starting with "_" are never published by GitHub Pages):

    python3 _tools/site.py sync     # copy _partials/ into every page, stamp script versions,
                                    # rebuild the /ru/ /uk/ /de/ language pages and the sitemap
    python3 _tools/site.py check    # pre-publish checks (links, languages, errors, privacy, weight)

Needs: python3; for the browser checks also  pip install playwright && playwright install chromium
"""
import hashlib, html, json, os, re, socket, subprocess, sys, threading, time, urllib.parse
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.getcwd()
CFG = json.load(open(os.path.join(ROOT, '_tools', 'site.json')))
HOST = CFG['host']
LANGS = CFG['langs']                      # e.g. ["en","ru","uk","de"]

def pages():
    out = []
    for d, dirs, fs in os.walk(ROOT):
        dirs[:] = [x for x in dirs if not x.startswith(('.', '_'))]
        for f in fs:
            if f.endswith('.html') and not f.startswith('google'):
                out.append(os.path.relpath(os.path.join(d, f), ROOT))
    return sorted(out)

def read(p): return open(os.path.join(ROOT, p), encoding='utf-8').read()
def write(p, s): open(os.path.join(ROOT, p), 'w', encoding='utf-8').write(s)
def short_hash(p): return hashlib.sha1(open(os.path.join(ROOT, p), 'rb').read()).hexdigest()[:8]

# ---------------------------------------------------------------- sync
def sync():
    changed = []
    for rule in CFG.get('partials', []):           # {"tag": "header", "file": "_partials/header.html", "pages": [...]}
        part = read(rule['file']).strip()
        tag = rule['tag']
        for p in rule['pages']:
            s = read(p)
            new, n = re.subn(r'(?s)<%s\b[^>]*>.*?</%s>' % (tag, tag), lambda m: part, s, count=1)
            if n != 1: print('  !! no <%s> in %s' % (tag, p)); continue
            if new != s: write(p, new); changed.append(p)
    for script in CFG.get('versioned', []):         # e.g. "/site.js"
        v = short_hash(script.lstrip('/'))
        pat = re.compile(r'src="%s(\?v=[^"]*)?"' % re.escape(script))
        for p in pages():
            s = read(p); new = pat.sub('src="%s?v=%s"' % (script, v), s)
            if new != s: write(p, new); changed.append(p)
    built = localize()
    if built:   # language pages carry script versions too
        for script in CFG.get('versioned', []):
            v = short_hash(script.lstrip('/')); pat = re.compile(r'src="%s(\?v=[^"]*)?"' % re.escape(script))
            for p in built:
                s = read(p); new = pat.sub('src="%s?v=%s"' % (script, v), s)
                if new != s: write(p, new)
    print('sync: updated', sorted(set(changed + built)) or 'nothing')


# ---------------------------------------------------------------- language pages
# Search engines read the text that is in a page's HTML, so every language gets its own address:
# /ru/services.html etc. They are snapshots of the English page after the language switch ran, with
# their own title, description and canonical, hreflang links between all versions, and the English
# text in window.EN_BASE so the in-page switch still works from them. Never edit them by hand:
# change the English page or the dictionaries, then run sync.
def _serve():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); port = s.getsockname()[1]; s.close()
    class Q(SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    srv = ThreadingHTTPServer(('127.0.0.1', port), lambda *a, **k: Q(*a, directory=ROOT, **k))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, port

def _url(p): return '/' + (p[:-len('index.html')] if p.endswith('index.html') else p)

def localize():
    L = CFG.get('localize')
    if not L: return []
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print('  !! language pages not built: pip install playwright && playwright install chromium'); return []
    others = [l for l in LANGS if l != 'en']
    src = L['pages']
    paths = {_url(p) for p in src}
    base = 'https://' + HOST
    def alt_block(p):
        u = _url(p)
        lines = ['<link rel="alternate" hreflang="en" href="%s%s">' % (base, u)]
        lines += ['<link rel="alternate" hreflang="%s" href="%s/%s%s">' % (l, base, l, u) for l in others]
        lines.append('<link rel="alternate" hreflang="x-default" href="%s%s">' % (base, u))
        return '<!-- languages -->' + ''.join(lines) + '<!-- /languages -->'
    # 1. the English pages point to their language versions
    for p in src:
        s = read(p)
        s2 = re.sub(r'<!-- languages -->.*?<!-- /languages -->', '', s, flags=re.S)
        s2 = re.sub(r'(<link rel="canonical"[^>]*>)', lambda m: m.group(1) + alt_block(p), s2, count=1)
        # page titles in every language, so the browser tab follows the language switch
        s2 = re.sub(r'<!-- titles -->.*?<!-- /titles -->', '', s2, flags=re.S)
        en_t = html.unescape(re.search(r'<title>(.*?)</title>', s2, re.S).group(1))
        tt = {'en': en_t}; tt.update({l: v[0] for l, v in L['seo'].get(p, {}).items()})
        tj = json.dumps(tt, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
        s2 = s2.replace('</head>', '<!-- titles --><script>window.PAGE_TITLES=%s</script><!-- /titles --></head>' % tj, 1)
        if s2 != s: write(p, s2)
    def relink(h, l):
        def fix(m):
            u = m.group(2)
            for host, ps in [(HOST, paths)] + [(k, set(v)) for k, v in L.get('cross', {}).items()]:
                pre = '' if host == HOST else 'https://' + host
                for lead in (['', 'https://' + host] if host == HOST else ['https://' + host]):
                    if not u.startswith(lead + '/'): continue
                    rest = u[len(lead):]
                    path = re.split(r'[?#]', rest)[0]
                    if path in ps or (path == '/index.html' and '/' in ps):
                        return m.group(1) + lead + '/' + l + rest + '"'
            return m.group(0)
        return re.sub(r'(<a\b[^>]*?\bhref=")([^"]+)"', fix, h)
    built = []
    srv, port = _serve()
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for p in src:
            url = 'http://127.0.0.1:%d%s' % (port, _url(p))
            def load(l):
                ctx = b.new_context(locale='en-US', viewport={'width': 1200, 'height': 900})
                ctx.add_init_script('try{localStorage.setItem(%r,%r)}catch(e){}' % (CFG['lang_key'], l))
                ctx.route(re.compile(r'^(?!http://127\.0\.0\.1).*'), lambda r: r.abort())
                pg = ctx.new_page(); pg.goto(url); pg.wait_for_timeout(700)
                return ctx, pg
            ctx, pg = load('en')
            prop = 'innerHTML' if L.get('base', 'html') == 'html' else 'textContent'
            en = pg.evaluate("(p)=>{const o={};document.querySelectorAll('[data-i]').forEach(n=>{if(!(n.dataset.i in o))o[n.dataset.i]=n[p]});return o}", prop)
            ctx.close()
            for l in others:
                ctx, pg = load(l)
                pg.evaluate("document.documentElement.removeAttribute('style')")
                h = '<!DOCTYPE html>\n' + pg.evaluate('document.documentElement.outerHTML')
                ctx.close()
                seo = L['seo'].get(p, {}).get(l)
                if not seo: print('  !! no title/description for %s [%s]' % (p, l))
                loc = '/' + l + _url(p)
                e = html.escape
                h = re.sub(r'<html[^>]*>', '<html lang="%s" data-pl="%s">' % (l, l), h, count=1)
                if seo:
                    t, d = seo
                    h = re.sub(r'<title>.*?</title>', lambda m: '<title>%s</title>' % e(t, False), h, count=1, flags=re.S)
                    h = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + e(d), h, count=1)
                    h = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + e(t), h, count=1)
                    h = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + e(d), h, count=1)
                h = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m.group(1) + base + loc, h, count=1)
                h = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + base + loc, h, count=1)
                h = re.sub(r'<meta property="og:locale"[^>]*>', '', h)
                h = h.replace('<meta property="og:type"', '<meta property="og:locale" content="%s"><meta property="og:type"' % L['locale'][l], 1)
                h = relink(h, l)
                data = json.dumps(en, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
                h = h.replace('</head>', '<script>window.EN_BASE=%s</script></head>' % data, 1)
                out = os.path.join(l, p)
                os.makedirs(os.path.join(ROOT, os.path.dirname(out) or l), exist_ok=True)
                old = read(out) if os.path.exists(os.path.join(ROOT, out)) else None
                if h != old: write(out, h); built.append(out)
        b.close()
    srv.shutdown()
    # 3. sitemap: every language version, each listing its alternates
    sm = os.path.join(ROOT, 'sitemap.xml')
    keep = []
    if os.path.exists(sm):
        for loc, lm in re.findall(r'<loc>([^<]+)</loc>\s*(?:<lastmod>([^<]*)</lastmod>)?', open(sm).read()):
            u = loc.split(HOST, 1)[1]
            if u in paths or any(u.startswith('/%s/' % l) for l in others): continue
            keep.append((loc, lm))
    today = time.strftime('%Y-%m-%d')
    xs = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for p in src:
        u = _url(p)
        alts = ''.join('<xhtml:link rel="alternate" hreflang="%s" href="%s%s"/>' % (x, base, u if x == 'en' else '/' + x + u) for x in LANGS)
        for l in LANGS:
            xs.append('  <url><loc>%s%s</loc><lastmod>%s</lastmod>%s</url>' % (base, u if l == 'en' else '/' + l + u, today, alts))
    for loc, lm in keep:
        xs.append('  <url><loc>%s</loc>%s</url>' % (loc, '<lastmod>%s</lastmod>' % lm if lm else ''))
    xs.append('</urlset>')
    open(sm, 'w').write('\n'.join(xs) + '\n')
    return built

# ---------------------------------------------------------------- static checks
PHONE = re.compile(r'(?<![\w/=.-])(?:\+?1[\s.-]?)?\(?\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}(?![\w])')
EMAIL = re.compile(r'[\w.+-]+@[\w-]+\.[\w.]+')

def static_checks():
    problems = []
    files = pages()
    ids = {p: set(re.findall(r'\sid="([^"]+)"', read(p))) for p in files}
    for p in files:
        s = read(p)
        for u in re.findall(r'href="([^"]+)"', s):
            if u.startswith('data:') or "'" in u or '+' in u: continue   # data URLs and links built in scripts
            if u.startswith(('mailto:', 'tel:', 'javascript:')): problems.append((p, 'link to ' + u[:40])); continue
            if u.startswith('http') and HOST not in u: continue
            path = u.split('?')[0]
            if path.startswith('http'): path = path.split(HOST, 1)[1] or '/'
            frag = ''
            if '#' in path: path, frag = path.split('#', 1)
            if path == '': tgt = p
            else:
                tgt = os.path.normpath(path if path.startswith('/') else os.path.join(os.path.dirname('/' + p), path)).lstrip('/')
                if tgt in ('', '.'): tgt = 'index.html'
                if os.path.isdir(os.path.join(ROOT, tgt)): tgt = os.path.join(tgt, 'index.html')
            if not os.path.exists(os.path.join(ROOT, tgt)): problems.append((p, 'broken link ' + u))
            elif frag and tgt in ids and frag not in ids[tgt]: problems.append((p, 'missing anchor ' + u))
        size = len(s.encode()) // 1024
        if size > CFG.get('max_kb', 150): problems.append((p, 'page weight %d KB' % size))
    # privacy: no phone numbers or emails in any public text file (contact files .vcf are the exception)
    allow = set(CFG.get('allow_text', []))
    for d, dirs, fs in os.walk(ROOT):
        dirs[:] = [x for x in dirs if not x.startswith(('.', '_'))]
        for f in fs:
            if not f.endswith(('.html', '.js', '.css', '.xml', '.txt', '.json')): continue
            rel = os.path.relpath(os.path.join(d, f), ROOT)
            t = re.sub(r'data:[^"\')\s]+', '', read(rel))
            t = re.sub(r'https?://\S+', '', t)
            for m in PHONE.findall(t) + EMAIL.findall(t):
                if m not in allow: problems.append((rel, 'privacy: ' + m))
    # sitemap entries exist
    sm = os.path.join(ROOT, 'sitemap.xml')
    if os.path.exists(sm):
        for u in re.findall(r'<loc>([^<]+)</loc>', open(sm).read()):
            path = u.split(HOST, 1)[1].lstrip('/') or 'index.html'
            if path.endswith('/'): path += 'index.html'
            if not os.path.exists(os.path.join(ROOT, path)): problems.append(('sitemap.xml', 'missing page ' + u))
    # orphans: files no page links to (infrastructure files are expected)
    linked = set()
    for p in files:
        for u in re.findall(r'''(?:href|src)="([^"#?]+)''', read(p)):
            if u.startswith('http') and HOST not in u: continue
            if u.startswith('http'): u = u.split(HOST, 1)[1]
            t = os.path.normpath(u if u.startswith('/') else os.path.join(os.path.dirname('/' + p), u)).lstrip('/')
            if os.path.isdir(os.path.join(ROOT, t)): t = os.path.join(t, 'index.html')
            linked.add(t or 'index.html')
    for p in files:
        if p != 'index.html' and p not in linked and p not in CFG.get('expected_unlinked', []):
            problems.append((p, 'no page links here'))
    return problems

# ---------------------------------------------------------------- browser checks
def browser_checks():
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return [('-', 'browser checks skipped: pip install playwright && playwright install chromium')]
    s = socket.socket(); s.bind(('127.0.0.1', 0)); port = s.getsockname()[1]; s.close()
    class Q(SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    srv = ThreadingHTTPServer(('127.0.0.1', port), lambda *a, **k: Q(*a, directory=ROOT, **k))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    problems = []
    same_ok = set(CFG.get('same_in_all_languages', []))
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for p in pages():
            if p in CFG.get('skip_browser', []): continue
            url = 'http://127.0.0.1:%d/%s' % (port, p.replace('index.html', ''))
            en = None
            for l in LANGS:
                ctx = b.new_context(viewport={'width': 390, 'height': 800})
                ctx.add_init_script('try{localStorage.setItem(%r,%r)}catch(e){}' % (CFG['lang_key'], l))
                ctx.route(re.compile(r'^(?!http://127\.0\.0\.1).*'), lambda r: r.abort())   # offline: only our own files
                pg = ctx.new_page(); errs = []
                pg.on('pageerror', lambda e: errs.append(str(e)[:120]))
                pg.goto(url); pg.wait_for_timeout(500)
                txt = pg.evaluate("Object.fromEntries([...document.querySelectorAll('[data-i]')].filter(n=>n.offsetParent!==null||n.closest('head')).map(n=>[n.dataset.i,n.textContent.trim()]))")
                for e in errs: problems.append((p, '[%s] script error: %s' % (l, e)))
                if l == 'en': en = txt
                elif en:
                    same = [k for k, v in txt.items() if v and en.get(k) == v and k not in same_ok and re.search(r'[A-Za-z]{3}', v)]
                    if same: problems.append((p, '[%s] untranslated: %s' % (l, ', '.join(sorted(same)[:12]))))
                ctx.close()
        b.close()
    srv.shutdown()
    return problems

def check():
    probs = static_checks() + browser_checks()
    if not probs: print('check: all clear'); return 0
    for p, m in probs: print('  %-28s %s' % (p, m))
    print('check: %d item(s) to look at' % len(probs)); return 1

if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'check'
    if cmd == 'sync': sync()
    elif cmd == 'check': sys.exit(check())
    else: print(__doc__)
