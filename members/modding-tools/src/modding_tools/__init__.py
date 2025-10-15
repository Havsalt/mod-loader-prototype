from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass as _dataclass, field as _field
from typing import (
    Any as _Any,
    Callable as _Callable,
    Iterator,
    Literal as _Literal,
    Self as _Self,
    Protocol as _Protocol,
    runtime_checkable as _runtime_checkable,
    overload as _overload,
)


@_dataclass
class DictInterface(Mapping[str, _Any]):
    def __post_init__(self) -> None:
        self.__extras = dict[str, _Any]()

    def __str__(self) -> str:
        data_field_values = {
            key: getattr(self, key) for key in self.__dataclass_fields__
        }
        return (
            self.__class__.__name__
            + "("
            + ", ".join(
                key + "=" + str(value)
                for key, value in (data_field_values | self.__extras).items()
            )
            + ")"
        )

    def __repr__(self) -> str:
        return self.__str__()

    def __getitem__(self, key: str) -> _Any:
        if key in self.__dataclass_fields__:
            return getattr(self, key)
        return self.__extras.get(key, None)

    def __setitem__(self, key: str, value: _Any):
        if key in self.__dataclass_fields__:
            setattr(self, key, value)
        else:
            self.__extras[key] = value

    def __iter__(self) -> Iterator[str]:
        return iter([*self.__dataclass_fields__, *self.__extras])

    def __contains__(self, key: object) -> bool:
        return key in tuple(self.__iter__())

    def __len__(self) -> int:
        return len(tuple(self.__iter__()))

    def where(self, **fields: _Any) -> _Self:
        for key, value in fields.items():
            self.__extras[key] = value
        return self


@_dataclass
class Room(DictInterface):
    name: str
    actions: list[Action] = _field(default_factory=list)
    next_rooms: list[Room] = _field(default_factory=list)
    inventory: list[Item] = _field(default_factory=list)


@_dataclass
class Action(DictInterface):
    name: str
    perform: _Callable[[Context], None]


@_dataclass
class Item(DictInterface):
    name: str


@_dataclass
class Context(DictInterface):  # The game context, with all state
    inventory: list[Item] = _field(default_factory=list)
    actions: list[Action] = _field(default_factory=list)
    rooms: list[Room] = _field(default_factory=list)

    def __post_init__(self) -> None:
        super().__post_init__()
        self.current_room: Room = Room("THE VOID")


@_runtime_checkable
class Mod(_Protocol):
    def __init__(self) -> None: ...


@_runtime_checkable
class ModLoad(Mod, _Protocol):
    def load(self, ctx: Context) -> None: ...


@_runtime_checkable
class ModFinalize(Mod, _Protocol):
    def finalize(self, ctx: Context) -> None: ...


class HasName(_Protocol):
    name: str


@_overload
def by_name[T: HasName](name: str, elements: list[T]) -> T: ...
@_overload
def by_name[T: HasName](
    name: str, elements: list[T], assert_exists: _Literal[False]
) -> T | None: ...
def by_name(
    name,
    elements,
    assert_exists=True,  # For type checking only
):
    for element in elements:
        if element.name == name:
            return element
    if assert_exists:
        element_names = [element.name for element in elements]
        raise AssertionError(
            f"Could not find element with name '{name}', from {element_names}"
        )
    return None


def user_input_select[T: HasName](
    options: list[T],
    prompt: str = ": ",
    option_prefix: str | None = "- ",
    deny_message: str | None = "You cannot select",
) -> T:
    assert options, "No options provided to select from"
    translations = dict[str, str]()
    for option in options:
        print((option_prefix or "") + option.name)
        translations[option.name.lower()] = option.name
    while (decision := input(prompt).lower()) not in translations:
        if decision != "" and deny_message is not None:
            print(deny_message, decision)
        continue
    name = translations[decision]
    return by_name(name, options)
