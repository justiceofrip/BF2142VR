# Battlefield 2142 VR — beta.4

**[Download the VR launcher / installer](https://github.com/justiceofrip/BF2142VR/releases/download/v0.2.0-beta.4-hotfix.4/BF2142VRSetup.exe)** — choose BF2142.exe, then **Install / Update**. Connect your headset and click **Play VR**.

One launcher provides **Check for updates**, **Repair**, **Save error report** and **Report on GitHub**. Updates verify signed file hashes and preserve settings/backups. Reports stay local until you review and attach them. [ZIP, release notes and validation](https://github.com/justiceofrip/BF2142VR/releases/tag/v0.2.0-beta.4-hotfix.4).

**Desktop / monitor players: [Download BF2142 Flat Viewer](https://github.com/justiceofrip/BF2142VR/releases/download/v0.2.0-flat-beta.2/BF2142FlatViewer.exe)** — open it and click **Play**. Automatic updates, desktop shortcut, repair and readable error reports. **No headset or SteamVR required.** [ModDB-ready ZIP and instructions](https://github.com/justiceofrip/BF2142VR/releases/tag/v0.2.0-flat-beta.2).

Beta.4 merges the accepted GPU menu/ADS work, stock/unlock sights, scope HUD fixes, weapon shimmer repair, corrected hands, more reliable swaps and left-hand crates while holding a gun. Native crate deployment briefly pauses gun fire before restoring it. See [changelog](CHANGELOG.md) and [installer details](docs/INSTALLER_UPDATER.md).

A PC VR port based on [BFVR by JayBiggsGMG and the BFVR contributors](https://github.com/JayBiggsGMG/BFVR-Battlefield-1942-VR-Mod). Play bot matches or join compatible multiplayer servers alongside desktop players.

**[VR ladder/input hotfix and downloads](https://github.com/justiceofrip/BF2142VR/releases/tag/v0.2.0-beta.3)** — [resolution / AA settings](docs/BF2142_RENDER_QUALITY.md).

| Download | Who needs it? |
| --- | --- |
| [BF2142-VR-0.2.0-beta.3.zip](https://github.com/justiceofrip/BF2142VR/releases/download/v0.2.0-beta.3/BF2142-VR-0.2.0-beta.3.zip) | Older VR release; use the beta.4 launcher above for current fixes. |
| [BF2142 Flat Viewer ZIP](https://github.com/justiceofrip/BF2142VR/releases/download/v0.2.0-flat-beta.2/BF2142-Flat-Viewer-0.2.0-beta.2.zip) | **Desktop players.** Extract, run BF2142FlatViewer.exe, click Play. Auto-updates and joins our community server. No headset / SteamVR needed. |

VR players do **not** install the flat addon too. Unmodified desktop clients can play on a compatible server, but need the addon to see VR gestures and use our proximity voice. The server also needs the VR server adapter and community bridge. This is a beta, with remaining animation and compatibility issues.

## Quick install

You need your own working **BF2142 v1.51** installation on Windows x64. Set up Reclamation/OpenSpy separately and confirm you can log in. VR has primarily been tested with Quest 3 controllers through Steam Link/SteamVR. **BF2142 Project Remaster v17 Final** is supported when extracted into `mods\Project_Remaster_v17_Final` (select it in the launcher's **Play VR Mod** dropdown or pass `-Mod Project_Remaster_v17_Final` to `Player.ps1`); keep `mods\bf2142` as stock v1.51.

1. Close BF2142, open BF2142VRSetup.exe, select `BF2142.exe`, and click **Install / Update**. The full ZIP and `Setup.cmd` remain an offline alternative.
2. Connect your headset to SteamVR. Open **Battlefield 2142 VR** and click **Play VR**. Use the same launcher for **Check for updates** and **Repair**.
3. For **BF2142 VR Crossplay Test**, click **Community Multiplayer**, then log in and select the server in the game browser. Keep the launcher open for the authenticated VR connection. It uses your current installed build. **Play VR** remains available for singleplayer and other servers.

**Updating from alpha or an earlier beta:** use the launcher’s **Install / Update** button. Healthy installations retain settings and original backups without a manual uninstall. If another mod changed game files or a backup is damaged, setup stops and preserves them. Flat players: switch from an old playtest EXE to the new Flat Viewer once; future addon and launcher updates are automatic.

- [Full installation instructions](scripts/bf2142/package/START%20HERE.txt) / [controls](scripts/bf2142/package/CONTROLS.txt) / [troubleshooting](scripts/bf2142/package/TROUBLESHOOTING.txt)
- [Flat addon and Reclamation Hub integration](docs/FLAT_ADDON.md)
- [Beta checks and known limitations](docs/BF2142_BETA_READINESS.md)

## Features

- Stereo VR and 6DoF head movement, recentering and recoil-free head rendering.
- Tracked weapons/hands, local arm IK, two-hand support, body holsters and empty hands.
- Controller-touch finger poses, physical crouch/prone, snap/smooth turning, head/controller-relative movement.
- Physical ADS, floating HUD, laser menus, a 3D walker lobby and locally repaired weapon surfaces.
- Vehicle gun head aiming within native limits, seat controls and traversal comfort improvements.
- Multiplayer controller aiming; remote tracked head, arms, approximate finger curls and held/holstered weapon visibility.
- Smoothed observer IK, bounded torso follow and approximate cosmetic hand/arm self-collision.
- Fist-bump haptic implementation and separate equipment contact cues.
- Left-hand grip-and-throw medical/ammo crates with native cooldowns.
- Community join helper, signed/versioned downloads and encrypted pose/audio bridge.
- Proximity audio and physical shoulder interaction for native squad radio.

The current render, optic, hand, holster and offhand-crate build was accepted in a headset test on October 3, 2026. This does not establish every weapon/headset combination. Earlier builds were exercised in two-client IK and outside-network crossplay sessions. The owner confirmed proximity voice worked with the second `vrtester` client; separate-PC microphone routing and voice quality still need broader testing. Read the [known limits](docs/BF2142_BETA_READINESS.md).

## For contributors and BF2 ports

**Start with the separate [IK transfer guide](docs/ik/README.md)**: source map, engine boundaries, failure cases and regression workflow. See [changes since alpha](docs/BF2_POST_ALPHA_UPDATES.md) and the broader [BF2 porting guide](docs/BF2_PORTING.md). Reusable math does not make BF2142 memory offsets valid in BF2.

[Build instructions](docs/BUILD_BF2142.md) / [hosting](docs/BF2142_COMMUNITY_HOSTING.md) / [roadmap](docs/BF2142_ROADMAP.md) / [developer handoff](docs/AI_DEVELOPER_HANDOFF.md).

## Credits and ownership

Original BFVR work: JayBiggsGMG and BFVR contributors. BF2142 adaptation: justiceofrip. [Upstream provenance](UPSTREAM.md), [MIT license](LICENSE), [third-party notices](THIRD_PARTY_NOTICES.md).

No Battlefield executable, maps, game archives, decoded meshes/textures or account data are included. Setup derives its repaired models and lobby from each player's own installation. Generated assets remain game content and must not be redistributed as mod source. Community project, unaffiliated with EA or DICE.
