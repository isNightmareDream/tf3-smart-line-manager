from d42 import optional, schema

from library.enums.grouping_mode import GroupingMode
from schemas.network import LineIdSchema, LineInfoSchema

__all__ = [
    'FleetSelectionSchema',
    'GroupBuildsSchema',
    'GroupControlsSchema',
    'GroupRowsSchema',
    'GroupingOptionSchema',
    'GroupingOptionsSchema',
    'LineSelectionSchema',
    'NativeListSchema',
    'SnapshotOptionsSchema',
    'VehicleCountsSchema',
    'VehicleTypesSchema',
    'WindowOptionsSchema',
    'WindowWithoutContentSchema',
]

GroupRowsSchema = schema.list(schema.str.len(1, ...) | schema.int.min(1))
GroupingOptionSchema = schema.dict(
    {
        'value': schema.any(*[schema.int(mode) for mode in GroupingMode]),
        'label': schema.str.len(1, ...),
    }
)
GroupingOptionsSchema = schema.list(GroupingOptionSchema)
LineSelectionSchema = schema.list(LineIdSchema)
VehicleTypesSchema = schema.dict(
    {optional(1): LineInfoSchema['vehicle'], optional(2): LineInfoSchema['vehicle'], ...: ...}
)
VehicleCountsSchema = schema.dict(
    {1: schema.int.min(0), 2: schema.int.min(0), optional(3): schema.int.min(0)}
)
GroupControlsSchema = schema.dict({'buses': schema.bool, 'york': schema.bool, 'depots': schema.bool})
FleetSelectionSchema = schema.dict(
    {
        'fleetUpdates': schema.int.min(0),
        'removed': schema.bool | schema.none,
        'fleet': schema.list(schema.int.min(1)),
    }
)
GroupBuildsSchema = schema.dict(
    {
        'componentReads': schema.int.min(0),
        'builds': schema.int.min(0),
        'treeBuilds': schema.int.min(0),
        ...: ...,
    }
)
NativeListSchema = schema.dict(
    {
        'originalRenderer': schema.bool,
        'originalFilter': schema.bool,
        'groupingEnabled': schema.bool,
        ...: ...,
    }
)
SnapshotOptionsSchema = schema.dict({'withNames': schema.bool, 'withCargo': schema.bool, ...: ...})
WindowOptionsSchema = schema.dict(
    {'resizable': schema.bool, 'movable': schema.bool, 'compact': schema.bool, ...: ...}
)
WindowWithoutContentSchema = schema.dict(
    {'id': schema.str.len(1, ...), 'tool': schema.str.len(1, ...), 'compact': schema.bool}
)
