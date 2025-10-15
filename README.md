# Mod Loader

Prototype mod loader, for games that have mod support.

## How to run

`[1]` Clone the repo into a local folder

```bash
git clone https://github.com/havsalt/mod-loader-prototype.git
```

`[2]` Change directory to `game`

```bash
cd members/game
```

`[3]` Use `uv` to run:

```bash
uv run main.py
```

## About

This mod loader takes inspiration from `Rimworld`, which treats the core gameplay as a mod itself, `mods/core`.  Some "rules for the game" are defined in `game/main.py`, like the main loop. In this case, the type of game is a `text adventure`, and common _dataclasses_ (like `Item` and `Room`) are distributed using the package `members/modding-tools`. A single `Context` object is passed around and mutated, whith some known fields. Additional fields can be added by mods, mutated by mods, and operated on by mods. The design pattern used is `data driven`, somewhat like how `Bevy` uses functions to operate on data.

Mods are **auto-detected** through the _plugin system_ using `entry-points`. A `Python` package behaves like a modpack, that can define `1+` mods. Each mod in the modpack is added to the plugin system through an entry in `pyproject.toml`:

```toml
# Package with "src layout" for mod `darker-depths`
[project]
name = "darker-depths"
version = "0.1.0"
description = "New and more dangerous locations"
requires-python = ">=3.13"
dependencies = [
    "rich>=14.0.0"  # The mod itself may use 
]

[build-system]  # Select the build backend to use
requires = ["..."]
build-backend = "..."

# A single python package acts as a modpack, so you can create multiple mods
[project.entry-points."game.mods"]  # Group "game.mods"
# Map the mod name to the mod
hidden-crypts = "darker_dapths:HiddenCrypts"
# When depending on other mods, specify them in the `extras` v
crypt-monsters = "darker_depths:MoreCryptMonsters [core, hidden-crypts]"
```

Dependencies are resolved automatically, and determines **load order** of mods. If cyclic dependencies are detected, `CyclicDependencyError` is raised, and will terminate the game _gracefully_.

When the **current working directory** is set to `members/game`, `uv add <mod name>` can be executed to install mods. They would be installed in the `.venv`, and not under `members/mods` as shown here. They are can be published to `PyPI`, or fetched from a `GitHub repo`.

In this prototype repo, workspace members; `members/mods/core`, `members/mods/mod-a` and `members/mods/mod-b` represent independent packages, that may be published. Package `members/game` is barebone for running the game, and would function as the _actual_ **mod-loader**.

See [mod-a](/members/mods/mod-a/src/mod_a/__init__.py) and [mod-b](/members/mods/mod-b/src/mod_b/__init__.py) for examples on how mods may look like.

## License

MIT
