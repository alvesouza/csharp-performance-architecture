# cs-post: follow-ups + quiz refresh

1. FOLLOWUPS (C#): L04 Q7(c) spill key (16 fit, 20 spill); PaddedLong -> FieldOffset(64) in rules/11, rules/12,
   check L11/FalseSharing, check L12/LockFree, list L11 Q8 (+ BCL padding claim); L12 Q10 SpinOnce(sleep1Threshold: -1);
   lab 12 target reworded. Rebuild L04/L11/L12 PDFs, re-run checks, sync_rules --check, CI rule greps.
2. Quiz refresh per .course-build/QUIZ-REFRESH-SPEC.md: classes 01-07 here, 08-14 by one sub-agent.
   Per file: read deck + rules, keep/replace, `## foundations` opening block in concept quizzes, Ref = deck frame titles,
   validate with .claude/quiz-validate.py until PASS.
