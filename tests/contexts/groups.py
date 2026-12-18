import vedro

from interfaces.line_manager import LineManagerApi
from library.enums.grouping_mode import GroupingMode
from library.enums.vehicle_type import VehicleType


@vedro.context
def created_line_manager(mode=None):
    return LineManagerApi(mode)


@vedro.context
def opened_line_manager(mode=None):
    manager = created_line_manager(mode)
    manager.rows()
    return manager


@vedro.context
def created_manager_with_two_depots():
    manager = created_line_manager(mode=GroupingMode.SERVICE)
    manager.ui.addDepot(98)
    return manager


@vedro.context
def collapsed_group_after_editing_line():
    manager = created_line_manager(mode=GroupingMode.VEHICLE)
    manager.edit_line(line_id=1)
    manager.click('−  Buses  (3)')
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


@vedro.context
def switched_to_town_view():
    manager = expanded_bus_routes_in_york()
    manager.choose_grouping(GroupingMode.TOWN)
    return manager


@vedro.context
def switched_to_ungrouped_view():
    manager = created_line_manager(mode=GroupingMode.TOWN)
    manager.choose_grouping(GroupingMode.OFF)
    return manager


@vedro.context
def expanded_all_groups():
    manager = created_line_manager()
    manager.press('Expand all')
    return manager


@vedro.context
def selected_bus_lines(ungrouped=False):
    manager = expanded_bus_routes_in_york()
    manager.ui.selectLine(1)
    manager.ui.selectLine(2)
    if ungrouped:
        manager.choose_grouping(GroupingMode.OFF)
    return manager


@vedro.context
def fetched_selection(manager):
    return [item.entity for item in manager.ui.selected.values()]


@vedro.context
def fetched_grouping_options(manager):
    return [dict(option) for option in manager.ui.observed.options.values()]


@vedro.context
def created_manager_without_settings():
    manager = created_line_manager()
    manager.ui.disableSettings()
    return manager


@vedro.context
def switched_player(return_to_first):
    manager = switched_to_town_view()
    manager.ui.switchPlayer(2)
    if return_to_first:
        manager.choose_grouping(GroupingMode.CARGO)
        manager.ui.switchPlayer(1)
    return manager


@vedro.context
def fetched_group_counts(rows):
    return [row.lstrip(' +−') for row in rows if isinstance(row, str)]


@vedro.context
def fetched_rows_without_counts(rows):
    return [row.split('  (')[0] if isinstance(row, str) else row for row in rows]


@vedro.context
def filtered_line_manager():
    manager = expanded_bus_group()
    manager.rows(hidden=1)
    return manager


@vedro.context
def expanded_buses_with_local_tram():
    manager = created_line_manager()
    manager.ui.lines[5].vehicle = VehicleType.TRAM
    manager.ui.lines[5].town = 10
    manager.ui.lines[5].townName = 'York'
    manager.click('+  Buses  (2)')
    manager.click('      +  York  (2)')
    return manager


@vedro.context
def created_manager_with_air_and_electric_routes():
    manager = created_line_manager(mode=GroupingMode.VEHICLE)
    lines = manager.ui.lines
    lines[2].vehicle = VehicleType.ELECTRIC_BUS
    lines[3].vehicle = VehicleType.TRAM
    lines[3].pax, lines[3].intercity = True, False
    lines[4].vehicle = VehicleType.PLANE
    lines[5].vehicle = VehicleType.HELICOPTER
    lines[4].carrier, lines[5].carrier = 5, 5
    lines[5].intercity = True
    return manager


@vedro.context
def created_numbered_bus_lines():
    manager = created_line_manager()
    manager.ui.lines[5].town = 10
    manager.ui.lines[5].townName = 'York'
    manager.ui.names[1] = 'Автобус 10'
    manager.ui.names[2] = 'Автобус 2'
    manager.ui.names[5] = 'Автобус 1'
    return manager
