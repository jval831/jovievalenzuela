#!/usr/bin/env python3
"""Build the static pages for jovievalenzuela.com.

Everything the site serves lives in the repo root. Everything in tools/ is
source material and is kept out of the deployment by .vercelignore.

  python3 tools/build.py
      Rebuild index.html, the team pages, resume.html and sitemap.xml.

  python3 tools/build.py --pdf
      Also print resume.pdf (the copy the site serves: no phone number).

  python3 tools/build.py --pdf --send-phone "(555) 555-0100" \
      --send-location "Town, State" --send-out "/path/Jovie Valenzuela Resume.pdf"
      Also print the copy Jovie attaches to applications, with her phone number.
      The phone number is passed on the command line so it never sits in the repo.

Needs: Python 3, google-chrome (for --pdf), and the pip packages qrcode and pypdf.
"""
import argparse
import datetime
import html
import json
import pathlib
import subprocess
import urllib.parse

TOOLS = pathlib.Path(__file__).resolve().parent
ROOT = TOOLS.parent
SITE = "https://jovievalenzuela.com"

WEB_FONTS = (
    '@font-face{font-family:"Inter";src:url("/fonts/inter-var.woff2") format("woff2");'
    "font-weight:100 900;font-style:normal;font-display:swap}"
)
# Static cuts so Chrome embeds real TrueType fonts in the PDF (a variable font
# gets embedded as Type 3 outlines, which some resume parsers read badly).
PRINT_FONTS = "\n".join(
    f'@font-face{{font-family:"{family}";src:url("fonts/{file}.ttf") format("truetype");font-weight:{weight};font-style:normal}}'
    for family, file, weight in [
        ("Inter", "Inter-Regular", 400),
        ("Inter", "Inter-Medium", 500),
        ("Inter", "Inter-SemiBold", 600),
        ("Inter", "Inter-Bold", 700),
        ("Inter Display", "InterDisplay-Bold", 700),
        ("Inter Display", "InterDisplay-ExtraBold", 800),
        ("Inter Display", "InterDisplay-Black", 900),
    ]
)


def fill(template: str, values: dict) -> str:
    for key, value in values.items():
        template = template.replace("{{" + key + "}}", value)
    if "{{" in template:
        start = template.index("{{")
        raise SystemExit(f"unfilled placeholder: {template[start:start + 40]!r}")
    return template


# Vercel Web Analytics. The first tag queues events until the script loads.
ANALYTICS = (
    "<script>window.va=window.va||function(){(window.vaq=window.vaq||[]).push(arguments)};</script>\n"
    '<script defer src="/_vercel/insights/script.js"></script>'
)
# Custom events, so the dashboard shows what visitors did and not only that
# they came: email taps, resume downloads, LinkedIn taps, sign up taps, and
# video plays. No personal data is sent.
TRACKING = """<script>
(function(){
  function t(n,d){try{window.va('event',d?{name:n,data:d}:{name:n})}catch(e){}}
  document.addEventListener('click',function(e){
    var a=e.target&&e.target.closest?e.target.closest('a'):null;if(!a)return;
    var h=a.getAttribute('href')||'';
    if(h.indexOf('mailto:')===0){var l=(a.textContent||'').replace(/\\s+/g,' ').trim();t('Email click',{label:l.indexOf('@')>-1?'Email address button':l.slice(0,60)})}
    else if(h.indexOf('/resume.pdf')===0)t('Resume download');
    else if(h==='/resume')t('Resume opened');
    else if(h.indexOf('linkedin.com')>-1)t('LinkedIn click');
    else if(a.hasAttribute('data-signup')||a.hasAttribute('data-signup-main'))t('Sign up click');
  });
  [].forEach.call(document.querySelectorAll('video'),function(v){
    var s=v.querySelector('source'),id=((s&&s.getAttribute('src'))||'video').replace(/^\\//,'').replace(/\\.mp4$/,''),on=false;
    v.addEventListener('play',function(){if(!on){on=true;t('Video play',{video:id})}});
    v.addEventListener('ended',function(){t('Video finished',{video:id})});
  });
})();
</script>"""


