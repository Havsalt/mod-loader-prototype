from modding_tools import Context, Item, Action, by_name


def cook(ctx: Context) -> None:
    if ...:
        ...


class MoreFoods:
    def load(self, ctx: Context) -> None:
        if "food_types" not in ctx:  # May be loaded first by other mods
            ctx["food_types"] = []
        ctx["food_types"].extend(
            [
                "Cake",
                "Chocolate",
                "Candy",
                "Lemon",
                "Strawberry",
                "Fish",
            ]
        )
        ctx.inventory.append(Item("Lemon"))
        ctx.inventory.append(Item("Strawberry"))
        ctx.inventory.append(Item("Strawberry"))

        ctx.actions.append(Action("Cook", cook))


class BurgerManExpansion:
    def load(self, ctx: Context) -> None:
        if "food_types" not in ctx:  # May be loaded first by other mods
            ctx["food_types"] = []
        ctx["food_types"].extend(
            [
                "Burger",
                "Meat Patty",
            ]
        )
        ctx.inventory.append(Item("Burger"))
        ctx.inventory.append(Item("Burger"))
