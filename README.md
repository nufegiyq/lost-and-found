# The Lost and Found

Five small gremlins for Minecraft servers. When you die, one of them picks up everything you had, finds
you after you respawn and gives it back. They'll do that once every 24 hours for each player. They work
for Java and Bedrock players on the same server.

| | | | | |
|---|---|---|---|---|
| ![The Clerk](cards/clerk.png) | ![The Moss One](cards/moss-one.png) | ![The Barrel](cards/barrel.png) | ![The Gopher](cards/gopher.png) | ![The Pack Rat](cards/pack-rat.png) |

> **Made with AI.** The idea is mine. I chose which characters to keep, agreed the rules and tested them
> in game. Claude Code, an AI, wrote the code, drew the gremlins and their cards, and came up with their
> names and jokes. No image generator was used: every shape and coat is drawn by the code in this
> repository. I didn't knowingly copy any other artist's work or any other mod. I can't help that AI
> models were trained on things real people made, and I get why that bothers some people.

## What happens when you die

1. A gremlin takes your things before they hit the ground. Lava, the void, the Nether and the End are all fine.
2. When you're back, he walks up. Tap him and choose:
   - **Take everything back.** That uses your rescue for the next 24 hours.
   - **Save the favor.** He leaves your things where you died. If that spot is deadly, he warns you first.
3. Not ready to decide? He keeps your things, even if you log out, and asks again later.

Good to know:

- Who turns up is random, but never the same one twice in a row for you.
- If your pockets are full, he gives you what fits and holds the rest.
- He may keep one cheap thing as a tip, such as a single carrot. Never tools, armor, or anything named or enchanted.
- If another player killed you, he stays out of it. Experience drops as usual.
- He has nothing to do on a server where the `keep_inventory` game rule is on.

## Installing

Made for Paper 26.3 and Geyser 2.12.2. Download these from the
[latest release](https://github.com/nufegiyq/lost-and-found/releases/latest) and put them in your server folder:

| File | Goes in |
|---|---|
| `LostAndFound.jar` | `plugins/` |
| `LostAndFoundBedrock.jar` | `plugins/Geyser-Spigot/extensions/` |
| `lostfound.mcpack` | `plugins/Geyser-Spigot/packs/` |

Start the server once. Then, in `plugins/LostAndFound/config.yml`, set `java-pack-url` to the web address of
`lostfound-java.zip` **from the same release**, and type `/gremlin pack`. The plugin checks that the file is
the right one. Without it, Java players see a plain fox, but everything else works.

If you don't have Bedrock players, you only need `LostAndFound.jar`.

## Commands

| Command | Who | What it does |
|---|---|---|
| `/gremlin` | Everyone | Calls the gremlin who has your things, or says when your next rescue is possible |
| `/gremlin show all` | Operators | Brings all five, just to look at. Or name one: `clerk`, `moss`, `barrel`, `gopher`, `packrat` |
| `/gremlin stay`, `/gremlin remove` | Operators | Makes the ones on show stand still, or sends everyone home |
| `/gremlin forgive <player>` | Operators | Lets a player be rescued again right away |
| `/gremlin list` | Operators | Shows whose things are being kept |
| `/gremlin pack` | Operators | Checks the Java download address again |

## What's been tested, and what hasn't

This is version 0.2.0: young, and tried on one small test server. Keep backups.

- **Tested with pretend players:** 74 checks, including stopping the server dead in the middle of a rescue,
  a disk that can't be written to, logging out halfway, full pockets, dying twice, and two players at once.
  No item was lost or doubled.
- **Tested in a real Java game:** rescues, giving things back, and saving the favor.
- **Not tested in a real Bedrock game yet.** Also not tested: more than two players at once.
- **Known limit:** if you save the favor, your things lie on the ground as after any death. If the server
  crashes in the next few minutes, they can be lost.

## Building them yourself

Needs Python 3, Java 25, and a Paper server that has been started once with Geyser installed.

    bash build.sh /path/to/your/paper-server

| Folder or file | What it is |
|---|---|
| `plug/` | The Paper plugin: rescues, keeping things safe, walking, talking |
| `ext/` | A small Geyser extension, so Bedrock players see the gremlins' own bodies |
| `model.py`, `options.py`, `rodents.py` | Draw the gremlins, box by box. A few that weren't picked are still in there |
| `export.py` | Writes the Java and Bedrock packs |
| `nudge.py`, `mat.py` | Keep surfaces from flickering. Only needed if you change a shape |

If you change how they look, your `lostfound-java.zip` will be different, so host your own.

## Lookalikes

If you think one of them looks like someone's work, please open an issue here. I'll credit the artist and
reach out to ask their permission.

## License

Free to use, change and share under the [MIT License](LICENSE), artwork included. Not affiliated with Mojang,
Microsoft, PaperMC or GeyserMC, whose work they run on.
