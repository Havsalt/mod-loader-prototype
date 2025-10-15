from modding_tools import (
    Context,
    Room,
    Action,
    Item,
    by_name,
    user_input_select,
)

def go(ctx: Context) -> None:
    print("Where do you wanna go?")
    room = user_input_select(ctx.current_room.next_rooms)
    print("You walked into", room.name)
    ctx.current_room = room


def inspect_content(
    _: Context,
    inventory: list[Item],
    option_prefix: str | None = "- ",
    empty_message: str | None = None,
    action_description: str | None = None,
) -> None:
    if not inventory:
        if empty_message is not None:
            print(empty_message)
        return
    print(action_description)
    for item in inventory:
        print((option_prefix or "") + item.name)


def look_around(ctx: Context) -> None:
    inspect_content(
        ctx,
        ctx.current_room.inventory,
        empty_message="There is nothing here...",
        action_description="You look around and see",
    )


def check_pocket(ctx: Context) -> None:
    inspect_content(
        ctx,
        ctx.inventory,
        empty_message="You have nothing in your pocket...",
        action_description="In your pocket, you have:",
    )


def take(
    ctx: Context,
    constraints: list[str] | None = None,
    kind: str | None = None,
) -> None:
    if constraints is None:
        filtered_inventory = ctx.current_room.inventory
    else:
        filtered_inventory = [
            item for item in ctx.current_room.inventory if item.name in constraints
        ]
    if not filtered_inventory:
        if kind:
            print("There is no", kind, "to take @", ctx.current_room.name)
        return
    if kind:
        print("Which", kind, "will you take?")
    item = user_input_select(filtered_inventory)
    ctx.current_room.inventory.remove(item)
    print("Fetched", item.name)
    ctx.inventory.append(item)


def take_food(ctx: Context) -> None:
    take(ctx, constraints=ctx["food_types"], kind="food")


def consume(
    ctx: Context,
    constraints: list[str] | None = None,
    kind: str | None = None,
) -> None:
    if constraints is None:
        filtered_inventory = ctx.inventory
    else:
        filtered_inventory = [
            item for item in ctx.inventory if item.name in constraints
        ]
    if not filtered_inventory:
        if kind:
            print("Seems to be no", kind, "here...")
        return
    if kind:
        print("Which", kind, "will you take?")
    item = user_input_select(filtered_inventory)
    print("Consumed", item.name)
    ctx.inventory.remove(by_name(item.name, ctx.inventory))


def eat(ctx: Context) -> None:
    return consume(ctx, ctx["food_types"], kind="food")


def polish_floor(ctx: Context) -> None:
    print(ctx.current_room.name, "is shining!")
    ctx.current_room["polished"] = True
    ctx.current_room.actions.remove(by_name("Polish Floor", ctx.actions))


class Core:
    def load(self, ctx: Context) -> None:
        # Actions
        ctx.actions.append(Action("Go", go))
        ctx.actions.append(Action("Eat", eat))
        ctx.actions.append(Action("Look Around", look_around))
        ctx.actions.append(Action("Polish Floor", polish_floor))
        ctx.actions.append(Action("Take", take))
        ctx.actions.append(Action("Take Food", take_food))
        # New rooms
        ctx.rooms.append(
            Room(
                "Hallway",
                actions=[
                    by_name("Go", ctx.actions),
                    by_name("Polish Floor", ctx.actions),
                ],
            ).where(polished=False)
        )
        ctx.rooms.append(
            Room(
                "Fridge",
                actions=[
                    by_name("Take Food", ctx.actions),
                    by_name("Polish Floor", ctx.actions),
                ],
            ).where(polished=False)
        )
        ctx.rooms.append(
            Room(
                "Bedroom",
                actions=[
                    by_name("Go", ctx.actions),
                    by_name("Look Around", ctx.actions),
                    by_name("Eat", ctx.actions),
                ],
                next_rooms=[
                    by_name("Hallway", ctx.rooms),
                ],
            )
        )
        ctx.rooms.append(
            Room(
                "Kitchen",
                actions=[
                    by_name("Go", ctx.actions),
                    by_name("Look Around", ctx.actions),
                    by_name("Take Food", ctx.actions),
                    by_name("Eat", ctx.actions),
                ],
                next_rooms=[
                    by_name("Hallway", ctx.rooms),
                ],
                inventory=[
                    Item("Milk"),
                    Item("Banana"),
                    Item("Kitchen Knife"),
                ],
            )
        )
        ctx.rooms.append(
            Room(
                "Door",
                actions=[
                    by_name("Go", ctx.actions),
                    by_name("Look Around", ctx.actions),
                ],
                next_rooms=[
                    by_name("Hallway", ctx.rooms),
                ],
            )
        )
        # Back-connect rooms
        by_name("Hallway", ctx.rooms).next_rooms.extend(
            [
                by_name("Bedroom", ctx.rooms),
                by_name("Kitchen", ctx.rooms),
                by_name("Door", ctx.rooms),
            ]
        )
        # Bedroom as starting room
        ctx.current_room = by_name("Bedroom", ctx.rooms)
        # Additional info
        if "food_types" not in ctx:  # May be loaded first by mods
            ctx["food_types"] = []
        ctx["food_types"].extend(
            [
                "Apple",
                "Bread",
                "Milk",
                "Banana",
            ]
        )
        # Add stuff to inventory
        ctx.inventory.append(Item("Apple"))
