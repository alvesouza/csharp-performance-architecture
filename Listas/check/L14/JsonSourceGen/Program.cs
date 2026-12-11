// L14 Q: the same round trip with the System.Text.Json source generator (no reflection at run time).
using System.Text.Json;
using System.Text.Json.Serialization;

var e = new LogEvent("api", 200, 12.5);
string json = JsonSerializer.Serialize(e, LogContext.Default.LogEvent);
LogEvent back = JsonSerializer.Deserialize(json, LogContext.Default.LogEvent)!;
Console.WriteLine(json);
if (back != e) throw new Exception("round trip failed");
Console.WriteLine("OK source-generated round trip");

public record LogEvent(string Service, int Status, double Ms);

[JsonSerializable(typeof(LogEvent))]
internal partial class LogContext : JsonSerializerContext;
