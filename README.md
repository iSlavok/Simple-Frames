# Simple Frames

A lightweight server-side Fabric mod that lets you make item frames **invisible** with shears — leaving only the item floating on your wall — and **wax them with honeycomb** to lock the item in place.

## Features

- ✂️ **Shear an item frame** to make it invisible. The frame stays fully functional — only its border disappears.
- 🧵 **Restore it with leather** (optional). Hit an invisible frame with leather to bring the border back.
- 🪄 **Persists on pickup.** Break an invisible frame and it drops as a special item that keeps its invisibility when placed again.
- ✨ **Glow item frames supported.** Vanilla glow frames can be made invisible too — the item keeps its fullbright glow, only the frame vanishes.
- 🍯 **Wax a frame with honeycomb** to lock it — the item can no longer be rotated or swapped (just like waxing a sign), and its visibility is frozen too: shears and leather do nothing to a waxed frame until you un-wax it. Only frames that already hold an item can be waxed.
- 🪓 **Un-wax with any axe.** Right-click a waxed frame with an axe to remove the wax (the axe takes durability, vanilla-style).
- 🔒 **Optional full lock.** By default waxing only blocks right-click interactions; enable `waxFullLock` to also make a waxed frame invulnerable.
- 🖱️ **Pick the button.** Each interaction (shears, leather, honeycomb, axe) can fire on left-click, right-click, or both — configurable per interaction.
- ⚙️ **Configurable.** Toggle damage/consumption for every tool and every part of the wax feature, plus per-action permission nodes (plugin) — via config file, in-game command, or a config screen in single-player ([Mod Menu](https://modrinth.com/mod/modmenu) + [YACL](https://modrinth.com/mod/yacl), Minecraft 1.19.4+).
- 🖥️ **Server-side.** No client mod required for other players to see the effect.

## Usage

1. Place an item (or leave it empty) in a normal or glow item frame.
2. Hit the frame with **shears** → the frame becomes invisible.
3. To undo, hit the invisible frame with **leather** (if leather restoration is enabled).

**Waxing** (an invisible frame can also be waxed — the two states combine):

1. Put an item in a frame, then right-click it with **honeycomb** → the frame is locked: its rotation *and* its visibility are frozen. Trying to rotate, swap, or shear/leather it plays a denied click.
2. Right-click the waxed frame with **any axe** → the wax comes off, and shears/leather work again.

Wax is not kept when the frame is broken. Consumption is vanilla-style (one honeycomb to wax, axe durability to un-wax; free in creative).

**Interaction buttons** (configurable):

By default shears and leather act on **left-click**; honeycomb and axe act on **both** buttons. Change any of them to `LEFT`, `RIGHT`, or `BOTH`. When shears or leather also accept right-click, a **plain right-click does the mod action when it applies** (shears on a visible frame → invisible, leather on an invisible frame → restored) and otherwise just places the item like vanilla; **sneak + right-click always places/rotates**, so you can place the tool even when the action would fire. The axe on left-click only matters while `waxFullLock` is on — otherwise a left-click just knocks the item out (which frees the wax anyway).

## Commands

| Command | Description |
| --- | --- |
| `/simpleframes doShearsBreak <true\|false>` | Whether shears take durability damage / break when used. |
| `/simpleframes doLeatherFix <true\|false>` | Whether invisible frames can be restored with leather. |
| `/simpleframes enableWax <true\|false>` | Master toggle for the whole wax feature. |
| `/simpleframes waxFullLock <true\|false>` | `false` blocks right-click only; `true` also makes a waxed frame invulnerable. |
| `/simpleframes doAxeBreak <true\|false>` | Whether axes take durability damage when removing wax. |
| `/simpleframes doLeatherConsume <true\|false>` | Whether leather is consumed when restoring a frame. |
| `/simpleframes doHoneycombConsume <true\|false>` | Whether honeycomb is consumed when waxing. |
| `/simpleframes shearsButton <LEFT\|RIGHT\|BOTH>` | Which button makes a frame invisible with shears. |
| `/simpleframes leatherButton <LEFT\|RIGHT\|BOTH>` | Which button restores a frame with leather. |
| `/simpleframes honeycombButton <LEFT\|RIGHT\|BOTH>` | Which button waxes a frame with honeycomb. |
| `/simpleframes axeButton <LEFT\|RIGHT\|BOTH>` | Which button removes wax with an axe. |

Running a subcommand without a value prints the current setting.

**Permissions.** The command is guarded by the node `simpleframes.command`. If [fabric-permissions-api](https://modrinth.com/mod/fabric-permissions-api) (e.g. via LuckPerms) is installed, grant that node; otherwise it falls back to vanilla operator **level 3**. On 26.2+ the check goes through Fabric API's permission API (node `simpleframes:command`); on 26.1.x only the operator level counts.

**(Plugin only)** Each interaction is additionally gated by a permission node — `simpleframes.use.shear`, `simpleframes.use.restore`, `simpleframes.use.wax`, `simpleframes.use.unwax` — all `default: true`, so everything works out of the box. Revoke a node to stop those players from using that interaction.

## Configuration

Config file: `config/SimpleFrames.conf`

```properties
# Do shears get damaged and break
doShearsBreak=true

# True if you want to reverse invisible frames back with leather
fixWithLeather=true

# Enable the wax feature: honeycomb locks an item's rotation, an axe unlocks it
enableWax=true

# false = waxing blocks only right-click; true = a waxed frame is also invulnerable
waxFullLock=false

# Do axes get damaged when removing wax
doAxeBreak=true

# Which mouse button triggers each interaction: LEFT, RIGHT, or BOTH.
# Shears/leather on RIGHT (or BOTH): sneak + right-click = vanilla place/rotate,
# plain right-click = the mod action.
shearsButton=LEFT
leatherButton=LEFT
honeycombButton=BOTH
axeButton=BOTH

# Do leather / honeycomb get consumed when used
doLeatherConsume=true
doHoneycombConsume=true
```

## Requirements

- Minecraft **1.18 – 26.4.1** (every version in between is supported)
- [Fabric Loader](https://fabricmc.net/)
- [Fabric API](https://modrinth.com/mod/fabric-api)
- [Fabric Language Kotlin](https://modrinth.com/mod/fabric-language-kotlin)

## Supported versions

Built from a single source with [Stonecutter](https://stonecutter.kikugie.dev/): one jar per build anchor, each covering a patch band. Every Minecraft version from 1.18 to 26.4.1 is covered with no gaps.

| Build anchor | Covers | Java |
| --- | --- | --- |
| 1.18.2 | 1.18 – 1.18.2 | 17 |
| 1.19.4 | 1.19 – 1.19.4 | 17 |
| 1.20.4 | 1.20 – 1.20.4 | 17 |
| 1.20.6 | 1.20.5 – 1.20.6 | 21 |
| 1.21.1 | 1.21 – 1.21.1 | 21 |
| 1.21.3 | 1.21.2 – 1.21.3 | 21 |
| 1.21.4 | 1.21.4 | 21 |
| 1.21.8 | 1.21.5 – 1.21.8 | 21 |
| 1.21.10 | 1.21.9 – 1.21.10 | 21 |
| 1.21.11 | 1.21.11 | 21 |
| 26.1.2 | 26.1 – 26.1.2 | 25 |
| 26.2 | 26.2 | 25 |
| 26.3 | 26.3 | 25 |
| 26.4.1 | 26.4 – 26.4.1 | 25 |

## Building

Requires **JDK 25** (the Gradle daemon is pinned to it) plus JDK 17 and 21 for the server tests.

```bash
./gradlew build            # builds every version
./gradlew ":1.21.8:build"  # builds a single anchor
```

Each anchor's jar lands in `versions/<anchor>/build/libs/`.

## Checks

An anchor is compiled against a single Minecraft version but claims a whole band, and compiling proves nothing about the versions it was not compiled against: members move within a patch band, which ships as a `NoSuchMethodError` on somebody's server. So every claimed version is checked:

```bash
scripts/check.sh           # build, tests, plugin, and every jar against every version it claims
scripts/check.sh --smoke   # also plays on a real server of every version, mod and plugin
```

CI runs the same script. To support a new patch, add it to `gameVersions` in the build script and to `minecraft_versions` in `gradle.properties`, then let the checks decide. The `minecraft` range in `fabric.mod.json` is derived from that list, never written by hand.

## Server plugin (Paper / Purpur / Folia)

The same behaviour is also available as a **server plugin** (no client mod needed on either side) in [`plugin/`](plugin) — a standalone Gradle build on the Paper API. One jar runs on Paper, Purpur and Folia (`folia-supported`), across MC 1.18+. (Paper-family only: it uses the Adventure API so the item name renders non-italic on every version — pure Spigot doesn't bundle Adventure.)

```bash
./gradlew -p plugin build       # build + tests (MockBukkit)
./gradlew -p plugin runServer   # boot a Paper server with the plugin (-Prun_mc=1.21.8)
```

Same features (shear → invisible, leather → restore, honeycomb → wax, axe → un-wax, persistence through breaking, per-interaction button modes, the full `doShearsBreak`/`fixWithLeather`/`enableWax`/`waxFullLock`/`doAxeBreak`/`doLeatherConsume`/`doHoneycombConsume`/`shearsButton`/`leatherButton`/`honeycombButton`/`axeButton` config, `/simpleframes` command gated by `simpleframes.command`, plus per-action `simpleframes.use.*` permission nodes). The plugin jar lands in `plugin/build/libs/`.

## License

[MIT](LICENSE) © iSlavok
