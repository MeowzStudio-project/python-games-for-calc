# Five Nights at Freddy's — TI-84 Plus CE-T Python Edition audit

**Audit date:** 6 December 2026  
**Inputs:** `FiveNightsAtFreddys.zip` and the three supplied screenshots  
**Target:** TI-84 Plus CE-T Python Edition (TI-84 Evo)

## Executive conclusion

The supplied archive is already a native TI-84 Plus CE C build of this FNaF port. The project's own TI-84 documentation explicitly lists the TI-84 Plus CE, **CE Python**, and TI-83 Premium CE as supported, with the same nights, AI and pictures. There is therefore no need to translate the game to TI-Python to make it run on the CE-T Python Edition.

The recommended path is to use the supplied native `.8xp` executable, its ten `.8xv` data AppVars and the bundled CE C libraries. The program runs on the calculator's eZ80/CE C environment, uses GraphX's 8-bit indexed-colour mode, and contains eZ80 assembly-accelerated image/drawing routines. The TI-Python interpreter is a separate environment and is not involved in this executable.

**Important limitation:** the uploaded ZIP contains compiled calculator files, not a complete editable C source tree. I inspected the binaries and compared their structure and behavior with the project's publicly available GPL-3.0 CE source. I have not claimed to have rebuilt or recompiled a new executable in this audit; the supplied executable is already the appropriate CE target build. Physical-device frame-rate testing remains to be done on the actual calculator.

## 1. Archive inventory and integrity

All 12 files in the ZIP were extracted and checked. TI variable-file checksums are valid.

| File | Size (bytes) | Role |
|---|---:|---|
| `FNAF.8xp` | 29,932 | Protected/compiled main CE program |
| `FNAFD0.8xv` | 63,213 | Game asset data, part 0 |
| `FNAFD1.8xv` | 64,660 | Game asset data, part 1 |
| `FNAFD2.8xv` | 62,715 | Game asset data, part 2 |
| `FNAFD3.8xv` | 59,062 | Game asset data, part 3 |
| `FNAFD4.8xv` | 61,861 | Game asset data, part 4 |
| `FNAFD5.8xv` | 62,933 | Game asset data, part 5 |
| `FNAFD6.8xv` | 62,537 | Game asset data, part 6 |
| `FNAFD7.8xv` | 64,606 | Game asset data, part 7 |
| `FNAFD8.8xv` | 58,379 | Game asset data, part 8 |
| `FNAFD9.8xv` | 37,363 | Game asset data, part 9 |
| `clibs.8xg` | 17,809 | Group of CE C runtime libraries |

The ten data AppVars total **597,329 bytes**. The executable plus data AppVars total **627,261 bytes**, consistent with the upstream guide's approximately 630 KB archive figure. The `FNAF.8xp` header carries the build comment `2026-12-04T23:48:48+0000 v15.0` (CE C toolchain v15.0).

The `clibs.8xg` group contains:

| Library AppVar | Size (bytes) |
|---|---:|
| `LibLoad` | 1,131 |
| `GRAPHX` | 11,354 |
| `FONTLIBC` | 2,450 |
| `KEYPADC` | 101 |
| `FILEIOC` | 2,621 |

The executable/data set is internally coherent: CE startup code requests the `FNAFD0` through `FNAFD9` variables and reports a missing AppVar by name if one is absent.

## 2. Target architecture and performance recommendation

### Execution target

- **Game executable:** native CE C program for the eZ80, not a tokenized TI-BASIC program and not a TI-Python script.
- **Python Edition:** TI-Python is based on CircuitPython and runs in a separate TI-Python environment. It does not accelerate or host this native C program.
- **Graphics:** the CE build calls GraphX and places the LCD in 8-bit palettized mode. Each screen pixel is a palette index; GraphX supports up to 256 on-screen palette entries. The palette entries are 16-bit colour values, but the framebuffer is 8-bit indexed colour. This is an intentional speed/memory tradeoff, not a limitation of the LCD panel.
- **Optimisation:** the CE makefile enables `CE_ASM` and assembles dedicated eZ80 routines for picture expansion and drawing. The CE engine also uses GraphX's double-buffer swap/wait path and reuses scene data between frames.

### Frame/update loop

The CE main loop uses the calculator's 32,768 Hz clock to schedule **60 game simulation steps per second**. It allows up to eight catch-up updates before drawing and discards excessive backlog rather than running the simulation in a burst. The display is presented using GraphX buffer swapping and frame waiting. This is a sensible architecture for the eZ80; rewriting the same renderer in TI-Python would discard the native C and assembly path and is not recommended for a real-time port.

This confirms the intended update rate and synchronization strategy, not a measured guarantee of 60 displayed frames per second on every OS/device state.

### RAM

The CE code requests one contiguous user-RAM region. The declared minimum for its two main working buffers is:

- Scene buffer: `534 × 120 = 64,080` bytes
- Extra/decode buffer: `160 × 120 = 19,200` bytes
- **Total requested working buffers: 83,280 bytes**

