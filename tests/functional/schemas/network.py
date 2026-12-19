from d42 import optional, schema

from library.enums.command_type import CommandType
from library.enums.vehicle_type import VehicleType

__all__ = [
    'ClassifyLinesResponseSchema',
    'CommandsSchema',
    'LineIdSchema',
    'LineInfoSchema',
    'LineNameSchema',
    'LineNamesSchema',
    'NetworkStatsSchema',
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
