import vedro

from contexts.network import created_network_with_lines
from interfaces.line_manager import LineManagerApi
from library.enums.grouping_mode import GroupingMode
from library.enums.vehicle_type import VehicleType
from stand.line_manager import LineManagerSession


@vedro.context
def created_line_manager(mode=None, *, network_lines=None):
    return LineManagerSession(mode, network_lines=network_lines)


@vedro.context
def opened_line_manager(mode=None):
    manager = created_line_manager(mode)
    LineManagerApi(manager).rows()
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
    return manager, LineManagerApi(manager).rows(), manager.ui.observed.fleetReads


@vedro.context
def expanded_intercity_group():
    manager = created_line_manager()
    LineManagerApi(manager).click('+  Intercity  (1)  ·  1  veh.')
    return manager


@vedro.context
def hidden_vehicle_section():
    manager = created_line_manager()
    LineManagerApi(manager).press('toggle-vehicles')
    return manager


@vedro.context
def hidden_sections(manager, selected=()):
    LineManagerApi(manager).press('toggle-vehicles')
    LineManagerApi(manager).press('toggle-stops')
    for line_id in selected:
        manager.ui.selectLine(line_id)
    return manager


@vedro.context
def fetched_section_classes(manager):
    return LineManagerApi(manager).applied_classes()


@vedro.context
def fetched_control_labels(manager):
    return LineManagerApi(manager).control_labels()


@vedro.context
def fetched_control_tooltip(manager, control_id):
    return LineManagerApi(manager).control_tooltip(control_id)


@vedro.context
def fetched_fleet_selection(manager):
    observed = manager.ui.observed
    return {
        'fleetUpdates': observed.fleetUpdates,
        'removed': observed.removed,
        'fleet': sorted(observed.fleet.values()),
    }


@vedro.context
def fetched_fleet_reads(game):
    return {'maps': game.fleetReads.maps, 'lines': game.fleetReads.lines}


@vedro.context
def fetched_vehicle_types(groups):
    return {line_id: info.vehicle for line_id, info in groups.info.items()}


@vedro.context
def fetched_vehicle_total(groups):
    return sum(group.vehicles for group in groups.tree.children.values())


@vedro.context
def fetched_log_messages(log):
    return [log[index] for index in range(1, len(log) + 1)]


@vedro.context
def revealed_sections():
    manager = hidden_sections(created_line_manager(), selected=(1,))
    LineManagerApi(manager).rows()
    return manager, LineManagerApi(manager).applied_classes()


@vedro.context
def fetched_entity_ids(rows):
    return [row for row in rows if isinstance(row, int)]


@vedro.context
def collapsed_group_after_editing_line():
    manager = created_line_manager(mode=GroupingMode.VEHICLE)
    line_id = 1
    LineManagerApi(manager).edit_line(line_id=line_id)
    LineManagerApi(manager).click('−  Buses  (3)  ·  3  veh.')
    return manager, line_id


@vedro.context
def expanded_bus_group():
    manager = created_line_manager()
    LineManagerApi(manager).click('+  Buses  (3)  ·  3  veh.')
    return manager


@vedro.context
def expanded_bus_routes_in_york():
    manager = expanded_bus_group()
    LineManagerApi(manager).click('      +  York  (2)  ·  2  veh.')
    return manager


@vedro.context
def switched_to_town_view():
    manager = expanded_bus_routes_in_york()
    LineManagerApi(manager).choose_grouping(GroupingMode.TOWN)
    return manager


@vedro.context
def switched_to_ungrouped_view():
    manager = created_line_manager(mode=GroupingMode.TOWN)
    LineManagerApi(manager).choose_grouping(GroupingMode.OFF)
    return manager


@vedro.context
def expanded_all_groups():
    manager = created_line_manager()
    LineManagerApi(manager).press('toggle-all')
    return manager


@vedro.context
def selected_bus_lines(ungrouped=False, *, expanded=True, selected=(1, 2)):
    manager = expanded_bus_routes_in_york() if expanded else expanded_bus_group()
    for line_id in selected:
        manager.ui.selectLine(line_id)
    if ungrouped:
        LineManagerApi(manager).choose_grouping(GroupingMode.OFF)
    return manager


@vedro.context
def fetched_selection(manager):
    return list(manager.ui.selectedLineIds().values())


@vedro.context
def selected_depot(manager):
    depot_id = 99
    manager.ui.selectDepot(depot_id)
    return depot_id


@vedro.context
def fetched_selected_depots(manager):
    return [depot.entity for depot in manager.ui.selectedDepots().values()]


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
        LineManagerApi(manager).choose_grouping(GroupingMode.CARGO)
        manager.ui.switchPlayer(1)
    return manager


@vedro.context
def expanded_york_with_unequal_fleets():
    manager = created_line_manager()
    manager.ui.setVehicles(1, 3)
    manager.ui.setVehicles(2, 2)
    LineManagerApi(manager).click('+  Buses  (3)  ·  6  veh.')
    LineManagerApi(manager).click('      +  York  (2)  ·  5  veh.')
    return manager


