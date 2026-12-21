from d42 import optional, schema

from library.enums.command_type import CommandType
from library.enums.vehicle_type import VehicleType

__all__ = [
    'ClassifyLinesResponseSchema',
    'ColorCommandSchema',
    'CommandsSchema',
    'CommonPaletteSchema',
    'ExpandedPaletteSchema',
    'FleetReadsSchema',
    'GeographyReadsSchema',
    'InitialPaletteSchema',
    'LineColorsSchema',
    'LineIdSchema',
    'LineInfoSchema',
    'LineNameSchema',
    'LineNamesSchema',
    'NameCommandSchema',
    'NetworkStatsSchema',
    'ReplacedPaletteSchema',
    'TownPaletteSchema',
]

LineIdSchema = schema.int.min(1)
LineNameSchema = schema.str.len(1, ...)
LineNamesSchema = schema.list(LineNameSchema).unique()

ColorCommandSchema = schema.dict(
    {
        'type': schema.str(CommandType.COLOR),
        'lineId': LineIdSchema,
        'color': schema.list(schema.float.min(0.0).max(1.0)).len(3),
    }
)

NameCommandSchema = schema.dict(
    {
        'type': schema.str(CommandType.NAME),
        'lineId': LineIdSchema,
        'name': LineNameSchema,
    }
)

CommandsSchema = schema.list(schema.any(ColorCommandSchema, NameCommandSchema))

LineInfoSchema = schema.dict(
    {
        'lineId': LineIdSchema,
        'pax': schema.bool,
        'intercity': schema.bool,
        optional('carrier'): schema.int.min(0),
        optional('town'): schema.int.min(1),
        optional('townName'): schema.str.len(1, ...),
        optional('cargo'): schema.str.len(1, ...),
        'vehicle': schema.any(*[schema.str(vehicle) for vehicle in VehicleType]),
    }
)

ClassifyLinesResponseSchema = schema.list(LineInfoSchema)

NetworkStatsSchema = schema.dict(
    {
        'reads': schema.int.min(0),
        'maps': schema.int.min(0),
        'builds': schema.int.min(0),
        'towns': schema.int.min(0),
        'commands': schema.int.min(0),
    }
)

FleetReadsSchema = schema.dict({'maps': schema.int.min(0), 'lines': schema.int.min(0)})

GeographyReadsSchema = schema.dict(
    {
        'names': schema.int.min(0),
        'positions': schema.int.min(0),
        'centers': schema.int.min(0),
    }
)

TownPaletteSchema = schema.dict({10001: schema.int.min(0), ...: ...})

CommonPaletteSchema = schema.dict({town: schema.int.min(0) for town in range(10001, 10014)})
InitialPaletteSchema = CommonPaletteSchema + schema.dict({10014: schema.int.min(0)})
ReplacedPaletteSchema = CommonPaletteSchema + schema.dict({10015: schema.int.min(0)})
ExpandedPaletteSchema = ReplacedPaletteSchema + schema.dict({10016: schema.int.min(0)})

LineColorsSchema = schema.dict({1: schema.list(schema.int).len(3), 2: schema.list(schema.float).len(3)})
