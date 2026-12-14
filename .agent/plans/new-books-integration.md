# Plan: integrate the books that arrived on 2026-12-12

Spec: `../.course-build/NEW-BOOKS-SPEC.md` (+ `LIST-SPEC.md`). Scratch: `../.course-build/work/nb-cs/`.

Books: Akinshin (EPUB, ch 1-9), Bakhvalov 2e (340 pp., ch 1-13), Drepper (114 pp., §1-8),
Duffy (967 pp., ch 1-16, no exercises), Herlihy et al. 2e (EPUB, ch 1-20 + App. A-B, exercises),
Gregg 2e (929 pp., ch 1-16), Fog manuals (OC 2026-09-10 renumbered: old §8-§16 -> §9-§17;
OA 2025-12-18 and MA 2026-05-23 unchanged; instruction_tables 2025-09-20 and
calling_conventions 2023 now on disk).

1. Docs: 99_course_program (bibliography, missing table, unit table, Fog OC sections), BOOKS.md,
   Map/books-index.md, rules NN "Other refs", Labs READMEs + Leituras Fog OC section numbers,
   .agent/notes/book-tocs.md.
2. Lists (not L04/L11/L12; backups in scratch): L01 Q6 -> Akinshin ch 4; L05 Q8 -> Bakhvalov ch 10 Q1;
   L06 Q6 -> Bakhvalov ch 3 Q3/4/7/8; L14 Q9 -> Bakhvalov ch 6 Q1-3. Rebuild PDFs, update checks.
3. Quiz `> Ref:` lines only (gap-book wording), re-validate.
4. `python -X utf8 tools/sync_rules.py --check`.