That is not the total process footprint: the executable, static state, stack, library/runtime overhead and any other allocations also need room. The upstream installation guide consequently warns that the game needs nearly all available RAM and recommends archiving other programs and lists first. The ten large image/data AppVars are stored separately in Archive and are opened by the program as data sources; they are not ten full image copies loaded into RAM at startup.

## 3. Visual asset and screenshot findings

The three screenshots are consistent with the CE version's documented layouts:

1. **Title screen:** dark Freddy face, grain/static, horizontal scanline effects, white pixel-style title and `New Game`/`Continue` selection.
2. **Camera monitor:** 12 AM/Night 1 HUD, phone-call subtitle, Show Stage name, camera-map buttons and bottom-left power/usage HUD.
3. **Office:** dark office image, 12 AM/Night 1 clock, power percentage and usage bars.

The CE view code defines the same HUD placements: clock/night at the upper right, power and usage at the lower left, phone call panel near the top and the camera map at the lower right. The supplied screenshots therefore work as visual reference for the shipped implementation, rather than describing an unrelated layout.

The original office/camera backgrounds are wide (source documentation describes 1600×720 originals reduced to approximately 533×240). The CE version displays a 320-pixel-wide view from this wider scene and pans when the player looks left/right. The source project explains that this extra horizontal pan compensates for adapting the original wide game to the calculator's 4:3 screen.

The data is not a set of ordinary BMP/PNG files. It is packed image/palette/font/map data in AppVars, decoded as needed. The public asset packer documents shared image tiles, Huffman/quantised picture data for the source asset set, custom packed fonts, small UI images and a bit-packed camera map. The CE engine uses compressed picture grids and palette maps, with eZ80 assembly for the inner pixel expansion loop.

## 4. Recovered game rules and timing

The following mechanics are directly supported by the public game's `night.c` source, which the CE-specific `rules.c` includes rather than rewriting the rules.

### Night duration

The first in-game hour lasts 90 seconds; each of the next five hour intervals lasts 89 seconds. A full 12 AM to 6 AM shift is therefore approximately **535 seconds (8 minutes 55 seconds)**.

### Starting AI levels

The table is ordered **Freddy, Bonnie, Chica, Foxy**. Each level is a 0–20 movement probability threshold.

| Night | Freddy | Bonnie | Chica | Foxy |
|---|---:|---:|---:|---:|
| 1 | 0 | 0 | 0 | 0 |
| 2 | 0 | 3 | 1 | 1 |
| 3 | 1 | 0 | 5 | 2 |
| 4 | 1 or 2 (random) | 2 | 4 | 6 |
| 5 | 3 | 5 | 7 | 5 |
| 6 | 4 | 10 | 12 | 16 |

At each movement opportunity the game rolls an integer from 1 to 20; the animatronic moves when the roll is less than or equal to its current AI level. The movement opportunity intervals are:

| Animatronic | Opportunity interval |
|---|---:|
| Freddy | 3.02 s |
| Bonnie | 4.97 s |
| Chica | 4.98 s |
| Foxy | 5.01 s |

During the shift, Bonnie gains one AI point at 2 AM, 3 AM and 4 AM. Chica and Foxy gain one point at 3 AM and 4 AM. Values are capped at 20. Freddy does not receive these hourly increments.

### Movement behaviour

- **Bonnie** moves through the west-side route: Show Stage to Backstage/Dining Area branches, then West Hall/West Hall Corner, and finally the left door.
- **Chica** moves through the east-side route: Dining Area, Restrooms/Kitchen/East Hall branches and East Hall Corner, then the right door.
- **Freddy** follows the ordered route `1A → 1B → 7 → 6 → 4A → 4B → right door`. He generally advances while the monitor is down; his final approach can occur while the player is watching a different camera. Watching Freddy's current camera delays his progress.
- **Bonnie/Chica at a door:** a closed matching door sends the character back into the camera route. An open door lets the character enter the office; lowering the monitor after that triggers the jumpscare. If an animatronic has entered, the monitor can be forced down after 30 seconds.
- **Foxy:** camera use stalls his progress. When he is ready to run, his West Hall run is represented on camera 2A; once the run reaches the door, a closed left door prevents the jumpscare but Foxy bangs on it and drains power. An open left door causes the jumpscare.
- **Golden Freddy and hallucinations:** the code includes the 2B poster event, Golden Freddy sequence, occasional hallucination flashes and the `IT'S ME` effect.

### Power drain

Power starts at **999 internal points**, displayed as `power / 10` (so the HUD initially displays 99%).

Each second, drain equals the number of usage bars:

`usage = 1 + monitor_up + left_door_closed + right_door_closed + any_light_on`

This yields one to five usage units. An additional one-point drain is applied on later nights at these intervals:

| Night | Extra 1-point drain interval |
|---|---:|
| 1 | None |
| 2 | Every 6 s |
| 3 | Every 5 s |
| 4 | Every 4 s |
| 5 | Every 3 s |
| 6 | Every 3 s |

