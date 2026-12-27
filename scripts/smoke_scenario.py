"""What a real player does with item frames; run by smoke_server.py on every version.

The mod (Fabric) and the plugin (Paper) are meant to behave the same, so both run this.
"""

FRAME = "0f3a1c52-7d1e-4b6a-9c55-2f1e6a7b8c9d"
FRAME_INTS = "[I;255466578,2099137386,-1672138978,1786481821]"
AT = "@e[type=item_frame,limit=1,sort=nearest"
SEAMLESS_TAG = "SeamlessFramesInternalScoreboardTeam"


def prepare(folder, platform, version):
    if platform == "fabric":  # a config from a release that had only two options
        (folder / "config").mkdir(exist_ok=True)
        (folder / "config" / "SimpleFrames.conf").write_text("doShearsBreak=false\nfixWithLeather=true\n")


def scenario(ctx):
    if ctx.platform == "fabric":
        config = (ctx.folder / "config" / "SimpleFrames.conf").read_text()
        ctx.check("doShearsBreak=false" in config, "an old config keeps its values")
        ctx.check("axeButton=BOTH" in config, "an old config gains the new options")
    item = '{id:"minecraft:stone",count:1}' if ctx.key >= (1, 20, 5) else '{id:"minecraft:stone",Count:1b}'
    bot = ctx.join("Framer")
    ctx.command("tp Framer 0.5 -60 0.5 0 0")
    ctx.command("fill -1 -60 3 1 -57 3 minecraft:stone")
    bot.track(FRAME)
    ctx.command(f"summon item_frame 0 -59 2 {{Facing:2b,Item:{item},UUID:{FRAME_INTS}}}")
    bot.entity(FRAME)

    def hold(name):
        ctx.command(f"item replace entity Framer weapon.mainhand with minecraft:{name}")

    def frame(nbt):
        return ctx.test(f"entity {AT},nbt={{{nbt}}}]")

    def held(name):
        return ctx.test(f'entity @a[name=Framer,nbt={{SelectedItem:{{id:"minecraft:{name}"}}}}]')

    # Control: an unrelated item must do nothing special. Without the mod a hit with
    # shears knocks the item out just like this one does.
    hold("shears")
    bot.attack(FRAME)
    ctx.eventually(lambda: frame("Invisible:1b"), "shears make the frame invisible")
    ctx.check(frame('Item:{id:"minecraft:stone"}'), "shearing keeps the item in the frame")

    hold("leather")
    bot.attack(FRAME)
    ctx.eventually(lambda: not frame("Invisible:1b"), "leather makes the frame visible again")
    ctx.eventually(lambda: not held("leather"), "leather is consumed")

    # Not waxed yet: a right-click rotates the item.
    hold("stick")
    bot.interact(FRAME)
    ctx.eventually(lambda: not frame("ItemRotation:0b"), "an unwaxed frame rotates")
    ctx.ticks(5)
    ctx.command(f"data merge entity {AT}] {{ItemRotation:0b}}")

    hold("honeycomb")
    bot.interact(FRAME)
    ctx.eventually(lambda: ctx.test(f"entity {AT},tag=waxedframe]") or ctx.platform == "paper",
                   "honeycomb waxes the frame")
    ctx.eventually(lambda: not held("honeycomb"), "honeycomb is consumed")
    ctx.ticks(5)
    hold("stick")
    bot.interact(FRAME)
    ctx.ticks(10)
    ctx.check(frame("ItemRotation:0b"), "a waxed frame does not rotate")
    hold("shears")
    bot.attack(FRAME)
    ctx.ticks(5)
    ctx.check(not frame("Invisible:1b"), "shears do nothing to a waxed frame")

    # The shears hit above knocks the item out of a frame that is not fully locked.
    ctx.command(f"data merge entity {AT}] {{Item:{item},ItemRotation:0b}}")
    hold("honeycomb")
    bot.interact(FRAME)
    ctx.ticks(5)
    hold("iron_axe")
    bot.interact(FRAME)
    ctx.ticks(5)
    ctx.command(f"data merge entity {AT}] {{ItemRotation:0b}}")
    hold("stick")
    bot.interact(FRAME)
    ctx.eventually(lambda: not frame("ItemRotation:0b"), "an axe removes the wax")
    if ctx.platform == "fabric":
        seamless_frames(ctx, bot, item, hold, frame)
    ctx.check(bot.kicked is None, f"the player stayed online ({bot.kicked})")


def seamless_frames(ctx, bot, item, hold, frame):
    """Frames placed by Seamless Frames, which this mod replaces, carry a different tag."""
    def place(uuid, ints):
        ctx.command("kill @e[type=item_frame]")
        ctx.ticks(5)
        bot.track(uuid)
        ctx.command(f"summon item_frame 0 -59 2 {{Facing:2b,Invisible:1b,Item:{item},UUID:{ints},"
                    f'Tags:["{SEAMLESS_TAG}"]}}')
        bot.entity(uuid)

    marker = ('components:{"minecraft:custom_data":{invisibleframe:1b}}' if ctx.key >= (1, 20, 5)
              else "tag:{invisibleframe:1b}")
    dropped = f'{{id:"minecraft:item_frame",{marker}}}'

    place("0f3a1c52-7d1e-4b6a-9c55-2f1e6a7b8c9e", "[I;255466578,2099137386,-1672138978,1786481822]")
    hold("stick")
    bot.attack("0f3a1c52-7d1e-4b6a-9c55-2f1e6a7b8c9e")
    ctx.eventually(lambda: not frame("Invisible:1b"), "an old frame shows up when its item is taken out")
    ctx.ticks(12)
    bot.attack("0f3a1c52-7d1e-4b6a-9c55-2f1e6a7b8c9e")
    ctx.eventually(lambda: ctx.test(f"entity @e[type=item,nbt={{Item:{dropped}}}]")
                   or ctx.test(f"entity @a[nbt={{Inventory:[{dropped}]}}]"),
                   "an old frame drops as an invisible frame")

    place("0f3a1c52-7d1e-4b6a-9c55-2f1e6a7b8c9f", "[I;255466578,2099137386,-1672138978,1786481823]")
    hold("leather")
    bot.attack("0f3a1c52-7d1e-4b6a-9c55-2f1e6a7b8c9f")
    ctx.eventually(lambda: not frame("Invisible:1b"), "leather makes an old frame visible again")
    ctx.check(not ctx.test(f"entity @e[type=item_frame,tag={SEAMLESS_TAG}]"), "leather removes the old tag")
