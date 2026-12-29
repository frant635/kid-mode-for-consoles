# Kid Mode for Retro Handhelds (R36S, J36 Ultra)

Make an R36S or J36 Ultra kid-friendly: **power on, see covers, play, return to the covers**. No system lists, settings or apps for a child to get lost in or break.

[![build](https://github.com/frant635/modo-kid-for-consoles/actions/workflows/build.yml/badge.svg)](https://github.com/frant635/modo-kid-for-consoles/actions/workflows/build.yml) [![MIT license](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

Made for parents who want to give a child a cheap emulation console with a short, hand-picked list of games. It works with the software already on the console: there is no new firmware to flash.

**English** · [Español](README.es.md)

| Console | How it works | Status |
|---|---|---|
| **J36 Ultra** (Android 5.1, board K1001P95) | Custom app that replaces the home menu | Tested on one unit |
| **R36S** (ArkOS) | EmulationStation theme plus EmulationStation and RetroArch settings | Used on one unit; automated checks only in simulation |

Models that look the same can run different software. **Check yours before installing anything.**

> **No games, BIOS files or cover art are included.** Use games you have the right to use. Back up your card first. Use at your own risk.

## J36 Ultra (Android)

### What it does
- **A** opens a game. **Holding Start for 2 seconds** returns to the covers.
- Blocks the buttons that open the emulator menu during a game.
- If another screen appears (settings, factory menu), it goes back to the covers.
- Writes cartridge saves every second.
- **Adult access:** on the covers, hold **L1 + R1** and press **↑ ↑ ↓ ↓**.

On-screen messages follow the console language: English or Spanish.

### Install
You need a computer with [adb](https://developer.android.com/tools/releases/platform-tools), Python 3 and JDK 17. Building also needs Android SDK `build-tools` 30.0.3 and platform 22.

1. On the console, enable developer options and debugging. Ours accepted adb over Wi-Fi on port 5555.
2. Open and close any game from the original menu, so the emulator creates its settings.
3. Build:
   ```bash
   cd j36-ultra
   JAVA_HOME=… BUILD_TOOLS=…/build-tools/30.0.3 ANDROID_JAR=…/android-22/android.jar KEYSTORE=~/kidmode.jks ./scripts/build.sh
   ```
   Keep `kidmode.jks` safe. Without that key you can't update the app, only uninstall and reinstall it.
4. Write a `games.txt` file with one game per line, in display order, using the folders inside `games/` on the card:
   ```
   snes/My game.sfc
   gb/Another game.gb
   ```
   Supported systems: `nes snes gb gbc gba md gg ps1 arcade`.
5. With the card in the computer, create the list and download the covers:
   ```bash
   python3 card/make_list.py /path/to/card games.txt
   python3 card/get_covers.py games.txt covers
   ```
   `make_list.py` never moves or deletes games, and keeps a copy of the previous list.
6. Put the card in the console and install (this script has not been tested on a console yet; during development the app was installed with the tools in `adb/`):
   ```bash
   CONSOLE=192.168.x.x ./scripts/install.sh covers
   ```
7. On the console choose **Kid mode**, then **Always**. Restart and check that it boots to the covers.

`scripts/test.sh` presses the real buttons and checks the whole loop. Don't run it while someone is playing.

### Uninstall
```bash
adb connect 192.168.x.x:5555
adb shell pm uninstall peque.kid
```
The original menu comes back. Under `Android/data/com.xugame.gameconsole/files/`, saves stay in `saves/` and the emulator's previous settings are in `retroarch.cfg.original`.

### Privacy and permissions
The app doesn't request internet access and doesn't store or send button presses. It uses the accessibility service only to filter buttons and see which screen is in front. `WRITE_SECURE_SETTINGS` lets it turn that filter back on if it is switched off.

If you leave Wi-Fi debugging on, only use the console on networks you trust.

### Known issues
- **Game Boy Color and Game Boy Advance:** Pokémon Crystal and Golden Sun were still black after 17 seconds. It is not yet known whether this is a bug or a slow intro.
- **PS1:** in one test the game returned to the covers. Cause unconfirmed.
- **Untested:** removing the card while the console is on, and recovery after a crash.
- **Battery:** our unit barely charged while on. Charge it switched off.

## R36S (ArkOS)

1. Write `games.txt` as `folder/file|Display name`, for example `nes/game.zip|My game`.
2. Prepare the games card (`EASYROMS` partition):
   ```bash
   python3 r36s/prepare_card.py /path/to/EASYROMS games.txt
   ```
   This replaces the favourites with your list. It doesn't move games, and keeps a copy of every `gamelist.xml`.
3. Add covers to each `gamelist.xml`, for example with the ArkOS scraper.
4. On the console open **Ports → 000 PRESS A TO SET UP KID MODE**. It restarts in kid mode.

To leave a game, hold **Start for 2 seconds**.

**Back to normal:** copy `_kidmode/Restore normal mode.sh` to `ports/` and open it on the console. It restores the settings from before the install.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Testing other consoles and clearing up the known issues help most.

## Authors

Created by [frant635](https://github.com/frant635), with Claude (Anthropic) as co-author of the code and docs.

## License

Code under the [MIT license](LICENSE). Not affiliated with the console makers or the owners of any game.
