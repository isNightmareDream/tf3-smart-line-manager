from d42 import schema

__all__ = ['GroupRowsSchema']

# Headers are strings; native line and depot rows retain their entity IDs.
GroupRowsSchema = schema.list(schema.str.len(1, ...) | schema.int.min(1))
