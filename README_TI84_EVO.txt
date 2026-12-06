FNAF — TI-84 Plus CE-T Python Edition transfer bundle

This bundle preserves the original uploaded calculator files without renaming or modifying them.

TRANSFER FILES
  FNAF.8xp
  FNAFD0.8xv through FNAFD9.8xv
  clibs.8xg (CE C library group; install only if the libraries are not already present)

INSTALL
1. Back up calculator data.
2. Send FNAF.8xp and all ten FNAFD*.8xv files with TI Connect CE.
3. Send clibs.8xg if LibLoad, GRAPHX, FONTLIBC, KEYPADC and FILEIOC are not already installed.
4. Archive other programs/lists and free contiguous RAM. The game requests 83,280 bytes for its scene and image-decode working buffers; more RAM is needed for program/runtime/stack.
5. Enable ASM launching with the appropriate arTIfiCE version for your OS, then run prgmFNAF.

arTIfiCE OS note (checked 6 Dec 2026):
- CE OS 5.8.4 or earlier: arTIfiCE v2.1
- CE OS 5.8.5: arTIfiCE v3.0 (requires Inequalz; follow the official setup sequence)

The port is native CE C/eZ80 and uses GraphX 8-bit palette rendering. It is already documented as supporting the CE Python Edition. It does not run as a TI-Python script.

See FNAF_TI84_EVO_Audit.md for the reverse-engineering report, game logic, memory and graphics analysis, and source references.
Official arTIfiCE instructions: https://yvantt.github.io/arTIfiCE/
Upstream FNaF port documentation: https://raw.githubusercontent.com/Mason363/NumPlay/v1.24.33/games/fnaf/README.md
