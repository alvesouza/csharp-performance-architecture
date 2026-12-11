# Assessment style - exercise lists, mock exams and grading

Style specification for this course's assessments (*Writing Efficient C#/.NET by Leveraging
Computer Architecture*). Single source of truth for `/exam-gen` (generate a list + key) and
`/exam-grade` (grade a student's solution). Paired with the template `Listas/lista-exam.tex`.
Adapted on 2026-12-11 from the MPE economics version of this file; the anatomy is kept, the
content is this course's.

## 1. Document structure

- Organized in **thematic blocks** (1 to 4). Each block maps to a set of units
  (`rules/99_course_program.md`) and is worth a total number of points (full mock exam:
  4 blocks x 25 = 100 pts; a topic list uses 1-2 blocks). Suggested blocks: A = units 01-05
  (measurement, data, JIT, pipeline, branches); B = units 06-08 (caches, layout, allocation);
  C = units 09-10 (GC, SIMD); D = units 11-14 (concurrency, I/O, whole program).
- Each block has, typically, **two questions**:
  - **Objective question** (10 pts): items **a) and b)** multiple choice (3 pts each, 4-5
    options, no penalty) + items **c) and d)** **True/False** (2 pts each).
  - **Discursive question** (15 pts): one contextualized stem + sub-items **a), b), c)**
    (5 pts each), with a "Solution:" space.
- In an **exercise list** the size is flexible; keep the same question anatomy.

### True/False rule (always on the cover/instructions)
T/F score $=\max\{0,\ \text{correct}-\text{wrong}/2\}\times$ item value. Blank items do not
count as wrong.

## 2. Question taxonomy

- **Multiple choice (a, b):** direct application of a model (AMAT, CPE bound, Amdahl, cache
  index/tag split, object size, LOH threshold) or identification of a mechanism from code or
  disassembly. Plausible distractors of the **same length** as the key, built from real
  mistakes (confusing latency with throughput, counting elements instead of lines, forgetting
  the object header, assuming the JIT reassociates FP adds).
- **True/False (c, d):** false converses and conceptual traps ("a `struct` never allocates" is
  F: boxing; "`Interlocked` ops are free on x86" is F; "`volatile` makes `x++` atomic" is F;
  "a sorted input can change the run time of the same branchy loop" is T). One claim per item,
  no ambiguity, and the claim must hold on .NET 10 (say "on .NET 10, x64" when the answer
  depends on runtime version or ISA).
- **Discursive (a, b, c):** increasing progression: **model** the hardware/runtime effect ->
  **predict** a number or a ranking (cycles, misses, bytes, ratio) -> **change** the code and
  justify the change. Code-reading and code-writing items use C# that compiles on .NET 10.

## 3. Context (the style's trademark)

- **Every** question is anchored in a plausible, current software scenario: a market-data
  feed handler, a game engine's particle system, a log-ingestion service, an ASP.NET Core API
  under load, an image filter, a GC-heavy cache, a JSON pipeline. The context is the shell;
  the core is the course's model.
- Numeric parameters **chosen to give clean closed answers**: power-of-two sizes, 64-byte
  lines, round latencies (e.g. "assume a 4-cycle FP add latency and 2 adds per cycle"). State
  "illustrative values" and name the assumed CPU. Never present a made-up number as a
  measurement of a real CPU; real numbers come with a source (Fog's tables, a vendor manual,
  MS Learn).
- Do not extrapolate beyond the course: **only the course's models and the .NET features it
  covers** (see `CLAUDE.md` scope).

## 4. Solution format (answer key)

- **Objective:** `Key: X` + 1-3 lines of justification (calculation or mechanism).
- **Discursive:** numbered sequence **"Step - title. text."** (model -> derivation/prediction
  -> result -> check). Include:
  - **Architecture intuition.** A short paragraph with the "why" in hardware/runtime terms.
  - **Ref:** bibliographic anchor (book, chapter + section, page when `Map/books-index.md` has
    it), as in the unit's rule file.
  - **Grading rubric.** Points per step, with:
    - **Caps for conceptual errors** (e.g. "uses element count instead of cache lines in a
      miss count -> max 1 pt on the sub-item"; "claims a speedup without a baseline ->
      max 2 pts"; "fixes false sharing by adding a lock -> 0 on the fix").
    - **Light penalties** for arithmetic slips with the right method (e.g. $-1$ pt).
    - **Non-cumulative:** conceptual caps prevail over light penalties (they do not add up).
  - **Residual risk** (optional): a common trap or an ambiguity to avoid in the statement.
- **Code.** Every C# snippet in a statement or a key compiles on .NET 10 (check it in a scratch
  project under `Labs/`); disassembly shown in a key is labelled with its ISA, runtime version
  and tier, or marked "illustrative".
- **Diagrams.** When a question is solved on a diagram (cache organization, pipeline timing,
  memory layout of an object, MESI states), the rubric scores the labelled structure separately
  from the verbal conclusion.
