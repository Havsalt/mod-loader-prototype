from __future__ import annotations

import re
from importlib.metadata import entry_points, EntryPoint
from collections import defaultdict, deque

import structlog
from modding_tools import (
    Context,
    Mod,
    ModLoad,
    ModFinalize,
    user_input_select,
)

structlog.configure(
    processors=[
        structlog.processors.add_log_level,
        structlog.dev.ConsoleRenderer(
            exception_formatter=structlog.dev.RichTracebackFormatter(),
        ),
    ],
    logger_factory=structlog.PrintLoggerFactory(),
    wrapper_class=structlog.stdlib.BoundLogger,
    cache_logger_on_first_use=True,
)
log = structlog.get_logger("game")


def resolve_install_order(dependency_tree: dict[str, list[str]]) -> list[str]:
    graph = defaultdict[str, list[str]](list)
    indegree = defaultdict[str, int](int)

    for mod_name, reqs in dependency_tree.items():
        for req in reqs:
            graph[req].append(mod_name)
            indegree[mod_name] += 1
        indegree.setdefault(mod_name, 0)

    queue = deque[str]([n for n in indegree if indegree[n] == 0])
    order = list[str]()

    while queue:
        node = queue.popleft()
        order.append(node)
        for neigh in graph[node]:
            indegree[neigh] -= 1
            if indegree[neigh] == 0:
                queue.append(neigh)

    return order


def get_dependencies(dist: EntryPoint, /) -> list[str]:
    r"""Extract `extras` from `<EntryPoint>`.

    Since the regex in the `stdlib` is **not correct** (splits on `hyphens`),
    I had to rewrite this bit, with the proper regex
    to keep `hyphens` as a part of the extra;
    `r"\w+"` -> `r"[\w-]+"`.
    """
    match = dist.pattern.match(dist.value)
    assert match is not None
    return re.findall(r"[\w-]+", match.group("extras") or "")


class CyclicDependencyError(ValueError): ...


def load_mods(ctx: Context) -> None:
    """Load mods, given a context `ctx`.

    Args:
        ctx (Context): World data, like rooms and actions.

    Raises:
        CyclicDependencyError: Some dependencies rely on each other.
    """
    log.info("Starting mod loading...")

    log.info("Extracting dependencies")
    mods = entry_points(group="game.mods")
    dependency_graph = {mod.name: get_dependencies(mod) for mod in mods}

    log.info("Resolving dependencies")
    mod_order = resolve_install_order(dependency_graph)
    if len(mods) != len(mod_order):
        raise CyclicDependencyError("Unsatisfied requirements")
    longest_mod_name = len(max(mod_order, key=len))
    for mod in mod_order:
        log.info(f"  {mod.ljust(longest_mod_name)} -> {dependency_graph[mod]}")

    log.info("Loading entry points")
    mod_classes = list[type[Mod]]()
    for mod_class in sorted(
        mods,
        key=lambda mod: mod_order.index(mod.name),
    ):
        mod_class = mod_class.load()
        # Check if it *actually* matches the proper mod structure
        if not issubclass(mod_class, Mod):
            log.warning(f"Mod {mod_class.__name__} is not a valid mod")
            continue
        mod_classes.append(mod_class)

    mod_instances = list[Mod]()
    for mod_class in mod_classes:
        log.info(f"  Creating instance{mod_class.__name__}")
        mod_instances.append(mod_class())

    for mod_instance in mod_instances:
        if isinstance(mod_instance, ModLoad):
            log.info(f"Loading content {mod_instance.__class__.__name__}")
            mod_instance.load(ctx)
        else:
            log.warning(f"No loading for {mod_instance.__class__.__name__}")

    for mod_instance in mod_instances:
        if isinstance(mod_instance, ModFinalize):
            log.info(f"Finalizing {mod_instance.__class__.__name__}")
            mod_instance.finalize(ctx)
        else:
            log.warning(f"No finalizing for {mod_instance.__class__.__name__}")
    log.info("Finished loading mods!")


def main() -> None:
    ctx = Context()
    try:
        load_mods(ctx)
    except CyclicDependencyError:
        log.exception("Failed dependency resolution")
        return

    log.info("Starting main loop")
    while True:
        print("\nYou @", ctx.current_room.name)
        user_input_select(ctx.current_room.actions).perform(ctx)


if __name__ == "__main__":
    main()
