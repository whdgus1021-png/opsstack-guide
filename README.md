# OpsStack Guide

Static review site for small agencies: automation engines, CRMs and the reporting stack around them.
Published with GitHub Pages at `https://whdgus1021-png.github.io/opsstack-guide/`.

## Structure

```
index.html                      home + methodology
make-vs-zapier-vs-n8n.html      flagship comparison
zapier-alternatives-task-limits.html
zapier-pricing-explained.html        all 17 task tiers, cost per 1,000, action rates
n8n-self-host-vs-cloud.html
hubspot-starter-vs-free-crm.html
client-reporting-automation.html
monday-vs-clickup-client-tracking.html
best-crm-automation-stack-under-100.html   stack pricing under $100/month
make-alternatives-client-sub-accounts.html  client sub-accounts across Make, systeme.io, GoHighLevel, n8n, Zapier
systeme-io-vs-kajabi-pricing.html     funnel builder pricing, cost per 1,000 contacts, eight-client bill
skool-vs-circle-vs-whop-fees.html     paid-community platforms: fees, break-even revenue, bill at 40 and 200 members
about.html                      editorial policy
affiliate-disclosure.html       FTC 16 CFR 255 disclosure
privacy.html
404.html
assets/client-report-template.csv
styles.css                      single stylesheet, no build step
sitemap.xml · robots.txt · .nojekyll
```

No build step, no framework, no cookies. One 2 KB cookie-free page counter (GoatCounter) runs in the browser and nothing else does. Edit the HTML and push.

## Swapping in affiliate codes

Every outbound vendor link that can become an affiliate link carries `data-aff="<key>"`:

| key | vendor | where the affiliate parameter goes |
| --- | --- | --- |
| `make` | Make | `https://www.make.com/en/register?pc=<code>` |
| `zapier` | Zapier | `https://zapier.com/sign-up?<param>` |
| `n8n` | n8n | `https://n8n.io/?<param>` or the partner link n8n issues |
| `systeme` | systeme.io | `https://systeme.io/?<param>` |
| `hubspot` | HubSpot | `https://www.hubspot.com/products/crm?<param>` |
| `monday` | monday.com | monday.com affiliate link once a code exists; official pricing URL until then |
| `clickup` | ClickUp | ClickUp affiliate link once a code exists; official pricing URL until then |
| `skool` | Skool | `https://www.skool.com/?<param>` (40% recurring; code pending) |
| `circle` | Circle | official URL until a code exists |
| `whop` | Whop | official URL until a code exists (Whop pays sellers' affiliates, not the platform) |

To apply a code to the whole site, replace the `href` of every link with a given `data-aff` value:

```sh
# example: point every Make CTA at a referral code
grep -rl 'data-aff="make"' *.html | xargs sed -i \
  's|href="https://www.make.com/en/register[^"]*"|href="https://www.make.com/en/register?pc=YOURCODE"|g'
```

Rules that must hold after a swap:
- keep `rel="sponsored nofollow noopener"` on affiliate links;
- keep the disclosure block at the top of each article (`affiliate-disclosure.html` is linked from it);
- never change the order of a comparison to favour a paying vendor.

## Our own products (since 30 Nov 2026; Gumroad added 1 Dec 2026; PyoHanjang add-on added 4 Dec 2026)

Our products are sold on **Whop**, **Gumroad** and the **Edge add-on store** and are **not** affiliate links — no `data-aff`, no `rel="sponsored"`, because we are the seller:

| product | price | Whop URL | Gumroad URL |
| --- | --- | --- | --- |
| AI Automation ROI & Ops Cost Calculator Pack (single user) | $49 | `https://whop.com/whdgus1021-png-github-io/ai-automation-roi-calculator/` | `https://whdgus7.gumroad.com/l/ai-automation-roi-calculator` |
| AI Automation ROI & Ops Cost Team Pack (unlimited internal users) | $99 | `https://whop.com/whdgus1021-png-github-io/ai-automation-roi-team-pack/` | `https://whdgus7.gumroad.com/l/ai-automation-roi-team-pack` |
| PyoHanjang — web table to Excel (Edge add-on) | free | — | Pro licence $9: `https://whdgus7.gumroad.com/l/pyohanjang-pro` |

Edge store listing for the free add-on: `https://microsoftedge.microsoft.com/addons/detail/jgmfhjfmmcipaddpobefghkopkilaoen` (privacy policy page `pyohanjang-privacy.html`). It is a top-of-funnel product: free install, $9 Pro upgrade. Articles about tables, spreadsheets and copy-paste work end with a one-line mention of it; the ROI packs keep their own `.callout.good` block.

Where they appear:
- `index.html#tools` — the two-card section, linked from the header nav ("Tools") and the footer of every page, with a "Prefer Gumroad?" line carrying both Gumroad links;
- each article — one `.callout.good` block placed immediately **before** the closing price note (`<p class="tnote" style="margin-top:2.5em">`), labelled "Our own tool · bought directly, not an affiliate link"; the block names the Whop link first and then the two Gumroad links;
- `affiliate-disclosure.html#ours` and `about.html` state the same in prose.

Rules for the weekly loop:
- Every **new** article carries the same block, with the first sentence reworded to the article's own cost argument. Copy it from the newest article rather than inventing a new block.
- The block always names **both stores** (Whop and Gumroad) for both packs; a new article never carries Whop only.
- Never put our products inside a comparison table, never reorder a table because of them, and never let a product link replace a vendor affiliate link.
- Prices and product names above are the source of truth; if either store shows a different price, fix this table and every block in the same commit.

## Adding an article (weekly loop)

1. Pick a keyword with buying intent: `X alternatives`, `X vs Y`, `X pricing`, `how much does X cost`.
2. Check the vendor pricing page **the same day** and note the date. Record both annual and monthly prices when both exist, and label promotions.
3. Use the existing article head, `.layout` + `.toc` block, tables (`.table-scroll`), `.callout`, `.verdict` patterns from `n8n-self-host-vs-cloud.html`.
4. Requirements before publishing:
   - one table of real plan limits,
   - one worked cost calculation (per run / per seat / per client),
   - a "who should not buy this" section,
   - `<title>` under 60 characters, meta description under 160,
   - `Article` + `FAQPage` JSON-LD in `<head>`,
   - dated price note at the end of the article.
5. Add the URL to `sitemap.xml` and to the card grid on `index.html`.
6. Push to `main`; Pages redeploys in about a minute.

## Price check log

Keep a line per check in `price-check-log.md` (create on first use): date, vendor, plan, price, source URL.
The weekly loop re-checks one vendor per run rather than all of them at once.
