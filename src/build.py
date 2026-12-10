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
    urls = ''.join('  <url><loc>%s%s</loc><lastmod>%s</lastmod><priority>%s</priority></url>\n'
                   % (DOMAIN, p, TODAY, '1.0' if p == '/' else '0.8') for p, _, _ in PAGES.values())
    open(os.path.join(OUT, 'sitemap.xml'), 'w').write(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s</urlset>\n' % urls)
    print('built', len(PAGES), 'pages into', OUT)


if __name__ == '__main__':
    main()
