from typing import Any, ClassVar
from .internal import Typename, StructType, _as_type, _struct_type


__all__ = ["DataEnum", "Variant"]


class DataEnumDict(dict[str, Any]):
    def __init__(self):
        super().__init__(self)
        self._variants_: dict[str, Variant] = {}
        self["_variants_"] = self._variants_

class DataEnumMeta(type):
    @classmethod
    def __prepare__(meta, cls, bases, **kwds) -> DataEnumDict:
        return DataEnumDict()

    # def __new__(meta, name, bases: tuple[type], namespace: DataEnumDict, **kwargs):
    #     cls = super().__new__(meta, name, bases, namespace)
    #     return cls

    def __init__(cls, _name, _bases, attrs: DataEnumDict, **_kwargs):
        cls._variants_: dict[str, Variant] = {}
        for attr, typ in cls.__annotations__.items():
            if typ is Variant:
                cls._variants_[attr] = Variant()

    # def __instancecheck__(self, instance) -> bool:
    #     return super().__instancecheck__(instance) or isinstance(instance, Variant)

# rust-style enums
class DataEnum(metaclass=DataEnumMeta):
    _variants_: ClassVar[dict[str, "Variant"]]

    # def __init_subclass__(cls, /, **kwargs):
    #     super().__init_subclass__(**kwargs)

    def __init__(self, variant: "Variant", *args: Any, **kwargs: Any):
        if variant not in self.__class__._variants_:
            raise ValueError(f"{str(variant)} is not a registered variant of {type(self)}")
        self._variant_: "Variant" = variant
        self._data_: list[Any] = [*args]
        self._dict_: dict[str, Any] = kwargs

    def __getitem__(self, key: int) -> Any:
        match self._variant_.struct_type:
            case StructType.EMPTY:
                raise ValueError(f"{repr(self._variant_)} has no members")
            case StructType.ANONYMOUS:
                return self._data_[key]
            case StructType.NAMED:
                raise ValueError(f"Named Variant `{repr(self._variant_)}` cannot be indexed")

    def __setitem__(self, key: int, value) -> None:
        match self._variant_.struct_type:
            case StructType.EMPTY:
                raise ValueError(f"{repr(self._variant_)} has no members")
            case StructType.ANONYMOUS:
                self._data_[key] = value
            case StructType.NAMED:
                raise ValueError(f"Named Variant `{repr(self._variant_)}` cannot be indexed")

    def __getattr__(self, name: str) -> Any:
        match self._variant_.struct_type:
            case StructType.EMPTY:
                raise ValueError(f"{repr(self._variant_)} has no members")
            case StructType.ANONYMOUS:
                raise ValueError(f"Anonymous Variant `{repr(self._variant_)}` cannot be accessed by attr")
            case StructType.NAMED:
                return self._dict_[name]

    def __setattr__(self, name: str, value) -> None:
        match self._variant_.struct_type:
            case StructType.EMPTY:
                raise ValueError(f"{repr(self._variant_)} has no members")
            case StructType.ANONYMOUS:
                raise ValueError(f"Anonymous Variant `{repr(self._variant_)}` cannot be accessed by attr")
            case StructType.NAMED:
                if name in self._dict_:
                    self._dict_[name] = value
                else:
                    raise KeyError(f"{repr(self._variant_)}")

class Variant[**Ts]:
    def __init__(self, *anons: Typename, **nameds: Typename):
        self.owner: type[DataEnum]
        self.struct_type: StructType = _struct_type(anons, nameds)
        self.signature: list[type] = list(map(_as_type, [*anons] + list(nameds.values())))
        self.member_dict: dict[str, type] = {}
        for name, typ in nameds.items():
            self.member_dict[name] = _as_type(typ)

    def __call__(self, *args, **kwargs):
        match (self.struct_type, _struct_type(args, kwargs)):
            case (StructType.ANONYMOUS, StructType.NAMED):
                raise ValueError(f"{repr(self)} does not have named members")
            case (StructType.EMPTY, StructType.ANONYMOUS | StructType.NAMED):
                raise ValueError(f"{repr(self)} is an empty variant")
            case (StructType.EMPTY, StructType.EMPTY) if self._signature_check(*args, **kwargs):
                return DataEnum(self)
            case (StructType.NAMED, StructType.NAMED) if self._signature_check(*args, **kwargs):
                return DataEnum(self, **kwargs)
            case (StructType.NAMED, StructType.ANONYMOUS) if self._signature_check(*args, **kwargs):
                return DataEnum(self, **dict(zip(self.member_dict.keys(), args)))
            case (StructType.ANONYMOUS, StructType.ANONYMOUS) if self._signature_check(*args, **kwargs):
                return DataEnum(self, *args)
            case _:
                raise ValueError(f"Invalid argument signature for {repr(self)}")

    # Assumes the call's structure type has been checked!!!
    # does not do typechecking because python does not
    def _signature_check(self, *args, **kwargs) -> bool:
        if self.struct_type is StructType.EMPTY:
            return len(args) == 0 and len(kwargs) == 0
        else:
            return len(args) == len(self.signature)

    def __set_name__(self, owner: type[DataEnum], name: str):
        self.name: str = name
        self.owner: type[DataEnum] = owner
        if issubclass(owner, DataEnum):
            owner._variants_[name] = self
        else:
            raise TypeError("`Variant`s must be in subclasses of `DataEnum`")

    def __eq__(self, other) -> bool:
        if isinstance(other, str):
            return self.name == other
        elif isinstance(other, Variant):
            return self.name == other.name
        else:
            raise TypeError(f"Incompatible types ({type(self)} and {type(other)})")

    def __str__(self) -> str:
        return self.name

    def __repr__(self) -> str:
        # name: str = f"{type(self.owner).__name__}.{self.name}"
        return f"{type(self.owner).__name__}.{self.name}(...)"
