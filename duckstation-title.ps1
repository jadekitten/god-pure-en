# Optional: makes DuckStation show "G.O.D pure" instead of the Japanese title.
# Usage: .\duckstation-title.ps1 "D:\path\to\DuckStation"          (add -Undo to put the Japanese title back)
# Changes one line, for this game only, in resources\gamedb.yaml. Run it again after a DuckStation update.
param([Parameter(Mandatory)][string]$DuckStation, [switch]$Undo)
$ErrorActionPreference = 'Stop'
$file = Join-Path $DuckStation 'resources\gamedb.yaml'
if (-not (Test-Path -LiteralPath $file)) { throw "resources\gamedb.yaml was not found in $DuckStation. Give the folder that holds the DuckStation program." }
$file = (Resolve-Path -LiteralPath $file).ProviderPath
$english = 'G.O.D pure'
$japanese = -join [char[]](0x30B8,0x30FC,0x30FB,0x30AA,0x30FC,0x30FB,0x30C7,0x30A3,0x30FC,0x30D4,0x30E5,0x30A2)
$new = if ($Undo) { $japanese } else { $english }
$utf8 = New-Object Text.UTF8Encoding($false, $true)
$text = $utf8.GetString([IO.File]::ReadAllBytes($file))
$entry = [regex]::Match($text, '(?m)^SLPS-00944:[^\n]*\n(?:[ \t][^\n]*\n)*')
$line = [regex]::Match($entry.Value, '(?m)^  localizedName: "([^"\r\n]*)"')
if (-not $entry.Success -or -not $line.Success) { throw "The entry for this game was not found, so nothing was changed. Use View > Show Localized Titles in DuckStation instead." }
if ($line.Groups[1].Value -eq $new) { "Already set to: $new"; return }
$at = $entry.Index + $line.Groups[1].Index
$text = $text.Substring(0, $at) + $new + $text.Substring($at + $line.Groups[1].Length)
[IO.File]::WriteAllBytes($file, $utf8.GetBytes($text))
"Done. Restart DuckStation to see the title: $new"
