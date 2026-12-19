# Universal 20-point checklist

Status for every point: `[PRESENT]` / `[MISSING]` / `[NEEDS IMPROVEMENT]`, with a fix.

| # | Point | What it requires |
|---|---|---|
| 1 | Privacy policy | Compliant with GDPR, CCPA, or the applicable local law |
| 2 | Terms & conditions | Covers liability, usage, disputes |
| 3 | Cookie policy | Explains what cookies are used and why |
| 4 | Cookie consent | Banner with opt-in/opt-out for non-essential cookies |
| 5 | Refund policy | Clear terms for refunds and chargebacks |
| 6 | Form consent | Users agree before submitting data |
| 7 | Data minimization | Only collect necessary data |
| 8 | Analytics tracking | Disclose tools like GA, Meta Pixel and allow opt-out |
| 9 | Third-party embeds | Disclose YouTube, Maps, chat widgets and their privacy impact |
| 10 | Accessibility | Meets WCAG 2.1 AA |
| 11 | Alt text | Every image has descriptive alt text |
| 12 | Color contrast | Text/background ratio of at least 4.5:1 |
| 13 | Keyboard-friendly forms | All inputs navigable via Tab + Enter |
| 14 | Clear button labels | No vague "Click here" buttons |
| 15 | Remove fake reviews | Only real, verifiable testimonials |
| 16 | Remove unsupported claims | No medical, financial or legal guarantees |
| 17 | Business details | Legal company name, address, contact info in footer |
| 18 | Image copyright | All images licensed or original, no stock photo violations |
| 19 | Applicable local laws | Flag age verification, FTC or industry-specific rules |
| 20 | Other legal risks | Remaining risks: IP infringement, defamation, misleading content |

## Ask the owner when

- Points 1, 3, 4, 5, 19: jurisdiction decides what is required (GDPR, UK GDPR, CCPA/CPRA, and national
  laws such as the Philippines Data Privacy Act or Thailand PDPA are examples to ask about, not a verdict).
  State which law you assumed and why, and have counsel confirm it.
- Points 8, 9: which tools actually load. Check the page source and network requests, not just the footer.
- Points 15, 16, 18: where each testimonial, claim and image came from. If the owner cannot show
  provenance, mark it `[NEEDS IMPROVEMENT]` and recommend removal.

## Checks the reviewer runs

- Point 4: non-essential scripts must not fire before consent. Say which ones fire early.
- Point 12: compute the ratio for each text/background pair you flag; do not guess.
- Point 13: tab through every form; note any control that traps focus or cannot be reached.
- Point 14: list each vague label and the replacement label.
