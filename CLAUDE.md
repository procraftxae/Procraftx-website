# CraftX Home — project context

Read this before making any change. It records constraints that are **not obvious
from reading the code** and that have already caused one silent production bug.

**Rebrand note (2026-11-29):** this project was built and deployed as
**Procraftx** on **procraftx.ae**. It has since been rebranded to **CraftX
Home** on the new domain **craftxhome.com**; `procraftx.ae` now exists solely
as a 301 redirect to `craftxhome.com` (configured at Vercel's domain-settings
level, not in application code). The old brand name is deliberately kept as
a `alternateName` in the homepage's Schema.org JSON-LD for SEO transition
continuity — do not remove it without asking. The business email and social
media links have **not** migrated to the new brand yet (still
`Procraftx.ae@gmail.com` and the `Procraftx`-named social handles) — don't
assume they match the new domain.

---

## What this project is

An **Eleventy (11ty) + Nunjucks** static site — build-time EN/AR pagination
(every page is rendered twice, once per `lang`, into a fully separate static
HTML file; there is no client-side language-toggle runtime for page body
copy). Key paths:

```
src/                 Nunjucks templates + _data (*.js) + _includes
.eleventy.js          build config + all JSON-LD filter/shortcode logic
scripts/patch-csp.js  auto-patches vercel.json's CSP script-src hashes on every build
styles.css            all styling (single file, served as-is, not processed by Eleventy)
assets/js/main.js     homepage behaviour + its own small EN/AR UI-copy dictionary
assets/js/faq.js      FAQ behaviour + its own small EN/AR UI-copy dictionary
vercel.json           security headers (incl. CSP) — auto-patched, don't hand-edit hashes
.well-known/security.txt
```

`npm run build` (`eleventy && node scripts/patch-csp.js`) regenerates every
root-level and `ar/*.html` file from `src/`. **Never hand-edit a generated
`.html` file** — edit the matching `.njk` template or `_data/*.js` file and
rebuild. (`assets/js/main.js`/`faq.js`'s EN/AR dictionaries are a separate,
smaller runtime mechanism for UI-chrome strings only, not page body copy —
see TRAP 2 below.)

**Photos:** browsers keep `assets/images/*` for a week (Cache-Control in
`vercel.json`), so give a replaced photo a new filename if it must change for
returning visitors at once. After adding or replacing a photo 1100px or wider,
run `python scripts/make-image-sizes.py` (phone-sized copies), then build.

Host: **Vercel**, account `procraftxae-2417` (login: `procraftx.ae@gmail.com`
— unchanged by the rebrand), project `procraftx-website` (internal Vercel
project id, kept as-is — not renamed to match the new brand). Domain
**craftxhome.com** (production domain is `www.craftxhome.com` — apex
redirects to it). DNS for craftxhome.com is at **GoDaddy** (no API access —
DNS changes must be done by the user). The old domain **procraftx.ae**'s DNS
still lives at **Tasjeel** and does **not** need to change — it still points
at Vercel exactly as before; the 301-to-craftxhome.com redirect is handled
entirely in Vercel's domain settings for that domain, not via DNS.

**Git-connected deploys (since 2026-09-01):** this repo is pushed to
`https://github.com/procraftxae/Procraftx-website.git` (private, branch
`main` — repo name kept as-is, not renamed to match the new brand). Pushing
to `main` triggers an automatic Vercel production deploy — there is no more
`vercel --prod` step. Local git identity for this repo is set **locally**
(`Procraftx` / `Procraftx.ae@gmail.com`), not globally — the machine's
global git identity belongs to an unrelated project (ShineX) and must never
be used here. Check with `git config user.email` (no `--global`) if unsure.

There used to be a separate, older Vercel project (team `procraftx`, account
`abdullahalhashmi1`, CLI-only deploys, no Git). It has been fully retired —
domains were removed from it on 2026-09-01 and everything now lives under
`procraftxae-2417`. **Do not deploy there or try to relink `.vercel/` to
it** — if a stray `.vercel/project.json` in this folder still points to the
old `orgId`/`projectId`, delete it; it's stale.

---

## ⚠️ TRAP 1 — CSP script hashes

`vercel.json` whitelists inline scripts by **sha256 hash**, not `unsafe-inline`.
The only inline scripts are the `application/ld+json` structured-data blocks in
`index.html` and `faq.html`.

**Change one character inside a JSON-LD block and its hash changes.** If
`vercel.json` still lists the old hash, browsers block the structured data.
**Nothing looks broken** — the page renders fine — but Google stops receiving the
business schema. Silent failure.

This shipped-and-was-caught once (2026-08-01) when the JSON-LD `description` was
updated to add new specialties.

**After ANY JSON-LD edit, run this from the project root and update
`vercel.json` until both files report MATCH:**

```js
const fs=require('fs'), crypto=require('crypto');
const csp=require('./vercel.json').headers[0].headers
  .find(h=>h.key==='Content-Security-Policy').value;
const allowed=[...csp.matchAll(/'sha256-([^']+)'/g)].map(m=>m[1]);
for(const f of ['index.html','faq.html']){
  const re=/<script(?![^>]*\bsrc=)[^>]*>([\s\S]*?)<\/script>/g; let m;
  const h=fs.readFileSync(f,'utf8');
  while((m=re.exec(h))){
    const x=crypto.createHash('sha256').update(m[1],'utf8').digest('base64');
    console.log(f, allowed.includes(x) ? 'MATCH' : 'MISMATCH -> sha256-'+x);
  }
}
```

---

## ⚠️ TRAP 2 — Arabic translation matches whole text nodes

The EN/AR system walks text nodes and looks each one up **in full** against the
`AR` dictionary in `main.js` / `faq.js`.

