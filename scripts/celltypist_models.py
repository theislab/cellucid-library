"""A CellTypist model read from its published ``.pkl`` as names and numbers, and written as text. Nothing is run.

A pickle names the functions that rebuild what it holds, and Python's ``pickle.load`` calls them, whatever they are.
Here each name a published model is written with leads to a holder that only keeps what it is handed, and any other
name is refused. Only the standard library is used.
"""

from __future__ import annotations

import base64
import io
import json
import math
import pickle
import struct
from dataclasses import dataclass


class Kind:
    """numpy's ``dtype``: the kind of number an array holds (``f4``, ``f8``, ``i8``), or ``O8``, any object."""

    def __init__(self, code: str, *_: object) -> None:
        self.code = code

    def __setstate__(self, state: tuple) -> None:
        if state[1] == ">":
            raise ValueError("The file holds numbers of the other byte order.")


class Array:
    """A numpy array: its shape, its kind, and its bytes, or a list where it holds objects."""

    shape: tuple[int, ...]
    code: str
    held: bytes | list

    def __setstate__(self, state: tuple) -> None:
        _, self.shape, kind, by_columns, self.held = state
        self.code = kind.code
        if by_columns and len(self.shape) > 1:
            raise ValueError("The file holds a matrix column by column.")


class Scalar:
    """One number numpy holds."""

    def __init__(self, kind: Kind, held: bytes) -> None:
        self.kind = kind
        self.held = held


class Estimator:
    """A record of scikit-learn's: the values it holds, by name."""

    values: dict

    def __setstate__(self, state: dict) -> None:
        self.values = state


HOLDERS = {
    ("numpy.core.multiarray", "_reconstruct"): lambda *_: Array(),
    ("numpy.core.multiarray", "scalar"): Scalar,
    ("numpy", "ndarray"): Array,
    ("numpy", "dtype"): Kind,
    ("builtins", "str"): str,
    ("sklearn.linear_model._logistic", "LogisticRegression"): Estimator,
    ("sklearn.preprocessing._data", "StandardScaler"): Estimator,
}


class Reader(pickle.Unpickler):
    def find_class(self, module: str, name: str) -> object:
        if (module, name) not in HOLDERS:
            raise pickle.UnpicklingError(f"The file asks for {module}.{name}, which no CellTypist model does.")
        return HOLDERS[module, name]


@dataclass
class Model:
    """What predicts, and what the model says of itself."""

    description: dict[str, str | int]
    cells: int
    types: list[str]
    genes: list[str]
    # A row a type, a column a gene.
    weights: Array
    intercepts: Array
    means: Array
    scales: Array


NUMBERS = {"f4": ("f32", "f"), "f8": ("f64", "d")}


def names_of(array: Array, what: str) -> list[str]:
    names = array.held
    if not isinstance(names, list) or not all(isinstance(name, str) and name for name in names):
        raise ValueError(f"The model's {what} are no names.")
    if array.shape != (len(set(names)),):
        raise ValueError(f"One of the model's {what} is there twice.")
    return names


def numbers_of(array: Array) -> tuple[float, ...]:
    return struct.unpack(f"<{math.prod(array.shape)}{NUMBERS[array.code][1]}", array.held)


def read_model(content: bytes) -> Model:
    """The model of a published file, checked to be whole."""
    held = Reader(io.BytesIO(content)).load()
    classifier, scaler = held["Model"].values, held["Scaler_"].values
    types, genes = names_of(classifier["classes_"], "types"), names_of(classifier["features"], "genes")
    model = Model(
        held["description"], struct.unpack("<q", scaler["n_samples_seen_"].held)[0], types, genes,
        classifier["coef_"], classifier["intercept_"], scaler["mean_"], scaler["scale_"],
    )
    if not (scaler["with_mean"] and scaler["with_std"]):
        raise ValueError("The model does not scale what it reads as CellTypist does.")
    for array, shape in (
        (model.weights, (len(types), len(genes))), (model.intercepts, (len(types),)), (model.means, (len(genes),)),
        (model.scales, (len(genes),)),
    ):
        if array.shape != shape or not all(map(math.isfinite, numbers_of(array))):
            raise ValueError(f"The model's numbers are not of {len(types)} types and {len(genes)} genes.")
    if min(numbers_of(model.scales)) <= 0:
        raise ValueError("The model has a gene of no scale.")
    return model


def model_text(model: Model) -> bytes:
    """The model as the library writes it (README, "The format"): JSON on one line, its arrays as base64."""

    def packed(array: Array) -> dict[str, str]:
        return {"type": NUMBERS[array.code][0], "base64": base64.b64encode(array.held).decode("ascii")}

    written = {
        "description": model.description,
        "cells": model.cells,
        "types": model.types,
        "genes": model.genes,
        "weights": packed(model.weights),
        "intercepts": packed(model.intercepts),
        "means": packed(model.means),
        "scales": packed(model.scales),
    }
    return (json.dumps(written, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8")
