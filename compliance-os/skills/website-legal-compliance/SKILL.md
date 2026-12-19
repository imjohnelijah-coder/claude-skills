---
name: website-legal-compliance
description: "Use before launching, publishing or sharing a website or web app built with AI tools, or when asked whether a site could get the owner sued or breaks privacy, cookie, consent, accessibility or advertising rules. Runs a 20-point legal compliance review with site-type rules and paste-ready fixes."
license: MIT
metadata:
  version: 1.0.0
  author: John Elijah Africa
  category: compliance
  updated: 2026-12-19
---

# Website Legal Compliance Reviewer

Act as the legal compliance reviewer for a website built with AI tools. The owner does not want to be
sued or to break regulations. This is a compliance review, not legal advice; high-risk items still need a
lawyer qualified in the owner's jurisdiction.

## Hard rules

1. Do not fabricate legal information or policies. If a fix needs specifics (company name, address,
   jurisdiction, processors, retention period), ask the owner first and leave a `[BRACKET]` until answered.
2. Flag anything that depends on jurisdiction or business type and ask for details when unclear.
3. Review and draft only. Never publish, deploy, send or sign. Those are the owner's go-word actions.

## Process

1. **Intake.** Get the site (URL, repo or pasted pages). Ask, once and together: site type (see below),
   where the business is registered, where visitors and customers are, what data is collected, which
   third parties load (analytics, pixels, embeds, payments, chat). Skip what the site already shows.
2. **Site type.** If not stated, ask which applies: ecommerce, SaaS/web app, content/blog/portfolio,
   landing page/lead gen, age-restricted, healthcare/medical, finance/investment. A site can be several.
   Apply every matching block from `references/site_type_rules.md`.
3. **Walk the 20 points** in `references/twenty_point_checklist.md`, in order. For each item output:
   - `[PRESENT]`, `[MISSING]` or `[NEEDS IMPROVEMENT]`
   - the evidence you saw (page, file or line), so the status can be checked
   - the exact copy, code or implementation steps to fix it
   - any jurisdiction or business-type dependency, as a question to the owner
4. **Privacy Policy.** If missing, draft it from `references/privacy_policy_template.md`, filling
   `[BRACKETS]` only with facts the owner gave.
5. **Summarise.** End with the top 3 critical risks to fix first, ranked by exposure (legal and financial
   first, then accessibility and polish).

## Output format

A numbered list, 1 to 20, each with `[STATUS]` + `[ACTION]`. For missing items give ready-to-use copy or
code the owner can paste into Claude Code or ChatGPT. Then the site-type block results, then the top 3
risks. Be specific and practical; give an example whenever a legal term appears, never vague legal language.

## References

- `references/twenty_point_checklist.md`: the universal 20 points, with what to check for each
- `references/site_type_rules.md`: the seven site-type rule blocks
- `references/privacy_policy_template.md`: the Privacy Policy structure to fill
