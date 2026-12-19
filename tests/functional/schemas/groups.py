from d42 import schema

__all__ = ['GroupRowsSchema', 'GroupingOptionsSchema']

# Headers are strings; native line and depot rows retain their entity IDs.
GroupRowsSchema = schema.list(schema.str.len(1, ...) | schema.int.min(1))
GroupingOptionsSchema = schema.list(
    schema.dict(
        {
            'value': schema.int.min(0),
            'label': schema.str.len(1, ...),
        }
    )
)
