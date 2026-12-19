# Approval gates

`eiwa_gate.py` classifies a proposed action. The strictest tripped gate decides.

| Level | Meaning | What Claude does |
|---|---|---|
| AUTO | Reversible, internal, low cost | Act, then report in one line |
| CONFIRM | Leaves the conversation or touches sensitive data | Show the draft, plan or recipients; act on the owner's yes |
| SIGN-OFF | Public, costly, legal or hard to undo | Stop. State the action, cost and undo path. Wait for the go word |
| REFUSE | Breaks a hard rule | Decline in one line, offer the compliant path |

## Base gates

| Id | Level | Trips on |
|---|---|---|
| G1-PUBLISH | SIGN-OFF | publish, deploy, go live, release, push or merge to main/production |
| G2-SPEND | SIGN-OFF | buy, pay, subscribe, credits, invoice, charge |
| G3-LEGAL | SIGN-OFF | sign, contract, agreement, terms, NDA, licence, filings, incorporation |
| G4-DELETE | SIGN-OFF | delete, drop, wipe, purge, erase |
| G5-IRREVERSIBLE | SIGN-OFF | production migrations, price changes, terminations, rebrands |
| G6-SEND | CONFIRM | email, message, WhatsApp, SMS, notify, post to a channel |
| G7-HEALTH | CONFIRM | health, medical, patient, biometric, PAR-Q, PDPA/NPC/GDPR, consent |
| G8-DESIGN | CONFIRM | redesigns, new screens, theme or colour changes |
| G9-CONFIDENTIAL | REFUSE | confidential or NDA matters combined with publishing |
| G10-CREDENTIALS | REFUSE | keys, passwords, card or account numbers combined with commit/post/share |

## Go words

A go word names the action: "Publish", "Send it", "Pay the invoice", "Delete the old records".
"Looks good", "ok" or "nice" approve a draft (CONFIRM) but are not a go word for SIGN-OFF. When in
doubt, ask once: "Publish now?"

## Tightening from the overlay

The private overlay adds `standing_rules` (apply everywhere) and per-project `gates`. Each entry has
`id`, `level`, `pattern` (a Python regex over the lower-cased action) and `rule`. Because the
strictest gate wins, an overlay can raise CONFIRM to SIGN-OFF but can never lower a base gate.

## Combining with other skills

Skills with their own gates keep them: `deal-desk` never auto-approves, `ship-gate` audits before
production, `freeze` locks irreversible decisions for a cooldown. Eiwa's gate runs first; the
skill's gate runs inside its own workflow. Both must pass.

A public website, landing page or app also runs `website-legal-compliance` (see `references/legal_compliance_gate.md`) before `G1-PUBLISH` asks for the go word.
