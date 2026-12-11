param([string]$P)
$Pairs = $P.Split(";")
Add-Type -ReferencedAssemblies System.Drawing -TypeDefinition @"
using System; using System.Drawing; using System.Drawing.Imaging; using System.Runtime.InteropServices;
public static class PD {
  static byte[] Load(string p, out int n) { using (var b = new Bitmap(p)) { var d = b.LockBits(new Rectangle(0,0,b.Width,b.Height), ImageLockMode.ReadOnly, PixelFormat.Format32bppArgb); var a = new byte[d.Stride*b.Height]; Marshal.Copy(d.Scan0,a,0,a.Length); b.UnlockBits(d); n = a.Length; return a; } }
  public static string Diff(string p, string q) { int n; var a = Load(p, out n); var b = Load(q, out n); long s = 0; int c = 0; for (int i=0;i<n;i++){ int v = Math.Abs(a[i]-b[i]); s += v; if (v > 40) c++; } return (s/(double)n).ToString("F4") + " big=" + c; }
}
"@
foreach ($pr in $Pairs) { $a, $b = $pr.Split('|'); "{0}  {1}" -f [PD]::Diff($a, $b), $pr.Replace('C:/live2d-test/claude-work/shoulder-amp/v3/frames/','') }
