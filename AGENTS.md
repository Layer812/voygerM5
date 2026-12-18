# Agent / Developer Handoff Entry Point

This repository is **voygerM5** for the M5Stack StopWatch. All current
application sources, bundled assets, tools, tests, and build definitions are
tracked in this repository.

**Read these files before changing code:**

1. [rule.txt](rule.txt) — fixed development rules, hardware startup and flash
   safety requirements; change only with the user's agreement.
2. [voyger.txt](voyger.txt) — current state, architecture, verified hardware
   outcomes, known limitations, prioritized future work and reproduction steps.
3. [SOURCE_MANIFEST.txt](SOURCE_MANIFEST.txt) — audited tracked-file inventory
   and blob identifiers for source completeness.

Source of truth: **the current main branch**, especially
`firmware/src/main.cpp`, `firmware/include/*`, `firmware/boards/*`,
`firmware/platformio.ini`, and `tools/verify_ota0.py`.

The historical `source/SV_R16F8_WARP_FX_COM16.zip` is **not** the latest
source. Use a fresh clone or GitHub's main-branch archive.

Before ending a development session, update `voyger.txt` with actual
implementation, verified/unverified results, remaining bugs and next steps.
Refresh `SOURCE_MANIFEST.txt` if files were added/removed. Do not add the
undocumented Easter egg or story ending to public README files.

Do not erase or arbitrarily flash a StopWatch. Flash only the verified live
bootable APP using the guarded script, and only when directed by the user.
