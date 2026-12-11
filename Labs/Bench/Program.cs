using BenchmarkDotNet.Running;

// Pick benchmarks from the command line, e.g.
//   dotnet run -c Release --project Bench -- --filter "*Lab01*"
// With no arguments BenchmarkSwitcher shows an interactive menu.
BenchmarkSwitcher.FromAssembly(typeof(Program).Assembly).Run(args);
