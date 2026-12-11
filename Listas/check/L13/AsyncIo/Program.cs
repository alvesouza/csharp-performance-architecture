// L13 checks (lista-L13-os-io-async.tex, Questions 7 and 10). Run: dotnet run -c Release
// Asserts deterministic facts (zero vs non-zero allocation, parsed lines, byte counts); prints observed sizes.
using System.Buffers;
using System.IO.Pipelines;
using System.Text;

static void Check(bool ok, string what) { if (!ok) throw new Exception("FAILED: " + what); Console.WriteLine("ok   " + what); }

// ---------- Q7: what an async method allocates ----------
const int N = 100_000;
static async ValueTask<int> VtSync(int x) { await new ValueTask(); return x + 1000; }   // completed await: never suspends
static async Task<int> TaskSync(int x) { await Task.CompletedTask; return x; }          // never suspends; returns a Task<int>
static async Task<int> TaskSuspend(int x) { await Task.Yield(); return x + 1000; }       // always suspends once

static double PerCall(Func<int, ValueTask> body)
{
    for (int i = 0; i < 1000; i++) body(i).AsTask().Wait();                               // warm up (tier-up, caches)
    long before = GC.GetTotalAllocatedBytes(precise: true);
    for (int i = 0; i < N; i++) { var t = body(i); if (!t.IsCompleted) t.AsTask().Wait(); }
    return (GC.GetTotalAllocatedBytes(precise: true) - before) / (double)N;
}
double vt = PerCall(async i => await VtSync(i));
double taskCached = PerCall(async i => await TaskSync(5));        // result 5: Task<int> served from the runtime's small-int cache
double taskUncached = PerCall(async i => await TaskSync(1000 + i));
double suspend = PerCall(async i => await TaskSuspend(i));
Console.WriteLine($"     bytes/call: ValueTask sync {vt:F1}, Task<int> sync cached {taskCached:F1}, Task<int> sync uncached {taskUncached:F1}, suspending {suspend:F1}");
Check(vt < 1, "Q7 async ValueTask<int> completing synchronously allocates nothing");
Check(taskCached < 1, "Q7 async Task<int> returning a cached small int allocates nothing");
Check(taskUncached >= 64, "Q7 async Task<int> with an uncached result allocates one Task<int> per call");
Check(suspend > taskUncached, "Q7 suspending at an await allocates more (boxed state machine + continuation)");

// ---------- Q10a: short reads ----------
var trickle = new TrickleStream(Encoding.ASCII.GetBytes("0123456789"), maxPerRead: 3);
byte[] buf = new byte[10];
int n1 = trickle.Read(buf, 0, 10);
Check(n1 == 3, "Q10 Stream.Read asked for 10 bytes returned 3 (a short count)");
trickle.Position = 0;
trickle.ReadExactly(buf);
Check(Encoding.ASCII.GetString(buf) == "0123456789", "Q10 ReadExactly loops until all 10 bytes arrived");

// ---------- Q10b: PipeReader.AdvanceTo with a partial last line ----------
string[] chunks = ["alpha\nbe", "ta\ngam", "ma\n"];
Check(string.Join(",", await Parse(chunks, correct: true)) == "alpha,beta,gamma", "Q10 AdvanceTo(consumed, examined): alpha,beta,gamma");
var wrong = await Parse(chunks, correct: false);
Check(string.Join(",", wrong) == "alpha,ta,ma", "Q10 AdvanceTo(buffer.End) loses partial lines: alpha,ta,ma");
Console.WriteLine("ALL CHECKS PASSED");

static async Task<List<string>> Parse(string[] chunks, bool correct)
{
    var pipe = new Pipe();
    var lines = new List<string>();
    foreach (string c in chunks)
    {
        await pipe.Writer.WriteAsync(Encoding.ASCII.GetBytes(c));             // write + flush one network "packet"
        ReadResult result = await pipe.Reader.ReadAsync();
        ReadOnlySequence<byte> buffer = result.Buffer;
        SequencePosition? nl;
        while ((nl = buffer.PositionOf((byte)'\n')) is not null)
        {
            lines.Add(Encoding.ASCII.GetString(buffer.Slice(0, nl.Value)));
            buffer = buffer.Slice(buffer.GetPosition(1, nl.Value));            // skip the '\n'
        }
        if (correct) pipe.Reader.AdvanceTo(buffer.Start, buffer.End);         // keep the partial line, examined all
        else pipe.Reader.AdvanceTo(result.Buffer.End);                        // bug: partial line released
    }
    return lines;
}

/// <summary>A seekable in-memory stream that returns at most <c>maxPerRead</c> bytes per Read, like a socket or pipe.</summary>
sealed class TrickleStream(byte[] data, int maxPerRead) : MemoryStream(data)
{
    public override int Read(byte[] buffer, int offset, int count) => base.Read(buffer, offset, Math.Min(count, maxPerRead));
    public override int Read(Span<byte> buffer) => base.Read(buffer[..Math.Min(buffer.Length, maxPerRead)]);
}
