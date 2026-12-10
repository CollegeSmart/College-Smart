"""Build the publishable site from index.html.

Writes site/ with one real page per section (each with its own title,
description and canonical address for Google), plus robots.txt,
sitemap.xml and 404.html. Run:  python3 build.py
"""
import json, os, re, shutil, datetime

SRC = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(SRC, 'site')
DOMAIN = 'https://www.college-smart.com'
TODAY = datetime.date.today().isoformat()

PAGES = {
    'home': ('/', 'Best Career Counsellor & Study Abroad Consultant | College Smart',
             'College Smart is a boutique career counselling and college admissions consultancy in Panchkula, Chandigarh and Delhi. 1000+ students guided to top universities in the USA, UK, Canada, Singapore and India.'),
    'about': ('/about/', 'About College Smart | Award-Winning Career Counsellors, Navya Mehta',
              'Meet College Smart, a boutique career and college counselling team founded by Navya Mehta (Kelley School of Business). Winner, Indian Education Awards 2024: Best Education Consultancy (Study Abroad).'),
    'career': ('/career-counselling/', 'Career Counselling for Class 9-12 | Stream & Career Guidance | College Smart',
               'One-to-one career counselling for students in Class 8 to 12: interest and aptitude assessment, stream selection after Class 10, course and career planning, with parents involved at every step.'),
    'admissions': ('/college-admissions/', 'College Admissions & Study Abroad Counselling | USA, UK, Canada | College Smart',
                   'Admission counselling for top universities in the USA, UK, Canada, Europe, Singapore, Australia and India: university shortlisting, essays and SOPs, interviews and scholarships.'),
    'profile': ('/profile-building/', 'Profile Building for Top Universities & Ivy League | College Smart',
                'Build a standout profile for top universities: research, internships, competitions, passion projects and leadership, planned around each student from Class 8 onwards.'),
    'workshops': ('/workshops/', 'Career Guidance Workshops for Schools | College Smart',
                  'Career guidance workshops and university sessions for schools and students: career clarity, stream selection, study abroad and admissions, led by College Smart counsellors.'),
    'shop': ('/merchandise/', 'College Smart Merchandise | Clarity to Career Book & Student Kit',
             'Shop the College Smart Kit, the Clarity to Career book by Navya Mehta, planners, caps and keepsakes for students. Secure online payment.'),
    'book': ('/book-clarity-session/', 'Book a Free Career Counselling Session | College Smart',
             'Book a free clarity session with College Smart. We understand where your child is, where they want to go, and walk you through career counselling and college admissions.'),
}

ORG = {
    "@context": "https://schema.org",
    "@type": ["EducationalOrganization", "ProfessionalService"],
    "@id": DOMAIN + "/#org",
    "name": "College Smart",
    "url": DOMAIN + "/",
    "logo": DOMAIN + "/assets/logo.png",
    "image": DOMAIN + "/assets/hero-graduates.jpg",
    "description": PAGES['home'][2],
    "founder": {"@type": "Person", "name": "Navya Mehta", "jobTitle": "Founder and Career Counsellor",
                "alumniOf": "Indiana University, Kelley School of Business"},
    "award": "Indian Education Awards 2024: Best Education Consultancy (Study Abroad)",
    "memberOf": [{"@type": "Organization", "name": "International Association for College Admission Counseling (IACAC)"}],
    "areaServed": ["Panchkula", "Chandigarh", "Mohali", "New Delhi", "India", "Singapore", "Dubai"],
    "knowsAbout": ["Career counselling", "Stream selection after Class 10", "College admissions", "Study abroad",
                   "University admissions in the USA", "UK university admissions", "Profile building", "Scholarships"],
    "address": {"@type": "PostalAddress", "streetAddress": "287 Industrial Area Phase 2",
                "addressLocality": "Panchkula", "addressRegion": "Haryana", "postalCode": "134113", "addressCountry": "IN"},
    "location": [
        {"@type": "Place", "name": "College Smart Panchkula (corporate office)",
         "address": {"@type": "PostalAddress", "streetAddress": "287 Industrial Area Phase 2", "addressLocality": "Panchkula",
                     "addressRegion": "Haryana", "postalCode": "134113", "addressCountry": "IN"}},
        {"@type": "Place", "name": "College Smart Chandigarh",
         "address": {"@type": "PostalAddress", "streetAddress": "78, Sector 18", "addressLocality": "Chandigarh",
                     "postalCode": "160018", "addressCountry": "IN"}},
        {"@type": "Place", "name": "College Smart Delhi",
         "address": {"@type": "PostalAddress", "streetAddress": "S-430, 1st Floor, GK-1", "addressLocality": "New Delhi",
                     "postalCode": "110048", "addressCountry": "IN"}},
    ],
    "sameAs": ["https://www.instagram.com/collegesmart_",
               "https://www.youtube.com/channel/UCzf5VlIHnkG5cPNGNCy2_FA"],
}


