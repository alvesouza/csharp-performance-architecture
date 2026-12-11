# Plan: course documentation build (2026-12-11)

Source of truth: syllabus research (copied to `.agent/notes/syllabus-research.md`) + build spec.

1. Confirm unverified chapter numbers from `Livros/` TOCs (Watson 2e, Albahari epub, Alls, Kokosa 2e, Fabian, Fog versions).
2. Write `rules/01..14_<slug>.md`, `rules/99_course_program.md`; adapt `rules/00_estilo_avaliacao.md`.
3. `Labs/README.md`, `Labs/lab-NN-<slug>/README.md` x14; skeleton `Labs/Labs.sln` + `Labs/Bench/` (net10.0, BenchmarkDotNet, lab 01 sample). Verify with `dotnet build -c Release Labs/Labs.sln`.
4. `Aula/COURSE.md`, `Map/{class-plan,books-index,study-guide}.md`, `Livros/BOOKS.md`, `README.md`.
5. Decks are written by other agents: do not touch `Aula/class-NN/`.