- **Equations, notation and layout (every solution).**
  1. Number every equation a later step uses and name the source at each step ("Using (2) and
     (4)..."). Equations of the statement keep the statement's numbers.
  2. Open each solution with a **Notation** list: every symbol, its meaning, unit and range
     ($L$ latency in cycles, $s$ stride in elements, $B$ line size in bytes, ...).
  3. One operation per displayed line, with a short sentence between displays.
  4. Show every substitution as its own line, numbers in place before the result (e.g.
     $\mathrm{AMAT} = (1) + (0.05)(20)$, then $= 2$ cycles). The displayed arithmetic must
     reproduce the printed result.

## 5. Use of the bibliography (mandatory)

Anchor content and references in the course books, through `Map/` and `rules/`:
- **CS:APP 3e** - floor for architecture questions (chapter/section in every question).
- **H&P 6e** - extra rigor (quantitative models, memory hierarchy, ILP, TLP).
- **Kokosa 2e / Watson 2e / Richter 4e** - floor for .NET runtime questions.
- **Fog manuals, MS Learn, BOTR** - surgical cross-check of runtime/ISA facts.

**Book questions used in a list or mock exam.** Reproduce the question's text verbatim, every
sub-item, table and number, never only its number and page. Open it with an explicit source
line: author (year), title, exercise/practice-problem number, page (PDF page in brackets),
whether the book gives the answer, and "reproduced verbatim". Mark anything added or changed
("Added parts (not in the book)", "ported from C to C#", "numbers changed"). Take the text from
the PDF. CS:APP practice problems have solutions at the end of each chapter; homework problems
do not (the 2e instructor's manual on disk covers the 2e numbering only).
Questions you create stay original: do not disguise a book exercise as your own.
Use `Map/` for topic weights and for pages in the `Ref:` lines.

## 6. LaTeX conventions

- Template: `Listas/lista-exam.tex`. One `.tex` with `\ifsolucoes`:
  - `\solucoesfalse` -> **blank list** (space to solve).
  - `\solucoestrue` -> **key + rubric** (same file).
- Macros: `\bloco`, `\questao`, `\mc`, `\gabarito`, `\resolespaco`, `\passo`, `\intuicao`,
  `\refbib`, `\rubrica`; environments `alternativas`, `notacao`; solution blocks inside the
  `sol` environment (excluded from the blank list via the `comment` package). The template
  does not load `listings`: add `\usepackage{listings}` to a list that shows C# code.
- **Global copyable-PDF rule:** the preamble has `\usepackage{lmodern}` and `\usepackage{cmap}`
  after `fontenc`. Compile with `pdflatex` (2x) and check `pdffonts` (all **Type 1**, never
  Type 3).
- Math in `$...$`/`\[...\]`. Never a bare `$` for currency.
- Diagrams (caches, pipelines, layouts, plots) in **TikZ/pgfplots**, never a raster image.

## 7. Anti-patterns

- Going beyond the course content (check `CLAUDE.md` and `rules/99_course_program.md`).
- **Format guessing:** the key must not be systematically the longest option, nor the only one
  with a parenthesis, code fragment or number. Write distractors at the same level of detail;
  vary the key's position.
- **Majority-vote guessing.** If every distractor changes exactly one feature of the key, the
  key is the feature-by-feature majority: at least one distractor per item combines two named
  mistakes. Check key letters across the whole list (every letter used, no pattern).
- T/F without a trap = weak question; prefer converses and assumptions that break (another
  ISA, another GC mode, another tier).
- Benchmark claims without a baseline, hardware or source = invalid question.
- Solution without rubric and without intuition = incomplete.

## 8. Graduate level (opt-in)

Chosen in `/exam-gen` (*Graduate level* depth). The anatomy of sections 1-4 stays; the bar
moves. The syllabus does not grow.

- **Symbolic by default.** Questions are posed and solved in parameters (latency $L$, issue
  rate $r$, accumulators $k$, line size $B$, cache capacity $C$, associativity $E$, miss
  rates, thread count $T$, fraction $p$): answers are closed forms, bounds, orderings and
  crossover conditions. Numbers only on an explicit yes in `/exam-gen`.
- Every discursive question starts from **primitives** (the hardware model or the runtime
  mechanism) and the student derives what an intermediate list would hand over (the CPE
  bound, the miss count per loop order, the false-sharing invalidation count, the GC cost
  model).
- **Cross-unit questions:** each discursive question chains at least two units whose results
  feed each other (layout x caches x SIMD; allocation x GC x latency; coherence x lock-free
  design). Name the units in the heading. Each graduate list has one integrative block where
  three or more units cross.
- **Parameter analysis** in every discursive question: the sign of each effect, limits
  ($k \to \infty$, $T \to$ cores, working set $\to$ cache capacity), and the reading in
  hardware terms.
- **Check script:** `Listas/<list>-check.py` verifies every closed form (sympy), every bound
  and ordering at random admissible parameters, and every number; each C# snippet compiles.
- **Length:** 10-15 pages of answer key per graduate list; add integrative questions rather
  than padding prose.
- **Rubric caps:** a special-case result used in the general case (max. half); a result quoted
  instead of derived (max. a third); a bound or ordering claimed without derivation (0 for
  that line); a cross-unit question answered inside one unit only (max. half).

## 9. Study-roadmap PDF and practice-plan solutions (every exercise list)

- After building any exercise list (`/exam-gen` lists and mock exams, `/exercise-plan` plans),
  ask once, at the end, whether to split its study roadmap into a PDF (`/study-pack <roadmap
  file>`). For an `/exam-gen` list, first write the reading and roadmap tables to
  `Listas/roteiro-<topic>.md`.
- After an `/exercise-plan` plan, also ask (same question call) whether to write the
  solutions of its exercises as a PDF: solve each with `/solution` in plan order and compile
  `Listas/pratica-<topic>-solutions.tex` with pdflatex (lmodern + cmap), with a check script
  for every computed number.