@vedro.context
def filtered_line_manager():
    manager = expanded_bus_group()
    LineManagerApi(manager).rows(hidden=1)
    return manager


@vedro.context
def filtered_expanded_york():
    manager = expanded_bus_routes_in_york()
    LineManagerApi(manager).rows(hidden=1)
    return manager


@vedro.context
def expanded_buses_with_local_tram():
    manager = created_line_manager()
    manager.ui.lines[5].vehicle = VehicleType.TRAM
    manager.ui.lines[5].town = 10
    manager.ui.lines[5].townName = 'York'
    LineManagerApi(manager).click('+  Buses  (2)  ·  2  veh.')
    LineManagerApi(manager).click('      +  York  (2)  ·  2  veh.')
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


@vedro.context
def created_manager_with_mixed_fleet_sizes():
    manager = created_line_manager()
    manager.ui.setVehicles(1, 3)
    manager.ui.setVehicles(3, 2)
    return manager


@vedro.context
def replaced_line_filter():
    manager = created_line_manager()
    LineManagerApi(manager).rows(hidden=1)
    LineManagerApi(manager).rows(hidden=2)
    return manager


@vedro.context
def expanded_filtered_groups_without_depots():
    manager = created_line_manager()
    filtered = LineManagerApi(manager).rows(hidden=99)
    LineManagerApi(manager).press('toggle-all')
    return manager, filtered


@vedro.context
def failed_vehicle_lookup():
    manager = expanded_bus_group()
    manager.ui.failVehicleRead(2)
    return manager


@vedro.context
def reopened_manager_with_previous_callback():
    manager = opened_line_manager()
    previous_click = manager.ui.controlClick('toggle-vehicles')
    LineManagerApi(manager).reopen()
    return manager, previous_click


@vedro.context
def opened_window_without_content():
    manager = created_line_manager()
    log = manager.ui.captureLog()
    params = manager.lua.table(id='menu.management', tool='management', compact=True)
    LineManagerApi(manager).render_window(params)
    return manager, log, params


@vedro.context
def omitted_manager_field(field):
    manager = created_line_manager()
    log = manager.ui.captureLog()
    initial = LineManagerApi(manager).rows()
    manager.ui.render(None, field)
    manager.ui.render(None, field)
    return manager, initial, log, len(log)


@vedro.context
def changed_network(change):
    manager = expanded_all_groups()
    ui = manager.ui
    if change == 'rename':
        ui.names[1], ui.names[2] = 'Bus 10', 'Bus 2'
    elif change == 'add depot':
        ui.addDepot(98)
    elif change == 'replace depot':
        ui.replaceRow(6, 98)
    else:
        ui.observed.deleted = 1
    return manager


@vedro.context
def deleted_line_in_collapsed_group():
    manager = opened_line_manager()
    manager.ui.observed.deleted = 1
    return manager


@vedro.context
def selected_line_in_collapsed_group():
    manager = opened_line_manager()
    reads = manager.ui.observed.componentReads
    manager.ui.selectLine(1)
    return manager, reads, LineManagerApi(manager).rows()


@vedro.context
def failed_classification():
    manager = created_line_manager()
    manager.ui.failBuild()
    return manager


@vedro.context
def restored_classification():
    manager = failed_classification()
    LineManagerApi(manager).rows(hidden=1)
    manager.ui.observed.failBuild = False
    return manager


@vedro.context
def restored_grouping_without_counts():
    manager = created_line_manager()
    log = manager.ui.captureLog()
    state = manager.ui.observed
    state.failMap = True
    LineManagerApi(manager).rows()
    LineManagerApi(manager).refresh()
    state.failBuild = True
    LineManagerApi(manager).refresh()
    LineManagerApi(manager).rows()
    state.failBuild = False
    return manager, log


@vedro.context
def restored_fleet_counts():
    manager, log = restored_grouping_without_counts()
    LineManagerApi(manager).rows()
    manager.ui.observed.failMap = False
    LineManagerApi(manager).refresh()
    return manager, log


@vedro.context
def created_manager_with_trams():
    manager = created_line_manager(network_lines=2)
    manager.ui.network.setLineFleet(2, VehicleType.TRAM, VehicleType.TRAM)
    return manager


@vedro.context
def created_network_with_trams(*, partial=False):
    game = created_network_with_lines(count=3 if partial else 2)
    game.setLineFleet(2, VehicleType.TRAM, VehicleType.TRAM)
    if partial:
        game.setLineFleet(3)
        game.fleetReads.missing = 2
    return game


@vedro.context
def failed_fleet_map(mode):
    game = created_network_with_trams()
    game.buildGroups(mode)
    game.captureLog()
    game.fleetReads.fail = True
    game.setLineFleet(2, VehicleType.BUS)
    return game


@vedro.context
def failed_missing_fleet_read(mode):
    game = created_network_with_trams(partial=True)
    game.buildGroups(mode)
    log = game.captureLog()
    game.fleetReads.failedLine = 2
    return game, log
