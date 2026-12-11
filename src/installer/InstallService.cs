using System.Diagnostics;
using System.Text.Json;
using System.Text.RegularExpressions;
namespace BF2142.Installer;
public sealed record ModEntry(string Folder,string Label) { public override string ToString()=>Label; }
public static class InstallService {
 public static bool ValidModName(string? name) {
  if(string.IsNullOrEmpty(name)||name.Length>128)return false;
  foreach(char c in name)if(!((c>='a'&&c<='z')||(c>='A'&&c<='Z')||(c>='0'&&c<='9')||c=='_'||c=='-'))return false;
  return true;
 }
 public static ModEntry[] DiscoverMods(string game) {
  List<ModEntry> mods=[new("bf2142","Battlefield 2142 (Stock)")];
  if(string.IsNullOrWhiteSpace(game))return mods.ToArray();
  try {
   string modsDir=Path.Combine(Path.GetFullPath(game),"mods");
   if(!Directory.Exists(modsDir))return mods.ToArray();
   foreach(string dir in Directory.EnumerateDirectories(modsDir).OrderBy(Path.GetFileName,StringComparer.OrdinalIgnoreCase)) {
    string folder=Path.GetFileName(dir);
    if(folder.Equals("bf2142",StringComparison.OrdinalIgnoreCase)||!ValidModName(folder))continue;
    if((File.GetAttributes(dir)&FileAttributes.ReparsePoint)!=0)continue;
    string desc=Path.Combine(dir,"Mod.desc");
    if(!File.Exists(desc)&&!File.Exists(Path.Combine(dir,"ClientArchives.con"))&&!File.Exists(Path.Combine(dir,"Objects","Weapons_client.zip")))continue;
    string title=folder;
    if(File.Exists(desc)) {
     try {
      string xml=File.ReadAllText(desc);
      var match=Regex.Match(xml,@"<title>\s*([^<]{1,80}?)\s*</title>",RegexOptions.IgnoreCase);
      if(match.Success)title=match.Groups[1].Value.Trim();
     } catch {}
    }
    string label=title.Equals(folder,StringComparison.OrdinalIgnoreCase)?folder:$"{title} ({folder})";
    mods.Add(new(folder,label));
   }
  } catch {}
  return mods.ToArray();
 }
 public static string InstalledVersion(string game) {
  string path=Path.Combine(game,"BF2142VR","install.json");if(!File.Exists(path))return "Not installed";
  try {using var doc=JsonDocument.Parse(File.ReadAllBytes(path));return doc.RootElement.GetProperty("status").GetString()=="installed"?doc.RootElement.GetProperty("version").GetString()??"Unknown":"Incomplete installation";}catch {return "Installation needs attention";}
 }
 public static async Task Apply(string payload,string game,Action<string> line) {
  game=Path.GetFullPath(game);ReleaseFeed.NoLinks(game,game);
  if(!File.Exists(Path.Combine(game,"BF2142.exe")))throw new IOException("Choose the folder containing your BF2142.exe.");
  await Worker(payload,["apply","--game",game,"--payload",payload],line);
 }
 public static async Task Worker(string payload,IEnumerable<string> args,Action<string> line) {
  string exe=ReleaseFeed.Inside(payload,"tools/SetupAssets.exe");
  var start=new ProcessStartInfo(exe){UseShellExecute=false,CreateNoWindow=true,RedirectStandardOutput=true,RedirectStandardError=true,WorkingDirectory=payload};
  foreach(string arg in args)start.ArgumentList.Add(arg);
  string logRoot=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),"BF2142VR","SetupLogs");Directory.CreateDirectory(logRoot);
  string log=Path.Combine(logRoot,"installer-"+DateTime.Now.ToString("yyyyMMdd-HHmmss-fff")+".log");
  using var writer=new StreamWriter(log){AutoFlush=true};object guard=new();
  void Emit(string? text) {if(text is null)return;lock(guard)writer.WriteLine(text);line(text);}
  using var process=new Process{StartInfo=start};process.OutputDataReceived+=(_,e)=>Emit(e.Data);process.ErrorDataReceived+=(_,e)=>Emit(e.Data);
  Emit("Installer log: "+log);if(!process.Start())throw new IOException("Could not start setup.");
  process.BeginOutputReadLine();process.BeginErrorReadLine();await process.WaitForExitAsync();process.WaitForExit();
  if(process.ExitCode!=0)throw new IOException($"Setup stopped (0x{process.ExitCode:X8}). Your backups and verified repair progress are retained. Log: {log}");
 }
 public static void Launch(string game,string mod="bf2142") {
  if(!ValidModName(mod))throw new IOException("Invalid mod folder name.");
  string script=Path.Combine(Path.GetFullPath(game),"BF2142VR","tools","Player.ps1");if(!File.Exists(script))throw new IOException("Install BF2142 VR first.");
  var start=new ProcessStartInfo(Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.System),"WindowsPowerShell","v1.0","powershell.exe")){UseShellExecute=false,CreateNoWindow=true};
  List<string> args=["-NoProfile","-ExecutionPolicy","Bypass","-File",script,"-Action","Play"];
  if(!mod.Equals("bf2142",StringComparison.OrdinalIgnoreCase)){args.Add("-Mod");args.Add(mod);}
  foreach(string arg in args)start.ArgumentList.Add(arg);
  Process.Start(start);
 }
}
