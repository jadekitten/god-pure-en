# Usage: .\apply.ps1 "G.O.D pure (Japan).chd"   (or the Japanese .bin)
# Needs chdman and xdelta3 in this folder or on the PATH, and GOD_pure_EN_v1.3.xdelta in this folder.
param([Parameter(Mandatory)][string]$Source, [string]$Output = "GOD pure (English).chd")
$ErrorActionPreference = 'Stop'
function Find-Tool($name) {
    $c = Get-ChildItem -LiteralPath $PSScriptRoot -Filter "$name*.exe" | Select-Object -First 1
    if ($c) { return $c.FullName }
    $c = Get-Command $name -ErrorAction SilentlyContinue
    if ($c) { return $c.Source }
    throw "$name was not found. Put $name.exe in this folder."
}
function Test-Sha1($path, $want, $what) {
    if ((Get-FileHash -LiteralPath $path -Algorithm SHA1).Hash -ne $want) { throw "$what does not have the expected checksum." }
}
$chdman = Find-Tool 'chdman'; $xdelta = Find-Tool 'xdelta3'
$patch = Join-Path $PSScriptRoot 'GOD_pure_EN_v1.3.xdelta'
if (-not (Test-Path -LiteralPath $patch)) { throw "GOD_pure_EN_v1.3.xdelta is missing. Download it from the Releases page." }
$Source = (Resolve-Path -LiteralPath $Source).Path
$Output = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Output)
if (Test-Path -LiteralPath $Output) { throw "$Output already exists; nothing was changed." }
$tmp = Join-Path (Split-Path $Output) ("god_pure_tmp_" + [guid]::NewGuid().ToString('N')); New-Item -ItemType Directory $tmp | Out-Null
try {
    $jp = $Source
    if ($Source -like '*.chd') {
        $jp = Join-Path $tmp 'jp.bin'
        & $chdman extractcd -i $Source -o (Join-Path $tmp 'jp.cue') -ob $jp | Out-Null
        if ($LASTEXITCODE) { throw "chdman could not extract the CHD." }
    }
    Test-Sha1 $jp 'a771b5f362751845086e02f53b2c0dd7f302361a' 'The Japanese disc image'
    $en = Join-Path $tmp 'en.bin'
    & $xdelta -d -s $jp $patch $en
    if ($LASTEXITCODE) { throw "xdelta3 failed." }
    Test-Sha1 $en '6c3e61f186351feeb1dada618667794d01e0b1ee' 'The patched disc image'
    $cue = Join-Path $tmp 'en.cue'
    Set-Content -LiteralPath $cue -Encoding ascii -Value 'FILE "en.bin" BINARY', '  TRACK 01 MODE2/2352', '    INDEX 01 00:00:00'
    & $chdman createcd -i $cue -o $Output | Out-Null
    if ($LASTEXITCODE) { throw "chdman could not create the CHD." }
    "Done: $Output"
} finally { Remove-Item -LiteralPath $tmp -Recurse -Force }
