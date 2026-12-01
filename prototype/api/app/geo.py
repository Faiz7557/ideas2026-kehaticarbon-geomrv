"""Geometry helpers: EPSG:4326 <-> UTM 49S (EPSG:32749)."""

import json

from pyproj import Transformer
from shapely import wkb
from shapely.geometry import LineString, Polygon, mapping, shape
from shapely.geometry.base import BaseGeometry
from shapely.ops import transform

_TO_UTM = Transformer.from_crs(4326, 32749, always_xy=True).transform
_TO_LL = Transformer.from_crs(32749, 4326, always_xy=True).transform


def to_utm(g: BaseGeometry) -> BaseGeometry:
    return transform(_TO_UTM, g)


def to_ll(g: BaseGeometry) -> BaseGeometry:
    return transform(_TO_LL, g)


def polygon(coords: list) -> Polygon:
    return Polygon(coords)


def line(coords: list | None) -> LineString | None:
    return LineString(coords) if coords and len(coords) >= 2 else None


def geojson(g: BaseGeometry | None) -> dict | None:
    return mapping(g) if g is not None else None


def from_geojson(s: str | dict | None) -> BaseGeometry | None:
    if s is None:
        return None
    return shape(json.loads(s) if isinstance(s, str) else s)


def from_wkb_hex(h: str) -> BaseGeometry:
    return wkb.loads(bytes.fromhex(h))
