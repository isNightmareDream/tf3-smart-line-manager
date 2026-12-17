import vedro

from interfaces.line_manager import LineManagerApi


@vedro.context
def created_line_manager():
    return LineManagerApi()


@vedro.context
def opened_line_manager():
    manager = created_line_manager()
    manager.rows()
    return manager


@vedro.context
def expanded_bus_group():
    manager = created_line_manager()
    manager.click("+  Buses  (3)")
    return manager


@vedro.context
def expanded_bus_routes_in_york():
    manager = expanded_bus_group()
    manager.click("      +  York  (2)")
    return manager
