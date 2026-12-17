from d42 import optional, schema

from library.enums.vehicle_type import VehicleType

__all__ = [
    'LineIdSchema',
    'LineNameSchema',
    'LineNamesSchema',
    'LineInfoSchema',
    'ClassifyLinesResponseSchema',
    'NetworkStatsSchema',
    'RepairSchema',
    'RepairsSchema',
]

LineIdSchema = schema.int.min(1)
LineNameSchema = schema.str.len(1, ...)
LineNamesSchema = schema.list(LineNameSchema).unique()
RepairSchema = schema.dict({
    'id': LineIdSchema,
    'name': LineNameSchema,
})
RepairsSchema = schema.list(RepairSchema)

LineInfoSchema = schema.dict({
    'lineId': LineIdSchema,
    'pax': schema.bool,
    'intercity': schema.bool,
    optional('carrier'): schema.int.min(0),
    optional('town'): schema.int.min(1),
    optional('townName'): schema.str.len(1, ...),
    'vehicle': schema.any(*[schema.str(vehicle) for vehicle in VehicleType]),
})

ClassifyLinesResponseSchema = schema.list(LineInfoSchema)

NetworkStatsSchema = schema.dict({
    'reads': schema.int.min(0),
    'maps': schema.int.min(0),
    'builds': schema.int.min(0),
    'towns': schema.int.min(0),
    'commands': schema.int.min(0),
})
