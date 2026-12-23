# G.O.D pure (PS1): English translation (v1.0)

English fan translation patch for **G.O.D pure** (Imagineer, PlayStation, `SLPS-00944`).
Names and terms follow the English fan translation of the Super Famicom game, *G.O.D: Mezame yo to Yobu Koe ga Kikoe*. The PlayStation version has far more text than that one, so most of the script is newly translated. The translation was made with AI (Claude).

## What is translated
- All story text, menus, items, skills, enemies, battles, shops, notebook and the debug room.
- A proportional English font and text engine, so lines fit the original windows.
- Graphics: title screen, chakra badges, HAPPY9 scratch cards, computer screen, minigame messages and town signs.
- The Japanese lettering in the opening movie. The other movies have no speech or Japanese writing.

## Applying the patch
Download `GOD_pure_EN_v1.0.xdelta` from this repository's Releases page. You need your own copy of the Japanese disc.

**Easy way (Windows, from a `.chd` or `.bin`):** put the patch, `chdman.exe` and `xdelta3.exe` next to `apply.ps1`, then run this in PowerShell:

```powershell
.\apply.ps1 "G.O.D pure (Japan).chd"
```

It checks the disc before and after patching and does not change your original file.

**By hand:**

```sh
chdman extractcd -i "G.O.D pure (Japan).chd" -o jp.cue -ob jp.bin
xdelta3 -d -s jp.bin GOD_pure_EN_v1.0.xdelta "GOD pure (English).bin"
chdman createcd -i "GOD pure (English).cue" -o "GOD pure (English).chd"
```

| Image (one MODE2/2352 track) | Size | SHA-1 | MD5 |
|---|---|---|---|
| Japanese | 489,919,248 | `a771b5f362751845086e02f53b2c0dd7f302361a` | `19ec728d2b46c4b7e325fdbcd3dbe4fd` |
| English | 489,919,248 | `d657a5d0be296dfc92f7ef47439f3580260a070b` | `1e99399eefd91e9c3eb57cf2a4fa7b1f` |

## Debug room
Hold **L1 + R1** and press **Select** while walking around. Close the welcome message, then press the same buttons again to go back to where you were. The flags and warps in there can break story progress, so use a separate save.

## Testing and known limits
- Tested in MAME: every map loads, plus battles, shops, items, equipment, saving and every movie. It has not been played from start to finish, and has not been tested in DuckStation or on a real console.
- The audition and bath result pictures have only been checked as images, not seen in the game.
- The Chinese shop signs in Honmaka Kowloon and its tower are kept as scenery, and a few marks too small to read are unchanged.
- The "BLESS HQ" and "GIFTS" signs are best guesses, because the originals were hard to read.

## Source
- `tr/`: story text (`id|English`). `trx/`: names, menus, items, bosses and notebook.
- `src/engine.c`: text engine and debug room code. `tools/`: extraction, graphics, movie and build scripts (`tools/mk.py` builds the disc).

The tools are the working scripts from this project, shared for reference. Building also needs files extracted from your own disc, which are not included here.
