# How this site is built

The repo root is the public site, served as plain static files by Vercel.
Everything in `tools/` is source material and is kept off the public site
(`.vercelignore` skips it and `vercel.json` redirects `/tools/*` home).

## Change the site

1. Edit `tools/site.template.html` (home page and team pages share it),
   `tools/teams.json` (one entry per team page), or
   `tools/resume.template.html` (web resume and both PDFs).
2. Run `python3 tools/build.py --pdf`.
3. Commit and push to `main`. Vercel deploys in about a minute.

Do not edit `index.html`, the team pages, `resume.html` or `resume.pdf` by
hand. The build overwrites them.

## Add a team page

Add an entry to `tools/teams.json` with `slug`, `team`, `heading`, `why` and
`subject`, then rebuild. The page appears at `/<slug>`. Team pages are set to
`noindex` on purpose: they are for the person the link is sent to.

Every team page gets its own link preview title ("Jovie Valenzuela for the
<team>"). A team with a `plan` block (see the Mavericks entry) puts the plan
and its video above everything else, and can also carry:

- `share`: its own link preview title, description and 1200 x 630 image.
- `captions`: a WebVTT file for the video. Captions show by default, because
  most people watch with the sound off. Keep them word for word.

## The hand-written pages

`live.html` (the Winter Break Live event page) and `404.html` are written by
hand. The build only stamps the analytics tags into them, between the
`analytics` and `tracking` comment markers, so do not edit inside those.

In `live.html`:

- Paste the registration link into `SIGNUP_URL` when online sign up opens.
  Every sign up button switches to it.
- Each date has a `data-date`. Sessions that are over dim themselves, and the
  page changes to a "series has wrapped" message after the last one.

## Analytics

Every page loads Vercel Web Analytics and sends these custom events: Email
click, Resume download, Resume opened, LinkedIn click, Sign up click, Video
play and Video finished. The snippets live in `ANALYTICS` and `TRACKING` at
the top of `build.py`. No personal data is sent.

## The two resume PDFs

- `resume.pdf` is the copy the site serves. It has no phone number and uses
  "Poconos, Pennsylvania".
- The copy Jovie attaches to applications has her phone number and town. Build
  it with `--send-phone`, `--send-location` and `--send-out` (see the top of
  `build.py`). The phone number is passed on the command line so it never sits
  in the repo.

The resume is one column on purpose so applicant tracking systems read it in
order. The build stops if it runs past one page.

## Word copy

`node tools/resume-docx.js <out.docx> [phone] [location]` builds the Word
resume. Keep its wording in step with `resume.template.html`.

## Requirements

Python 3, Google Chrome (for `--pdf`), `pip install qrcode pypdf`, and the
`docx` npm package for the Word copies.
`tools/fonts/` holds static cuts of Inter (SIL Open Font License) so the PDFs
embed real fonts. `tools/originals/` holds the uncropped photos.
