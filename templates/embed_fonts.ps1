# Re-save built decks from PowerPoint with their fonts embedded, so they show
# correctly on machines without Alfabet, Space Mono or Instrument Serif.
# Needs PowerPoint (Windows).
#   powershell -ExecutionPolicy Bypass -File embed_fonts.ps1 deck1.pptx [deck2.pptx ...]
#
# Fonts copied into the user's font folder are not visible to running programs
# until they are registered, and PowerPoint then embeds nothing without saying
# so. The fonts in fonts/ are registered first, and each deck is checked for
# embedded fonts afterwards.
$sig = '[DllImport("gdi32.dll", CharSet=CharSet.Unicode)] public static extern int AddFontResource(string f);'
Add-Type -MemberDefinition $sig -Name FontReg -Namespace Aire -ErrorAction SilentlyContinue
foreach ($font in Get-ChildItem (Join-Path $PSScriptRoot "fonts") -Include *.otf, *.ttf -Recurse) {
    [void][Aire.FontReg]::AddFontResource($font.FullName)
}
Add-Type -AssemblyName System.IO.Compression.FileSystem

$wasRunning = [bool](Get-Process POWERPNT -ErrorAction SilentlyContinue)
$pp = New-Object -ComObject PowerPoint.Application
foreach ($f in $args) {
    $path = (Resolve-Path $f).Path
    $tmp = "$path.embed.pptx"
    $p = $pp.Presentations.Open($path, $false, $false, $false)
    $p.SaveAs($tmp, 24, -1)   # ppSaveAsOpenXMLPresentation, EmbedTrueTypeFonts = msoTrue
    $p.Close()
    Move-Item -Force $tmp $path
    $zip = [IO.Compression.ZipFile]::Open($path, "Update")
    $n = @($zip.Entries | Where-Object { $_.FullName -like "ppt/fonts/*" }).Count
    # PowerPoint stamps the Windows user as last author; reset it to the company.
    $core = $zip.GetEntry("docProps/core.xml")
    $r = New-Object IO.StreamReader($core.Open()); $xml = $r.ReadToEnd(); $r.Close()
    $xml = $xml -replace '<cp:lastModifiedBy>[^<]*</cp:lastModifiedBy>', '<cp:lastModifiedBy>AIRE</cp:lastModifiedBy>'
    $core.Delete(); $w = New-Object IO.StreamWriter($zip.CreateEntry("docProps/core.xml").Open()); $w.Write($xml); $w.Close()
    $zip.Dispose()
    if ($n -eq 0) { "WARNING: no fonts embedded in $f (are the fonts in fonts/ installed?)" } else { "embedded $n fonts: $f" }
}
if (-not $wasRunning -and $pp.Presentations.Count -eq 0) { $pp.Quit() }   # leave the user's own PowerPoint alone
