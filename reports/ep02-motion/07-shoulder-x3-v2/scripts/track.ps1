param([string]$Dir, [int]$Y0 = 250, [int]$Y1 = 520)
Add-Type -ReferencedAssemblies System.Drawing -TypeDefinition @"
using System; using System.Drawing; using System.Drawing.Imaging; using System.Runtime.InteropServices;
public static class Trk {
  public static string Tip(string path, int y0, int y1) {
    using (var bmp = new Bitmap(path)) {
      var r = new Rectangle(0,0,bmp.Width,bmp.Height);
      var d = bmp.LockBits(r, ImageLockMode.ReadOnly, PixelFormat.Format32bppArgb);
      var buf = new byte[d.Stride*bmp.Height]; Marshal.Copy(d.Scan0, buf, 0, buf.Length); bmp.UnlockBits(d);
      int bx = bmp.Width, by = 0;
      for (int y=y0; y<y1; y++) for (int x=0; x<bmp.Width/2; x++) { if (buf[y*d.Stride+x*4+3] > 200) { if (x < bx) { bx = x; by = y; } break; } }
      return bx + "," + by;
    }
  }
}
"@
$out = @()
Get-ChildItem $Dir -Filter f*.png | Sort-Object Name | ForEach-Object { $out += [Trk]::Tip($_.FullName, $Y0, $Y1) }
$pts = $out | ForEach-Object { $a = $_.Split(','); ,@([double]$a[0], [double]$a[1]) }
$area = 0.0; for ($i = 0; $i -lt $pts.Count; $i++) { $p = $pts[$i]; $q = $pts[($i + 1) % $pts.Count]; $area += $p[0]*$q[1] - $q[0]*$p[1] }
$xs = $pts | ForEach-Object { $_[0] }; $ys = $pts | ForEach-Object { $_[1] }
"{0} n={1} area={2} xrange={3}-{4} yrange={5}-{6} first={7} last={8}" -f (Split-Path $Dir -Leaf), $pts.Count, ($area/2), ($xs|Measure-Object -Min).Minimum, ($xs|Measure-Object -Max).Maximum, ($ys|Measure-Object -Min).Minimum, ($ys|Measure-Object -Max).Maximum, $out[0], $out[-1]
