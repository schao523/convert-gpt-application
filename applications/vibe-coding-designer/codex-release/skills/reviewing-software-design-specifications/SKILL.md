---
name: reviewing-software-design-specifications
description: Use when reviewing an existing software specification, workflow map, implementation prompt, or repo-development package for completeness, consistency, feasibility, traceability, and risk.
---

# Review Software Design Specifications

Read [references/review-contract.md](references/review-contract.md) before reviewing the artifact against its goals and software form. Lead with actionable findings ordered by severity and cite the artifact location or identifier supporting each finding.

If a required reference is missing or unreadable, name the file and mark only the affected work `NOT VERIFIED`. Do not reconstruct its rules from memory.

Check the applicable design responsibilities regardless of headings or order. Apply Standard or Custom structure only if explicitly adopted. Do not penalize CLI, TUI, service, worker, library, desktop, or mobile designs for lacking Web-only pages, Tailwind, WCAG browser details, or SEO. Do flag a Web design that omits applicable accessibility, responsive, or browser concerns.

Distinguish contradictions, missing requirements, unverifiable acceptance criteria, unsafe defaults, broken workflow references, and optional improvements. Do not silently rewrite requirements or implement the designed application.
