import typing
from .dataenum import DataEnum, Variant


class Maybe[M](DataEnum):
    Nothing = Variant()
    Just = Variant(M)

    # def __eq__(self, other) -> bool:


class Either[L, R](DataEnum):
    Left: Variant[L]
    Right: Variant[R]

