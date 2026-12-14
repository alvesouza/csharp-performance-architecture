# Writing Efficient C#/.NET by Leveraging Computer Architecture

Self-study course on writing fast C#/.NET from how the hardware and the runtime actually work:
measurement, data representation, the JIT and machine code, pipelines and ILP, branch
prediction, caches, data layout, virtual memory and allocation, the garbage collector, SIMD,
multicore coherence and the .NET memory model, lock-free structures, the OS and async I/O, and
whole-program profiling with Native AOT. 14 units modelled on CMU 15-213 (Fall 2025), Cornell
CS 3410 (Fall 2025) and MIT 6.172; every claim is checked with a BenchmarkDotNet lab on
.NET 10 LTS and reported as a ratio against a baseline.

Course page and model courses: [Aula/COURSE.md](Aula/COURSE.md). Unit x book map,
bibliography and missing books: [rules/99_course_program.md](rules/99_course_program.md).
Books found / missing: [Livros/BOOKS.md](Livros/BOOKS.md). Labs: [Labs/README.md](Labs/README.md).

## Structure

| Dir | Purpose |
|---|---|
| `Aula/` | `COURSE.md`; one Beamer deck per unit in `class-NN/` (`class-NN-<slug>.tex` + `.pdf`); shared `_preamble.tex` |
| `Labs/` | `Labs.sln`, `Bench/` (BenchmarkDotNet project, one folder per lab), `lab-NN-<slug>/README.md` statements and reports |
| `Listas/` | exercise lists; `lista-exam.tex` (LaTeX template, `\ifsolucoes` toggles blank list vs. key + rubric) |
| `Livros/` | textbooks (gitignored) + `BOOKS.md` |
| `Monitoria/` | tutorial material |
| `Simulados/` | quiz MD files for `quiz.html` |
| `Resolucao/` | generated solutions |
| `Leituras/` | chapter extracts and `/speechify` narrations |
| `Map/` | Obsidian maps: `class-plan.md`, `books-index.md`, `study-guide.md` |
| `NotebookLM/` | prompts in `slides/`, `audio/`, `video/`; upload-ready originals in `sources/` (gitignored) |
| `Videos/` | one subdir per `/explainer` video (created on first use) |
| `rules/` | `00`, `01`-`14`, `99`: course rules; the rest are Efficient Token governance packs |
| `.agent/` | `plans/` (write before non-trivial changes), `notes/` (persisted findings, syllabus research) |
| `tools/` | Efficient Token tooling: `sync_rules.py`, `token_report.py` |

## Commands

| Command | Example |
|---|---|
| `/convert` | `/convert Aula/class-06/` - deck PDFs to Markdown |
| `/summarize` | `/summarize rules/06_memory-hierarchy.md` |
| `/notes` | `/notes class-04` - dense interlinked notes for one unit |
| `/list-exercises` | `/list-exercises Listas/` |
| `/solution` | `/solution Listas/lista-caches.md` |
| `/exam-gen` | `/exam-gen caches, data layout` - exam-style list + key & rubric (LaTeX); asks depth, tangential topics and level first |
| `/exam-grade` | `/exam-grade Listas/lista-caches.tex Resolucao/my-answers.pdf` |
| `/exercise-plan` | `/exercise-plan code optimization, branch prediction` - real CS:APP / H&P exercises, weighted by subtopic |
| `/study-pack` | `/study-pack Listas/roteiro-caches.md` - one PDF with the reading and exercise pages |
| `/quiz-gen` | `/quiz-gen rules/11_multicore-memory-model.md` |
| `/quiz-analyze` | `/quiz-analyze <paste results>` |
| `/study-map` | `/study-map .` |
| `/notebooklm` | `/notebooklm Aula/` - slide, audio and video prompts |
| `/speechify` | `/speechify rules/09_gc-internals.md` (`--split`, `--short`) |
| `/intake` | `/intake Leituras/toub-net11.pdf` - front door for new material |
| `/explainer` | `/explainer false sharing and MESI` - narrated Manim video; needs `SPEECHIFY_API_KEY` in `.env` |
| `/manim-kit` | `/manim-kit .` - shared drawing layer from `../Video explainer` |
| `/companion` | `/companion AMAT for a two-level cache` - interactive page for one model, only on request |

`/lab`, `/lab-init` and `/lab-data` build **Python/Jupyter** notebooks; they do not apply to
this course's C# labs. Use `Labs/` instead (next section).

## Labs (C# / BenchmarkDotNet)

```powershell
dotnet build -c Release Labs/Labs.sln
dotnet run -c Release --project Labs/Bench -- --filter "*Lab01*"
```

Requires the .NET 10 SDK. Conventions (Release only, `[MemoryDiagnoser]`, `[DisassemblyDiagnoser]`,
ratios vs. a baseline, record the CPU model and cache sizes) and the report template are in
[Labs/README.md](Labs/README.md). Each lab's statement and measurable target:
`Labs/lab-NN-<slug>/README.md`.

## Quizzes

1. `cd` into this directory
2. `python -m http.server`
3. Open `http://localhost:8000/quiz.html`
4. Pick a quiz MD file from `Simulados/`

## Obsidian

Open the project root as a vault; `Map/` holds the wiki-linked cross references
(`class-plan.md` is the entry point).

## NotebookLM

1. In NotebookLM, confirm Settings -> Output language = **English** (it applies to every output
   type, audio included; prompts carry no language line).
2. Upload everything in `NotebookLM/sources/`.
3. Run `/notebooklm Aula/` to generate prompts.
4. Open each prompt file -> Ctrl+A -> Ctrl+C -> paste into NotebookLM.

## Missing books

Akinshin, Bakhvalov 2e, Drepper, Duffy, Herlihy et al. 2e, Gregg 2e and Fog's instruction tables
arrived on 2026-12-12 and McKenney's *perfbook* on 2026-12-14; all are now in the bibliography.
Still missing: Patterson & Hennessy, *Computer Organization and Design*; see the "Missing books that would
improve the course" table in [rules/99_course_program.md](rules/99_course_program.md).