Foxy's blocked-door bang drain is `10 + 50 × previous_bangs`; the bang counter increments up to 40. Thus the first blocked run costs 10 points, the second 60, the third 110, and so on. When power reaches zero, both doors open, the lights and monitor switch off and the power-out/Freddy sequence begins.

## 5. Controls

| Calculator key | Function |
|---|---|
| `←` / `→` or `4` / `6` | Turn/look left and right in the office |
| `7` | Left door |
| `1` | Left light |
| `9` | Right door |
| `3` | Right light |
| `2nd`, `ENTER` or `8` | Raise/lower monitor |
| `1`–`7` | Select camera while monitor is up |
| Arrow keys | Move to an adjacent camera on the map |
| `0` or `DEL` | Mute Phone Guy call |
| `CLEAR` | Pause |
| `MODE` | Keep current night and quit |

The calculator port has no in-game audio playback; calls are shown as subtitles and sound cues as captions.

## 6. Installation on the TI-84 Plus CE-T Python Edition

1. Back up important calculator data.
2. Use TI Connect CE to send `FNAF.8xp` and all ten `FNAFD0.8xv`–`FNAFD9.8xv` AppVars. Do not rename them.
3. Send `clibs.8xg` if its CE C libraries are not already installed. The group contains `LibLoad`, `GRAPHX`, `FONTLIBC`, `KEYPADC` and `FILEIOC`.
4. Archive other programs/lists and ensure sufficient contiguous RAM is available. The game's own startup screen reports either a missing AppVar or insufficient RAM if it cannot start.
5. Enable ASM launching using the correct arTIfiCE version for the calculator's OS, then launch `prgmFNAF`.

**arTIfiCE OS selection (checked against the current project page on 6 December 2026):**

- CE OS **5.8.4 or earlier**: use arTIfiCE v2.1 (v2 supports through OS 5.8.4).
- CE OS **5.8.5**: use arTIfiCE v3.0. The v3 instructions require the Inequalz app and the `arTIfiCE.8xp` plus `INEQUVAR.8xv` files; follow the current installer sequence on the arTIfiCE site.

The arTIfiCE page explicitly lists the TI-84 Plus CE-T (Python Edition) as a supported model.

## 7. Build/rebuild recommendation

**Best choice: keep the native CE C implementation.** It is already the right target. A TI-Python rewrite would have to recreate image decompression, palette rendering, map/HUD, input timing and the 60 Hz simulation without the CE C/assembly renderer. There is no performance benefit from moving this native eZ80 program onto the TI-Python interpreter.

For source-level modifications, use the public NumPlay FNaF CE source tree and CE C toolchain project. Its CE makefile is configured for compressed/archived output, `-Oz`, custom picture AppVars and eZ80 assembly files (`pic_ez80.s`, `draw_ez80.s`). The repository's root Makefile documents `make port TARGET=ti84ce` as the CE build path.

**Source/asset boundary:** the public project's code is licensed GPL-3.0. The README states that the game pictures and words retain their own terms. Do not assume the images/text are relicensed under GPL simply because the C code is GPL-3.0.

## 8. What this audit does not claim

- It does not claim a new `.8xp` was compiled or tested on a physical TI-84 Evo.
- The uploaded archive does not contain editable `.c`/`.h` source files; it contains the compiled calculator executable, packed assets and C libraries.
- The public `v1.24.33` sources used as a technical reference match the CE architecture and mechanics, but the build comment alone is not enough to prove the uploaded binary is byte-for-byte from that exact Git commit.
- A real calculator test should confirm available contiguous RAM, library versions, input response and sustained rendered frame rate on the user's actual OS.

## References

- [FNaF port README (v1.24.33)](https://raw.githubusercontent.com/Mason363/NumPlay/v1.24.33/games/fnaf/README.md)
- [CE build makefile](https://raw.githubusercontent.com/Mason363/NumPlay/v1.24.33/games/fnaf/ce/makefile)
- [CE entry point and 60 Hz loop](https://raw.githubusercontent.com/Mason363/NumPlay/v1.24.33/games/fnaf/ce/src/main.c)
- [CE memory layout](https://raw.githubusercontent.com/Mason363/NumPlay/v1.24.33/games/fnaf/ce/src/fnaf.h)
- [CE game rules](https://raw.githubusercontent.com/Mason363/NumPlay/v1.24.33/games/fnaf/src/night.c)
- [CE scene/UI renderer](https://raw.githubusercontent.com/Mason363/NumPlay/v1.24.33/games/fnaf/ce/src/view.c)
- [CE calculator/GraphX/file I/O layer](https://raw.githubusercontent.com/Mason363/NumPlay/v1.24.33/games/fnaf/ce/engine/ce_calc.c)
- [arTIfiCE compatibility and instructions](https://yvantt.github.io/arTIfiCE/)
- [CE C Toolchain GraphX documentation](https://ce-programming.github.io/toolchain/libraries/graphx.html)
- [TI-Python environment documentation](https://education.ti.com/html/webhelp/EG_TI84PlusCE-TPY/UK/content/eg_gsguide/m_apps/apppyfray.HTML)