Wrapping part of a translated sentence in a tag (`<a>`, `<strong>`, …) **splits
the text node into pieces**, none of which match the dictionary key — that string
then silently stays English in Arabic mode.

- ✅ Add links/emphasis as **separate elements before or after** a paragraph
- ❌ Never insert a tag mid-sentence inside translated copy
- Any new user-visible English string needs a matching `AR` entry, **in both**
  `main.js` and `faq.js` if it appears on both pages

---

## Deploying

**Always ask the user for explicit confirmation before pushing to `main`.**
A push to `main` IS a production deploy now (auto-triggered by Vercel's
GitHub integration) — never push unprompted, even when it's the obvious next
step.

```
git push origin main        # this is the deploy — no separate vercel command
```

`git push` has been observed to get silently blocked by this environment's
own permission layer regardless of retries — if that happens, hand the exact
command to the user to run from their own terminal rather than looping on it.

Changes are local (uncommitted/unpushed) until pushed. `styles.css` and
`main.js` cache hard in browsers — use a cache-busting query string when
verifying, or the old file will appear to "not work".

### Pre-deploy (pre-push) checklist

1. CSP hashes MATCH (script above)
2. `node --check assets/js/main.js && node --check assets/js/faq.js`
3. `node -e "require('./vercel.json')"` — valid JSON
4. No duplicate `id`s, no dead `#anchors`
5. New English strings have `AR` entries
6. Internal/SEO working files still excluded (see below)
7. `git status` — confirm nothing unintended is staged (check `.env.local`,
   `.vercel`, `.claude` are NOT in the diff; they're gitignored but verify)

### After pushing, verify against the live site

Local files being right does not prove the deploy is right. **Note:
`craftxhome.com` (apex) redirects to `www.craftxhome.com` — test paths
against `www`, not the apex, or you'll just see the redirect. `procraftx.ae`
(both apex and `www`) now redirects entirely to `craftxhome.com` — a 200
from `www.procraftx.ae` instead of a redirect means the Vercel-side
redirect config broke, not a code issue.**

```
curl -sSI https://www.craftxhome.com/                       # 200 + headers
curl -sS -o /dev/null -w "%{http_code}" https://www.craftxhome.com/procraftx-keywords.csv   # must be 404
curl -sSI https://www.procraftx.ae/                          # should show a 301 to craftxhome.com
```

---

## Must never become public

`.vercelignore` excludes these. Verify after deploys — they contain keyword
strategy and competitor analysis:

```
*.md  (all SEO research docs, and this file)
keywords.txt, procraftx-keywords.csv, rank_tracker.py
.env*, .vercel, .claude
```

---

## Deliberate decisions (do not "fix" these)

| Decision | Why |
|---|---|
| **DNSSEC left off** | Misconfiguration takes the whole domain offline; HTTPS + HSTS + CAA already cover the DNS-spoofing threat. Only enable via a fully managed Tasjeel toggle. |
| **No separate pages per service** | Client declined the 2 → 9 URL split. Internal linking was done within the existing two pages instead. |
| **No testimonials / no ratings** | The original template testimonials were fabricated and were removed. Do not re-add social proof until real Google reviews exist. No `aggregateRating` schema — self-serving review markup violates Google policy. |
| **Stats wording** | "2 hrs — Typical arrival window" replaced a precise "92 min average", which was an internal scheduling target, not a measured figure. Keep claims defensible. |
| **Third-party review widgets** | Would be blocked by the CSP. Do not add without a deliberate CSP change. |

---

## Security setup

**craftxhome.com (current production domain):** DNS lives at **GoDaddy** and
**must be changed by the user** — give exact Type/Host/Value/TTL values once
the domain is added in Vercel's dashboard (standard values are an apex `A`
record → `76.76.21.21` and a `www` `CNAME` → `cname.vercel-dns.com`, but
confirm the exact values Vercel's dashboard shows after adding the domain,
since these can change). Security hardening (CAA Let's Encrypt-only, SPF
`v=spf1 -all`, DMARC `p=reject`, HSTS preload, `security.txt`) still needs to
be set up on this domain — **not yet done**, unlike procraftx.ae below.

**procraftx.ae (legacy, now a redirect target only):** all security hardening
below is still live and verified, and its DNS **does not need to change** —
it must keep resolving to Vercel exactly as before so Vercel can serve the
301 redirect to craftxhome.com.

CAA (Let's Encrypt only) · SPF `v=spf1 -all` · DMARC `p=reject` · HSTS preload
· CSP with hashes · `www` redirects 308 → apex · security.txt

DNS lives at **Tasjeel**. Their panel labels the value field **"Target"**, and
the root host is **`@`** (using the domain name creates a subdomain — this has
bitten us before).

Two `_vercel` TXT records exist (added 2026-09-01) for Vercel domain-ownership
verification during the account migration. They can stay indefinitely — no
need to remove them. Note: Tasjeel's panel had a bug where two TXT records
sharing the exact same host name (`_vercel`) both showed in the UI but only
one was actually served by their nameservers; if a future TXT record needs a
name already in use, verify with `nslookup -type=TXT <name> ns3.tasjeel.ae`
that it's actually being served, don't trust the panel alone.

---

## Watch dates

- **~mid-Sept 2026** — first TLS renewal since CAA was added on procraftx.ae;
  confirm the padlock
- **Aug 2027** — procraftx.ae's `security.txt` `Expires` needs refreshing
- **Once craftxhome.com's own CAA/HSTS is set up** — add its own watch dates
  here (first TLS renewal, `security.txt` expiry) — not yet scheduled since
  the hardening itself isn't done yet