def head(view):
    path, title, desc = PAGES[view]
    url = DOMAIN + path
    blocks = [ORG]
    if view == 'home':
        faq = json.load(open(os.path.join(SRC, 'faq.json')))
        blocks.append({"@context": "https://schema.org", "@type": "FAQPage",
                       "mainEntity": [{"@type": "Question", "name": q,
                                       "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]})
    else:
        blocks.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": DOMAIN + "/"},
            {"@type": "ListItem", "position": 2, "name": title.split(' | ')[0], "item": url}]})
    ld = ''.join('<script type="application/ld+json">%s</script>\n' % json.dumps(b, ensure_ascii=False) for b in blocks)
    titles = {k: v[1] for k, v in PAGES.items()}
    e = lambda t: t.replace('&', '&amp;').replace('"', '&quot;')
    return ('<!doctype html>\n<html lang="en-IN">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n'
            '<base href="/">\n<link rel="icon" href="assets/logo.png">\n'
            '<title>%s</title>\n<meta name="description" content="%s">\n'
            '<link rel="canonical" href="%s">\n<meta name="robots" content="index,follow,max-image-preview:large">\n'
            '<meta property="og:type" content="website"><meta property="og:site_name" content="College Smart">\n'
            '<meta property="og:title" content="%s"><meta property="og:description" content="%s">\n'
            '<meta property="og:url" content="%s"><meta property="og:image" content="%s/assets/hero-graduates.jpg">\n'
            '<meta name="twitter:card" content="summary_large_image">\n'
            '<meta name="geo.region" content="IN-HR"><meta name="geo.placename" content="Panchkula">\n'
            '%s<script>window.CS_TITLES=%s;</script>\n'
            % (e(title), e(desc), url, e(title), e(desc), url, DOMAIN, ld, json.dumps(titles)))


def page(view):
    body = open(os.path.join(SRC, 'index.html')).read()
    # the source has its own <title>/<meta name=description>; head() supplies per-page ones
    body = body.replace('<title>College Smart</title>\n', '', 1)
    body = re.sub(r'<meta name="description"[^>]*>\n', '', body, count=1)
    i = body.index('\n</style>') + len('\n</style>')
    html = head(view) + body[:i] + '\n</head>\n<body>' + body[i:] + '\n</body>\n</html>\n'
    if view != 'home':  # open on the right section before scripts run
        html = html.replace('<div class="view" id="v-home" data-view="home">',
                            '<div class="view" id="v-home" data-view="home" hidden>', 1)
        html = html.replace('id="v-%s" data-view="%s" hidden>' % (view, view),
                            'id="v-%s" data-view="%s">' % (view, view), 1)
    return html


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    for view, (path, _, _) in PAGES.items():
        d = os.path.join(OUT, path.strip('/'))
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w').write(page(view))
    shutil.copy(os.path.join(OUT, 'index.html'), os.path.join(OUT, '404.html'))
    open(os.path.join(OUT, 'robots.txt'), 'w').write('User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n' % DOMAIN)
    from blog_posts import POSTS
    urls_blog = ''.join('  <url><loc>%s/blog/%s/</loc><lastmod>%s</lastmod><priority>0.7</priority></url>\n' % (DOMAIN, b['slug'], b['date']) for b in POSTS)
    urls_blog += '  <url><loc>%s/blog/</loc><lastmod>%s</lastmod><priority>0.7</priority></url>\n' % (DOMAIN, TODAY)
    urls = ''.join('  <url><loc>%s%s</loc><lastmod>%s</lastmod><priority>%s</priority></url>\n'
                   % (DOMAIN, p, TODAY, '1.0' if p == '/' else '0.8') for p, _, _ in PAGES.values())
    open(os.path.join(OUT, 'sitemap.xml'), 'w').write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s</urlset>\n' % (urls + urls_blog))
    build_blog()
    print('built', len(PAGES), 'pages and the blog into', OUT)


BLOG_CSS = """
:root{--ink:#111;--muted:#555;--blue:#EEF8FF;--line:#CFE6F8;--yellow:#FFDE59;--logo:#004884}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;font-family:Montserrat,system-ui,sans-serif;color:var(--ink);background:#fff;line-height:1.75}
a{color:var(--logo)}
.bh{position:sticky;top:0;z-index:5;background:#fff;border-bottom:1px solid var(--line)}
.bh .in{max-width:1180px;margin:auto;padding:.7rem 1rem;display:flex;align-items:center;gap:1rem;justify-content:space-between}
.bh img{height:46px;width:auto;display:block}
.bh nav{display:flex;gap:1.3rem;align-items:center;font-weight:600;font-size:.88rem}
.bh nav a{color:var(--ink);text-decoration:none}
.bh nav a.cta{background:var(--yellow);padding:.75rem 1.2rem;border-radius:999px;font-size:.72rem;letter-spacing:.08em;text-transform:uppercase;font-weight:700}
@media(max-width:760px){.bh nav a:not(.cta){display:none}.bh img{height:38px}.bh nav a.cta{font-size:.62rem;padding:.65rem .9rem}}
.hero{background:var(--blue);padding:3.5rem 1rem 3rem}
.hero .in,.wrap{max-width:760px;margin:auto}
.crumb{font-size:.78rem;color:var(--muted)}.crumb a{color:var(--muted)}
.tag{display:inline-block;font-size:.68rem;font-weight:700;letter-spacing:.18em;text-transform:uppercase;margin:.8rem 0 .4rem}
h1{font-size:clamp(1.9rem,4.5vw,2.9rem);line-height:1.15;letter-spacing:-.02em;margin:.2rem 0 .8rem}
.meta{color:var(--muted);font-size:.85rem}
article{padding:2.5rem 1rem 1rem;max-width:calc(760px + 2rem)!important}
article h2{font-size:1.45rem;line-height:1.3;margin:2.2rem 0 .6rem;letter-spacing:-.01em}
article h3{font-size:1.08rem;margin:1.5rem 0 .3rem}
article li{margin:.35rem 0}
.lede{font-size:1.12rem;color:#222}
.cta-box{max-width:760px;margin:2.5rem auto 3.5rem;padding:2rem;border-radius:22px;background:var(--yellow);display:flex;flex-wrap:wrap;gap:1rem;align-items:center;justify-content:space-between}
.cta-box b{font-size:1.2rem;display:block}.cta-box span{font-size:.92rem}
.cta-box a{background:#000;color:#fff;text-decoration:none;padding:.95rem 1.5rem;border-radius:999px;font-size:.74rem;font-weight:700;letter-spacing:.08em;text-transform:uppercase}
@media(max-width:600px){.cta-box{margin:2rem 1rem 3rem}}
.more{max-width:760px;margin:0 auto 3rem;padding:0 1rem}
.more h2{font-size:1.1rem}
.cards{display:grid;gap:1rem}
.card{display:block;border:1px solid var(--line);border-radius:18px;padding:1.4rem 1.5rem;text-decoration:none;color:var(--ink);background:#fff;transition:transform .15s,box-shadow .15s}
.card:hover{transform:translateY(-2px);box-shadow:0 12px 30px -18px rgba(0,0,0,.35)}
.card .tag{margin:0 0 .3rem}.card h2,.card h3{margin:.1rem 0 .4rem;font-size:1.2rem;line-height:1.35}.card p{margin:0;color:var(--muted);font-size:.92rem}
.list{max-width:860px;margin:auto;padding:2.5rem 1rem 3rem}
footer{background:#000;color:#ccc;padding:2.2rem 1rem;font-size:.85rem}
footer .in{max-width:1180px;margin:auto;display:flex;flex-wrap:wrap;gap:1rem 2rem;justify-content:space-between;align-items:center}
footer a{color:#fff;text-decoration:none;margin-right:1.2rem}
"""


def blog_shell(title, desc, url, ld, inner):
    e = lambda t: t.replace('&', '&amp;').replace('"', '&quot;')
    return ('<!doctype html>\n<html lang="en-IN">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width,initial-scale=1">\n<base href="/">\n'
            '<link rel="icon" href="assets/logo.png">\n<title>%s</title>\n<meta name="description" content="%s">\n'
            '<link rel="canonical" href="%s">\n<meta name="robots" content="index,follow,max-image-preview:large">\n'
            '<meta property="og:type" content="article"><meta property="og:site_name" content="College Smart">\n'
            '<meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:url" content="%s">\n'
            '<meta property="og:image" content="%s/assets/hero-graduates.jpg"><meta name="twitter:card" content="summary_large_image">\n'
            '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
            '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700&display=swap">\n'
            '%s<style>%s</style>\n</head>\n<body>\n'
            '<header class="bh"><div class="in"><a href="/" aria-label="College Smart home"><img src="assets/logo.png" alt="College Smart"></a>'
            '<nav aria-label="Main"><a href="/about/">About</a><a href="/career-counselling/">Career</a><a href="/college-admissions/">Admissions</a><a href="/blog/">Blog</a>'
            '<a class="cta" href="/book-clarity-session/">Book a Clarity Session</a></nav></div></header>\n<main>%s</main>\n'
            '<footer><div class="in"><div><a href="/">Home</a><a href="/about/">About</a><a href="/career-counselling/">Career counselling</a>'
            '<a href="/college-admissions/">College admissions</a><a href="/blog/">Blog</a></div><div>&copy; 2026 College Smart</div></div></footer>\n</body>\n</html>\n'
            % (e(title), e(desc), url, e(title), e(desc), url, DOMAIN, ld, BLOG_CSS, inner))


def build_blog():
    from blog_posts import POSTS
    import datetime as _d
    fmt = lambda d: _d.date.fromisoformat(d).strftime('%-d %B %Y')
    card = lambda b, tag='h2': ('<a class="card" href="/blog/%s/"><span class="tag">%s</span><%s>%s</%s><p>%s</p></a>'
                                % (b['slug'], b['tag'], tag, b['h1'], tag, b['description']))
    for b in POSTS:
        url = '%s/blog/%s/' % (DOMAIN, b['slug'])
        ld = '<script type="application/ld+json">%s</script>\n' % json.dumps({
            "@context": "https://schema.org", "@type": "BlogPosting", "headline": b['h1'], "description": b['description'],
            "datePublished": b['date'], "dateModified": b['date'], "mainEntityOfPage": url,
            "image": DOMAIN + "/assets/hero-graduates.jpg",
            "author": {"@type": "Organization", "name": "College Smart", "url": DOMAIN + "/"},
            "publisher": {"@type": "Organization", "name": "College Smart", "logo": {"@type": "ImageObject", "url": DOMAIN + "/assets/logo.png"}}},
            ensure_ascii=False)
        ld += '<script type="application/ld+json">%s</script>\n' % json.dumps({
            "@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": DOMAIN + "/"},
                {"@type": "ListItem", "position": 2, "name": "Blog", "item": DOMAIN + "/blog/"},
                {"@type": "ListItem", "position": 3, "name": b['h1'], "item": url}]}, ensure_ascii=False)
        others = ''.join(card(o, 'h3') for o in POSTS if o is not b)[:]
        inner = ('<div class="hero"><div class="in"><div class="crumb"><a href="/">Home</a> / <a href="/blog/">Blog</a></div>'
                 '<span class="tag">%s</span><h1>%s</h1><div class="meta">College Smart &middot; %s &middot; %d min read</div></div></div>'
                 '<article class="wrap">%s</article>'
                 '<div class="cta-box"><div><b>Need guidance for your child?</b><span>Book a free clarity session with our counsellors.</span></div>'
                 '<a href="/book-clarity-session/">Book a free session</a></div>'
                 '<section class="more"><h2>More from the blog</h2><div class="cards">%s</div></section>'
                 % (b['tag'], b['h1'], fmt(b['date']), b['read'], b['body'], others))
        d = os.path.join(OUT, 'blog', b['slug'])
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w').write(blog_shell(b['title'], b['description'], url, ld, inner))
    url = DOMAIN + '/blog/'
    ld = '<script type="application/ld+json">%s</script>\n' % json.dumps({
        "@context": "https://schema.org", "@type": "Blog", "name": "College Smart Blog", "url": url,
        "publisher": {"@type": "Organization", "name": "College Smart"},
        "blogPost": [{"@type": "BlogPosting", "headline": b['h1'], "url": '%s%s/' % (url, b['slug'])} for b in POSTS]}, ensure_ascii=False)
    inner = ('<div class="hero"><div class="in"><span class="tag">College Smart Blog</span>'
             '<h1>Career counselling and college admissions, explained</h1>'
             '<div class="meta">Practical guides for students and parents: choosing a stream, planning careers and applying to universities in India and abroad.</div></div></div>'
             '<div class="list"><div class="cards">%s</div></div>'
             '<div class="cta-box"><div><b>Talk to a counsellor</b><span>Book a free clarity session.</span></div><a href="/book-clarity-session/">Book a free session</a></div>'
             % ''.join(card(b) for b in POSTS))
    os.makedirs(os.path.join(OUT, 'blog'), exist_ok=True)
    open(os.path.join(OUT, 'blog', 'index.html'), 'w').write(blog_shell(
        'Career Counselling & Study Abroad Blog | College Smart',
        'Guides for students and parents on choosing a stream after Class 10, career counselling, studying abroad and college admissions, from College Smart.',
        url, ld, inner))


if __name__ == '__main__':
    main()
