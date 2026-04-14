import enum
from typing import Any, TypeAlias, TypeVar, TypeAliasType


__all__ = ["Typename", "_as_type", "StructType", "_struct_type"]


Typename: TypeAlias = type | str | TypeVar | TypeAliasType

def _as_type(typ: Typename) -> type:
    if isinstance(typ, str):
        typ = globals()[typ]
        if isinstance(typ, type):
            return typ
        else:
            raise ValueError(f"{typ} is not a type.")
    elif isinstance(typ, type):
        return typ
    else:
        raise TypeError(f"invalid argument type for _as_type: {type(typ)}")

class StructType(enum.Enum):
    EMPTY = enum.auto()
    ANONYMOUS = enum.auto()
    NAMED = enum.auto()

def _struct_type(args: tuple, kwargs: dict) -> StructType:
        match len(args) > 0, len(kwargs) > 0:
            case (False, False):
                return StructType.EMPTY
            case (True, False):
                return StructType.ANONYMOUS
            case (False, True):
                return StructType.EMPTY
            case (True, True) | _:
                raise ValueError("cannot mix anonymous and named values")
