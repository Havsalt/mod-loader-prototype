from modding_tools import Context, Room, Item, by_name


class DeeperMysteries:
    def load(self, ctx: Context) -> None:
        ctx.rooms.append(
            Room(
                "Hatch",
                actions=[
                    by_name("Go", ctx.actions),
                ],
            )
        )
        ctx.rooms.append(
            Room(
                "Cellar",
                actions=[
                    by_name("Go", ctx.actions),
                    by_name("Look Around", ctx.actions),
                ],
                inventory=[
                    Item("Gold Watch"),
                ],
            )
        )

    def finalize(self, ctx: Context) -> None:
        by_name("Bedroom", ctx.rooms).next_rooms.extend(
            [
                by_name("Hatch", ctx.rooms),
            ]
        )
        by_name("Hatch", ctx.rooms).next_rooms.extend(
            [
                by_name("Bedroom", ctx.rooms),
                by_name("Cellar", ctx.rooms),
            ]
        )
        by_name("Cellar", ctx.rooms).next_rooms.extend(
            [
                by_name("Hatch", ctx.rooms),
            ]
        )