def stamp(path: pathlib.Path, marker: str, content: str) -> None:
    """Replace what sits between <!-- marker:start --> and <!-- marker:end -->.

    live.html and 404.html are written by hand, not built from a template.
    This keeps their analytics tags identical to the built pages.
    """
    text = path.read_text()
    start, end = f"<!-- {marker}:start -->", f"<!-- {marker}:end -->"
    if start not in text or end not in text:
        raise SystemExit(f"{path.name}: missing {start} / {end}")
    head, rest = text.split(start, 1)
    _, tail = rest.split(end, 1)
    path.write_text(f"{head}{start}\n{content}\n{end}{tail}")


OG_DEFAULTS = {
    "OG_TITLE": "Jovie Valenzuela: Game day is my home field.",
    "OG_DESC": "Sport Management major and Division II catcher. Three years running sell-out national softball camps, plus game days with the Lehigh Valley IronPigs. Seeking a summer 2027 front office internship.",
    "OG_IMAGE": SITE + "/og.jpg",
    "OG_ALT": "Jovie Valenzuela. Game day is my home field.",
}


def build_site() -> list:
    template = (TOOLS / "site.template.html").read_text()
    teams = json.loads((TOOLS / "teams.json").read_text())
    (ROOT / "index.html").write_text(
        fill(
            template,
            {
                "TITLE": "Jovie Valenzuela | Summer 2027 front office internship",
                "CANONICAL": SITE + "/",
                "ROBOTS": "index,follow",
                "TOP_BLOCK": "",
                "WHY_BLOCK": "",
                "MAIL_SUBJECT": urllib.parse.quote("Summer 2027 internship"),
                "HERO_TAG": "h1",
                "ANALYTICS": ANALYTICS,
                "TRACKING": TRACKING,
                **OG_DEFAULTS,
            },
        )
    )
    for team in teams:
        subject = urllib.parse.quote(team["subject"])
        why = (
            '\n  <section class="why-sec wrap">\n'
            '    <div class="why">\n'
            f'      <h2>{html.escape(team["heading"])}</h2>\n'
            f'      <p>{html.escape(team["why"])}</p>\n'
            f'      <a class="btn btn-gold" href="mailto:joviearia@gmail.com?subject={subject}">Email me</a>\n'
            "    </div>\n"
            "  </section>\n"
        )
        top = ""
        # A link sent to a team should unfurl with that team's name on it.
        og = dict(OG_DEFAULTS, OG_TITLE=f'Jovie Valenzuela for the {html.escape(team["team"])}')
        plan = team.get("plan")
        if plan:
            share = plan.get("share")
            if share:
                og = {
                    "OG_TITLE": html.escape(share["title"]),
                    "OG_DESC": html.escape(share["description"]),
                    "OG_IMAGE": f'{SITE}/{html.escape(share["image"])}',
                    "OG_ALT": html.escape(share["alt"]),
                }
            video = ""
            if plan.get("video"):
                track = ""
                if plan.get("captions"):
                    track = f'<track kind="captions" src="/{html.escape(plan["captions"])}" srclang="en" label="English" default>'
                video = (
                    f'      <video controls playsinline preload="metadata" poster="/{html.escape(plan["poster"])}">'
                    f'<source src="/{html.escape(plan["video"])}" type="video/mp4">{track}</video>\n'
                )
            steps = "".join(
                f'        <div><h2 class="step-h">{html.escape(h)}</h2><p>{html.escape(p)}</p></div>\n'
                for h, p in plan["steps"]
            )
            cta = ""
            if plan.get("cta"):
                cta_subject = urllib.parse.quote(plan.get("cta_subject", team["subject"]))
                cta = f'      <a class="btn btn-gold" href="mailto:joviearia@gmail.com?subject={cta_subject}">{html.escape(plan["cta"])}</a>\n'
            score = ""
            if plan.get("score"):
                score = f'      <p class="plan-score">{html.escape(plan["score"])}</p>\n'
            top = (
                '  <section class="plan-sec plan-top wrap">\n'
                '    <div class="plan">\n'
                f'      <h1 class="plan-title">{html.escape(plan["title"])}</h1>\n'
                '      <div class="plan-head">\n'
                f"{video}"
                '      <div class="plan-side">\n'
                f"{score}"
                f"{cta}"
                f'      <p class="plan-lede">{html.escape(plan["lede"])}</p>\n'
                "      </div>\n"
                "      </div>\n"
                f'      <div class="plan-steps">\n{steps}      </div>\n'
                f'      <p class="plan-check">{html.escape(plan["check"])}</p>\n'
                "    </div>\n"
                "  </section>\n"
            )
        (ROOT / f'{team["slug"]}.html').write_text(
            fill(
                template,
                {
                    "TITLE": f'Jovie Valenzuela for the {html.escape(team["team"])} | Summer 2027',
                    "CANONICAL": f'{SITE}/{team["slug"]}',
                    "ROBOTS": "noindex,follow",
                    "TOP_BLOCK": top,
                    "WHY_BLOCK": why,
                    "MAIL_SUBJECT": subject,
                    # One h1 per page: on a plan page the plan title is the heading.
                    "HERO_TAG": "h2" if plan else "h1",
                    "ANALYTICS": ANALYTICS,
                    "TRACKING": TRACKING,
                    **og,
                },
            )
        )
    return [team["slug"] for team in teams]


