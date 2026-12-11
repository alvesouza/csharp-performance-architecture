// L14 Q: reflection-based System.Text.Json under the AOT/trim analyzers (IsAotCompatible=true).
using System.Text.Json;

var e = new LogEvent("api", 200, 12.5);
string json = JsonSerializer.Serialize(e);                 // reflection: IL2026 + IL3050 expected
LogEvent back = JsonSerializer.Deserialize<LogEvent>(json)!;
Console.WriteLine(json);
if (back != e) throw new Exception("round trip failed");
Console.WriteLine("OK reflection round trip");

public record LogEvent(string Service, int Status, double Ms);
