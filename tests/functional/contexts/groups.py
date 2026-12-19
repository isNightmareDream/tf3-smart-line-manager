import re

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
def created_manager_with_heavy_fleet_on_first_line():
    manager = created_line_manager()
    manager.ui.setVehicles(1, 3)
    manager.ui.setVehicles(2, 0)
    return manager


@vedro.context
def resized_fleet_on_first_line():
    manager = opened_line_manager()
    manager.ui.setVehicles(1, 2)
    return manager


@vedro.context
def selected_york_lines():
    manager = expanded_bus_group()
    manager.ui.selectLine(1)
    manager.ui.selectLine(2)
    return manager


@vedro.context
def expanded_intercity_group():
    manager = created_line_manager()
    manager.click('+  Intercity  (1)  ·  1  veh.')
    return manager


@vedro.context
def hidden_sections_with_one_selected_line():
    manager = created_line_manager()
    manager.press('toggle-vehicles')
    manager.press('toggle-stops')
    manager.ui.selectLine(1)
    return manager


@vedro.context
def hidden_sections_with_cleared_selection():
    manager = hidden_sections_with_one_selected_line()
    manager.rows()
    manager.ui.clearSelection()
    return manager


@vedro.context
def hidden_sections_with_two_selected_lines():
    manager = created_line_manager()
    manager.press('toggle-vehicles')
    manager.press('toggle-stops')
    manager.ui.selectLine(1)
    manager.ui.selectLine(2)
    return manager


@vedro.context
def fetched_select_controls(manager):
    return {
        'buses': manager.has_select_control('−  Buses  (3)'),
        'york': manager.has_select_control('      +  York  (2)'),
        'depots': manager.has_select_control('+  Depots  (1)'),
    }


@vedro.context
def collapsed_group_after_editing_line():
    manager = created_line_manager(mode=GroupingMode.VEHICLE)
    manager.edit_line(line_id=1)
    manager.click('−  Buses  (3)  ·  3  veh.')
    return manager


@vedro.context
def expanded_bus_group():
    manager = created_line_manager()
    manager.click('+  Buses  (3)  ·  3  veh.')
    return manager


@vedro.context
def expanded_bus_routes_in_york():
    manager = expanded_bus_group()
    manager.click('      +  York  (2)  ·  2  veh.')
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
    manager.press('toggle-all')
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
    return list(manager.ui.selectedLineIds().values())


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
    return [re.sub(r'  ·  \d+  veh\.', '', row.lstrip(' +−')) for row in rows if isinstance(row, str)]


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
    manager.click('+  Buses  (2)  ·  2  veh.')
    manager.click('      +  York  (2)  ·  2  veh.')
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
    for line, number in ((1, 10), (2, 2), (5, 1)):
        manager.ui.names[line] = f'\N{CYRILLIC CAPITAL LETTER A} {number}'
    return manager