def qr_svg(url: str) -> str:
    import qrcode

    code = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=0)
    code.add_data(url)
    code.make(fit=True)
    matrix = code.get_matrix()
    size = len(matrix)
    path = "".join(
        f"M{x},{y}h1v1h-1z" for y, row in enumerate(matrix) for x, dark in enumerate(row) if dark
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" '
        f'shape-rendering="crispEdges" aria-hidden="true"><path fill="#0E2340" d="{path}"/></svg>'
    )


def resume_html(fonts: str, phone: str, location: str, web: bool = False) -> str:
    template = (TOOLS / "resume.template.html").read_text()
    phone_li = f"        <li>{html.escape(phone)}</li>\n" if phone else ""
    return fill(
        template,
        {
            "FONT_FACES": fonts,
            "PHONE_LI": phone_li,
            "LOCATION": html.escape(location),
            "QR": qr_svg(SITE),
            "ANALYTICS": ANALYTICS if web else "",
            "TRACKING": TRACKING if web else "",
        },
    )


def print_pdf(page: str, out: pathlib.Path) -> None:
    from pypdf import PdfReader, PdfWriter

    source = TOOLS / ".print.html"
    raw = TOOLS / ".print.pdf"
    source.write_text(page)
    try:
        subprocess.run(
            [
                "google-chrome",
                "--headless=new",
                "--no-sandbox",
                "--disable-gpu",
                "--no-pdf-header-footer",
                f"--print-to-pdf={raw}",
                source.as_uri(),
            ],
            check=True,
            capture_output=True,
            timeout=120,
        )
        reader = PdfReader(str(raw))
        if len(reader.pages) != 1:
            raise SystemExit(f"resume printed on {len(reader.pages)} pages; it has to fit on one")
        writer = PdfWriter(clone_from=reader)
        writer.add_metadata(
            {
                "/Title": "Jovie Valenzuela Resume",
                "/Author": "Jovie Valenzuela",
                "/Subject": "Resume, summer 2027 front office internship",
                "/Creator": "jovievalenzuela.com",
            }
        )
        with open(out, "wb") as handle:
            writer.write(handle)
    finally:
        source.unlink(missing_ok=True)
        raw.unlink(missing_ok=True)


def build_sitemap() -> None:
    today = datetime.date.today().isoformat()
    urls = [SITE + "/", SITE + "/resume", SITE + "/resume.pdf"]
    body = "".join(f"  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n" for u in urls)
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + body + "</urlset>\n"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--pdf", action="store_true", help="print resume.pdf with headless Chrome")
    parser.add_argument("--public-location", default="Poconos, Pennsylvania")
    parser.add_argument("--send-phone", default="")
    parser.add_argument("--send-location", default="")
    parser.add_argument("--send-out", default="")
    args = parser.parse_args()

    slugs = build_site()
    print("pages: index, " + ", ".join(slugs))

    (ROOT / "resume.html").write_text(resume_html(WEB_FONTS, "", args.public_location, web=True))
    print("resume.html")

    if args.pdf:
        print_pdf(resume_html(PRINT_FONTS, "", args.public_location), ROOT / "resume.pdf")
        print("resume.pdf")
        if args.send_out:
            print_pdf(
                resume_html(PRINT_FONTS, args.send_phone, args.send_location or args.public_location),
                pathlib.Path(args.send_out),
            )
            print(args.send_out)

    for name in ("live.html", "404.html"):
        stamp(ROOT / name, "analytics", ANALYTICS)
        stamp(ROOT / name, "tracking", TRACKING)
    print("live.html and 404.html analytics tags")

    build_sitemap()
    print("sitemap.xml")


if __name__ == "__main__":
    main()
