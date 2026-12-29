# G.O.D pure (PS1): English translation (v1.3)

English fan translation patch for **G.O.D pure** (Imagineer, PlayStation, `SLPS-00944`).
Names and terms follow the English fan translation of the Super Famicom game, *G.O.D: Mezame yo to Yobu Koe ga Kikoe*. The PlayStation version has far more text than that one, so most of the script is newly translated. The translation was made with AI (Claude).

## What is translated
- All story text, menus, items, skills, enemies, battles, shops, notebook and the debug room.
- A proportional English font and text engine, so lines fit the original windows.
- Graphics: title screen, chakra badges, HAPPY9 scratch cards, computer screen, minigame messages and town signs.
- The Japanese lettering in the opening movie. The other movies have no speech or Japanese writing.

## Applying the patch
Download `GOD_pure_EN_v1.3.xdelta` from this repository's Releases page. You need your own copy of the Japanese disc.

**Easy way (Windows, from a `.chd` or `.bin`):** put the patch, `chdman.exe` and `xdelta3.exe` next to `apply.ps1`, then run this in PowerShell:

```powershell
.\apply.ps1 "G.O.D pure (Japan).chd"
```

It checks the disc before and after patching and does not change your original file.

**By hand:**

```sh
chdman extractcd -i "G.O.D pure (Japan).chd" -o jp.cue -ob jp.bin
xdelta3 -d -s jp.bin GOD_pure_EN_v1.3.xdelta "GOD pure (English).bin"
chdman createcd -i "GOD pure (English).cue" -o "GOD pure (English).chd"
```

| Image (one MODE2/2352 track) | Size | SHA-1 | MD5 |
|---|---|---|---|
| Japanese | 489,919,248 | `a771b5f362751845086e02f53b2c0dd7f302361a` | `19ec728d2b46c4b7e325fdbcd3dbe4fd` |
| English | 489,919,248 | `6c3e61f186351feeb1dada618667794d01e0b1ee` | `e234d20d4455843502289041bdf8a85c` |

## Debug menus
The game has two leftover developer menus. Both codes work while you are walking around:

| Hold | Press | Opens |
|---|---|---|
| **L1 + R1** | **Select** | The debug room: story flags, warps, shops, battles, effects, sounds, party and levels |
| **L1 + R1** | **Start** | The developers' start menu, in Hometown: Debug, Event, Battle, Load, Save, Movie, Set level, Opening, Staff roll, EXP |

Close any open message or menu, then press the same buttons again to go back to where you were. The options in both can break story progress, so use a separate save.

## Optional: English title in DuckStation
DuckStation takes the name in its title bar from its own game list, so it shows the Japanese title. There are two ways to change that:

- **In DuckStation:** turn off **View > Show Localized Titles**. This gives every game its non-localized title.
- **This game only:** close DuckStation, then run the script below with the folder that holds the DuckStation program. It changes one line in `resources\gamedb.yaml`, and the title becomes "G.O.D pure". Add `-Undo` to put the Japanese title back. A DuckStation update may replace that file; if so, run it again.

```powershell
.\duckstation-title.ps1 "C:\path\to\DuckStation"
```

## Testing and known limits
- Tested in MAME: every map loads, plus battles, shops, items, equipment, saving and every movie.
- Tested in Beetle PSX HW and Beetle PSX: the opening, up to walking around freely.
- Every walking route on the disc is identical to the Japanese original, and about 100 scenes that use them were run next to the Japanese version.
- v1.2 was tested briefly in DuckStation 0.1-13173: new game, menus, a battle, saving and loading, the opening movie and both debug codes.
- It has not been played from start to finish, and has not been tested on a real console.
- The Chinese shop signs in Honmaka Kowloon and its tower are kept as scenery, and a few marks too small to read are unchanged.
- The "BLESS HQ" and "GIFTS" signs are best guesses, because the originals were hard to read.

## Source
- `tr/`: story text (`id|English`). `trx/`: names, menus, items, bosses and notebook.
- `src/engine.c`: text engine and debug codes. `tools/`: extraction, graphics, movie and build scripts (`tools/mk.py` builds the disc).

The tools are the working scripts from this project, shared for reference. Building also needs files extracted from your own disc, which are not included here.

## Changes
- **v1.3:** fixed characters walking to the wrong place in scenes, which could freeze the game for good, first of all when Mom leaves the bedroom at the start ([issue #1](https://github.com/jadekitten/god-pure-en/issues/1)). v1.0 to v1.2 damaged most of the walking routes in the game, so please update. Use a memory card save or a new game with v1.3; an emulator save state from an older version still holds the damaged data.
- **v1.2:** added a button code (L1 + R1 + Start) for the developers' start menu, which the finished game never opens. Fixed the debug room code returning you to the wrong map when used right after loading a save.
- **v1.1:** fixed overlapping titles in the notebook's "About This World" list, text running past its frame in the Chakra lesson, and a missing button symbol.
- **v1.0:** first version.
