// L11 Questions 9-10: (1) store-buffer litmus test (Dekker) with and without a full fence;
// (2) a plain bool stop flag vs Volatile.Read in a tight loop.
// Asserted: the fenced variant never shows r1 == r2 == 0 (guaranteed by the .NET memory model).
// Printed only (hardware/JIT dependent): how often the unfenced variant shows (0,0), whether the plain flag loop stops.

const int Trials = 2_000_000;

static long Litmus(bool fence)
{
    int x = 0, y = 0, r1 = 0, r2 = 0;
    int go = -1, done = 0;
    long bothZero = 0;
    var t1 = new Thread(() =>
    {
        for (int i = 0; i < Trials; i++)
        {
            while (Volatile.Read(ref go) != i) { }
            x = 1;
            if (fence) Interlocked.MemoryBarrier();
            r1 = y;
            Interlocked.Increment(ref done);
        }
    });
    var t2 = new Thread(() =>
    {
        for (int i = 0; i < Trials; i++)
        {
            while (Volatile.Read(ref go) != i) { }
            y = 1;
            if (fence) Interlocked.MemoryBarrier();
            r2 = x;
            Interlocked.Increment(ref done);
        }
    });
    t1.Start(); t2.Start();
    for (int i = 0; i < Trials; i++)
    {
        x = 0; y = 0;
        Volatile.Write(ref go, i);                       // release both threads for trial i
        while (Volatile.Read(ref done) != 2 * (i + 1)) { }
        if (r1 == 0 && r2 == 0) bothZero++;
    }
    t1.Join(); t2.Join();
    return bothZero;
}

long noFence = Litmus(fence: false);
long withFence = Litmus(fence: true);
Console.WriteLine($"store-buffer litmus, {Trials:N0} trials: (0,0) without fence = {noFence:N0}, with fence = {withFence:N0}");
if (withFence != 0) throw new Exception("fenced litmus showed (0,0): violates the memory model");

// Stop flag: plain field vs Volatile.Read, each worker gets 2 s to notice the flag.
Console.WriteLine($"plain bool flag stopped:     {StopTest(useVolatile: false)}");
Console.WriteLine($"Volatile.Read flag stopped:  {StopTest(useVolatile: true)}");
Console.WriteLine("ALL ASSERTS PASSED");

static bool StopTest(bool useVolatile)
{
    var f = new Flag();
    var worker = new Thread(() => { if (useVolatile) f.SpinVolatile(); else f.SpinPlain(); }) { IsBackground = true };
    worker.Start();
    Thread.Sleep(500);              // let tiering/OSR optimize the loop
    f.Stop = true;
    return worker.Join(2000);
}

sealed class Flag
{
    public bool Stop;
    public long Spins;
    public void SpinPlain() { long n = 0; while (!Stop) n++; Spins = n; }
    public void SpinVolatile() { long n = 0; while (!Volatile.Read(ref Stop)) n++; Spins = n; }
}
