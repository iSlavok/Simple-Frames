# Simple Frames

Make your item frames **invisible** — shear a frame and the wooden border disappears, leaving just the item floating on your wall. No more ugly borders breaking up your builds, map walls, or item displays.

You can also **wax** a frame with honeycomb to lock the item in place.

Fully **server-side**: install it on the server and every vanilla client sees the effect — **no client mod required**. Available as a **Fabric mod** and as a **Paper / Purpur / Folia plugin** for Minecraft **1.18 – 26.4.1**.

## ✨ Features

- ✂️ **Shear to hide** — left-click an item frame with shears and the frame turns invisible while it holds an item.
- 🧵 **Leather to restore** — left-click an invisible frame with leather to bring the border back.
- 👁️ **Empty = visible** — an emptied invisible frame reappears so you can still find and interact with it; put an item back and it hides again.
- 🎒 **Survives breaking** — break an invisible frame and it drops as a named, glinting item; place it and it's invisible again.
- 🌟 **Glow frames too** — glow item frames work the same way (the item keeps its fullbright glow).
- 🍯 **Wax to lock** — honeycomb on a frame with an item stops it from being rotated or swapped, and freezes its visibility. Any axe removes the wax.
- 🖱️ **Pick the button** — each interaction (shears, leather, honeycomb, axe) can use left-click, right-click or both.
- ⚙️ **Configurable** — by file, by command, or on a config screen in single-player ([Mod Menu](https://modrinth.com/mod/modmenu) + [YACL](https://modrinth.com/mod/yacl), Minecraft 1.19.4+).
- 🔒 **Permission-aware** — the command needs a permission node (LuckPerms and friends) or operator rights.

## 🕹️ How to use

1. Put an item in an item frame (or glow item frame).
2. **Left-click** the frame with **shears** → it turns invisible.
3. To undo, **left-click** the invisible frame with **leather**.

Take the item out and the frame reappears; add an item and it hides.

**Waxing:** click a frame that holds an item with **honeycomb** to lock it. Click it with **any axe** to unlock it again. Shears and leather do nothing to a waxed frame. The wax is gone when the frame is broken.

## 🔧 Requirements

**Fabric mod**

- [Fabric API](https://modrinth.com/mod/fabric-api)
- [Fabric Language Kotlin](https://modrinth.com/mod/fabric-language-kotlin)

**Plugin** — none. Just drop the jar in `plugins/`. Works on Paper, Purpur and Folia. An optional permission plugin (e.g. LuckPerms) lets you grant the command node to non-operators.

## ⚙️ Configuration

- **Fabric:** `config/SimpleFrames.conf`
- **Plugin:** `plugins/SimpleFrames/config.yml`

| Option | Default | Description |
| --- | --- |-----|
| `doShearsBreak` | `true` | Shears take durability damage / break when used to make a frame invisible. |
| `fixWithLeather` | `true` | Allow restoring with leather, and keeping invisibility when a frame is broken and re-placed. |
| `enableWax` | `true` | The whole wax feature. |
| `waxFullLock` | `false` | `false`: wax only blocks right-clicks. `true`: a waxed frame is also invulnerable. |
| `doAxeBreak` | `true` | Axes take durability damage when removing wax. |
| `doLeatherConsume` | `true` | Leather is used up when restoring a frame. |
| `doHoneycombConsume` | `true` | Honeycomb is used up when waxing. |
| `shearsButton`, `leatherButton` | `LEFT` | Mouse button for the action: `LEFT`, `RIGHT` or `BOTH`. With right-click allowed, sneak + right-click still places the item. |
| `honeycombButton`, `axeButton` | `BOTH` | Same, for waxing and un-waxing. |
| `invisibleFrameName` | `Invisible Item Frame` | Name shown on the dropped invisible-frame item. |
| `invisibleGlowFrameName` | `Invisible Glow Item Frame` | Name shown on the dropped invisible glow-frame item. |

## 💬 Commands & permissions

- `/simpleframes doShearsBreak <true|false>`
- `/simpleframes doLeatherFix <true|false>` (the `fixWithLeather` option)
- `/simpleframes enableWax`, `waxFullLock`, `doAxeBreak`, `doLeatherConsume`, `doHoneycombConsume` `<true|false>`
- `/simpleframes shearsButton`, `leatherButton`, `honeycombButton`, `axeButton` `<LEFT|RIGHT|BOTH>`

Running a subcommand without a value shows the current setting.

The command is guarded by the permission node **`simpleframes.command`**. Grant it via your permission manager (LuckPerms / fabric-permissions-api); with no permission plugin installed it falls back to **operator (level 3)**. For the Fabric mod on Minecraft 26.2+ the node is `simpleframes:command`, asked through Fabric API; on 26.1.x only the operator level counts.

**Plugin only:** each interaction has its own node, allowed for everyone by default: `simpleframes.use.shear`, `simpleframes.use.restore`, `simpleframes.use.wax`, `simpleframes.use.unwax`.
