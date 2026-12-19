# Legal compliance gate

A standing Eiwa rule: before any website or web app goes public, it passes the `website-legal-compliance`
review. The skill lives in `compliance-os/skills/website-legal-compliance` and files under the **comply**
House. This page is Eiwa's reference copy of what the review covers; the full checklist, site-type rules
and Privacy Policy template are in that skill's `references/`.

## When it runs

- Gate `G1-PUBLISH` trips on a site, landing page, app or microsite: run the review first, then ask for
  the go word. A passing review never replaces the go word.
- Gate `G3-LEGAL` trips on terms, policies or consent text: show the draft, name what it assumes
  (jurisdiction, processors), and wait for the owner.
- Gate `G7-HEALTH` trips on health or consent features: apply the healthcare block and ask where users are.

## What it checks (20 points)

Privacy policy, terms and conditions, cookie policy, cookie consent, refund policy, form consent, data
minimization, analytics disclosure, third-party embeds, WCAG 2.1 AA, alt text, 4.5:1 contrast,
keyboard-friendly forms, clear button labels, no fake reviews, no unsupported claims, business details,
image copyright, applicable local laws, other legal risks.

Site-type blocks: ecommerce, SaaS/web app, content/blog/portfolio, landing page/lead gen, age-restricted,
healthcare/medical, finance/investment.

## Rules that carry over

1. Never fabricate legal information or policies; ask for specifics and leave `[BRACKETS]`.
2. Flag jurisdiction and business-type dependencies as questions to the owner.
3. Every point gets `[PRESENT]` / `[MISSING]` / `[NEEDS IMPROVEMENT]`, a fix, and evidence.
4. End with the top 3 critical risks.
5. This is a compliance review, not legal advice; high-risk items go to a lawyer in the owner's jurisdiction.

## Overlay

Project-specific facts (company name, registered address, registration numbers, jurisdictions, the
processors each project uses) belong in the private overlay, never in this repo.
