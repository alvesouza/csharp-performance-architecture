---
id: lang-csharp
title: C# and .NET
tier: 2
applyTo: "**/*.{cs,csproj,props,targets}, **/Directory.Build.*"
skills: [langpack]
owner: repo-owner
---

## Non-negotiable

1. `<Nullable>enable</Nullable>` and `<TreatWarningsAsErrors>true</TreatWarningsAsErrors>`
   in `Directory.Build.props`. Nullable warnings suppressed with `!` require a comment
   justifying the suppression.

2. Async all the way. Never `.Result`, `.Wait()`, or `GetAwaiter().GetResult()` on a
   code path that can reach a synchronization context.
   *Why:* classic deadlock, and it is not reproducible in a console test host — it
   shows up in ASP.NET or WPF.
   *Check:* `sg -p '$X.Result' -l cs`, `sg -p '$X.Wait()' -l cs`.

3. `CancellationToken` is a parameter on every async public method and is actually
   passed through — not accepted and dropped.

4. Every `IDisposable`/`IAsyncDisposable` is disposed via `using`/`await using` or owned
   by the DI container. `HttpClient` is the exception: inject `IHttpClientFactory`,
   never `new HttpClient()` per call.
   *Why:* per-call `HttpClient` exhausts sockets under load; a static one misses DNS
   changes.

5. `ConfigureAwait(false)` in library code. Not required in ASP.NET Core app code
   (no sync context), and pointless noise there.

## Prefer

6. `record` for DTOs, events, and value objects; `readonly struct` for small values;
   `sealed class` by default — sealing enables devirtualization and states intent.

7. `Span<T>` / `Memory<T>` / `ArrayPool<T>` on hot paths; `System.Text.Json` with
   source generators (`JsonSerializerContext`) over reflection-based serialization.

8. `IAsyncEnumerable<T>` for streaming results. Never materialize an unbounded query
   into a `List<T>`.

9. `Result`-style returns or typed exceptions for expected failures. Exceptions are for
   exceptional conditions; they are expensive and they discard control flow.

10. Structured logging with message templates:
    `_log.LogInformation("Settled {OrderId} for {Amount}", id, amt)` — never string
    interpolation, which destroys the structure and formats even when disabled.

11. `Microsoft.Extensions.*` for DI, configuration, options, health checks, and hosted
    services. `IOptions<T>` with validation on startup, not scattered
    `IConfiguration["key"]` lookups.

12. EF Core: `AsNoTracking()` for reads, projections (`Select`) over full-entity loads,
    explicit `Include` over lazy loading (which is an N+1 generator), and compiled
    queries on hot paths.

13. Analyzers on: `Microsoft.CodeAnalysis.NetAnalyzers`, `Meziantou.Analyzer`,
    `AsyncFixer`, `SonarAnalyzer.CSharp`.

## Avoid

14. `async void` except for genuine event handlers. Elsewhere it is an unobservable
    exception and an unawaitable operation.

15. `lock` around anything awaited. Use `SemaphoreSlim.WaitAsync`.

16. Static mutable state, service locator, and `DateTime.Now`. Use `TimeProvider`
    (or an injected `IClock`) and `DateTimeOffset.UtcNow`.

17. `catch (Exception) { }` and `catch { throw ex; }` — the first swallows, the second
    resets the stack trace. Use bare `throw;`.

18. Blocking calls in a `BackgroundService` `ExecuteAsync` loop without a cancellation
    check — it will hang graceful shutdown.

19. Reflection on hot paths and in AOT/trimmed builds. Use source generators.

20. Exposing `List<T>` / `T[]` from a public API where `IReadOnlyList<T>` conveys the
    contract.
