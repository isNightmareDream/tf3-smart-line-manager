import vedro

from contexts.network import created_network_with_lines, renamed_stop_after_preview
from library.enums.vehicle_type import VehicleType


@vedro.context
def redrawn_preview_until_expiry():
    game = renamed_stop_after_preview(delay=100_000)
    names = [game.rename(1)]
    game.advance(149_999)
    names.append(game.rename(1))
    game.advance(1)
    return game, names


@vedro.context
def removed_station_after_locating_stops():
    game = created_network_with_lines(count=2)
    for station in (10002, 10003):
        game.constructions[station] = -1
        game.names[station] = 'Square'
    initial = game.rename(1)
    reads = dict(game.geoReads)
    game.position(10002, 0, 0)
    game.position(10003, 0, 700)
    game.advance(250_000)
    located = game.rename(1)
    game.constructions[10003] = None
    game.names[10003] = 'Garden'
    game.advance(250_000)
    return game, initial, reads, located


@vedro.context
def replaced_stop_after_moving_it():
    game = created_network_with_lines(count=2)
    game.names[10002] = game.names[10003] = 'Square'
    game.position(10002, 0, 0)
    game.position(10003, 0, 700)
    initial = game.rename(1)
    reads = dict(game.geoReads)
    game.names[10001] = 'Leeds'
    game.position(10003, 700, 0)
    game.advance(250_000)
    moved = game.rename(1)
    game.names[10004] = 'Square'
    game.routes[1].stops[2] = game.stop(10004)
    game.position(10004, -700, 0)
    game.advance(250_000)
    return game, initial, reads, moved


@vedro.context
def restored_fleet_map_after_vehicle_change():
    game = created_network_with_lines(count=2)
    log = game.captureLog()
    initial = game.rename(1)
    game.fleetReads.fail = True
    game.setTransport('tram', 'tram', VehicleType.TRAM)
    game.advance(250_000)
    name = game.rename(1)
    fallback_reads = game.fleetReads.lines
    game.fleetReads.fail = False
    game.setTransport('road', 'road', VehicleType.BUS)
    game.advance(250_000)
    return game, log, initial, name, fallback_reads


@vedro.context
def rescanned_network_after_api_recovery(field, value):
    game = created_network_with_lines(count=2)
    game.constructions[10002] = 20002
    game.constructions[10003] = 20003
    log = game.captureLog()
    game.failures[field] = value
    names = [game.fullNames()[1].generatedName for _ in range(2)]
    warnings = list(log.values())
    game.failures[field] = None
    game.palette()
    palette_count = len(log)
    game.fullNames()
    return game, log, names, warnings, palette_count


@vedro.context
def restored_station_for_all_scans():
    game = created_network_with_lines(count=1)
    game.constructions[10004] = 20004
    game.failures.component = 20004
    log = game.captureLog()
    for _ in range(2):
        game.fullNames()
        game.classify()
        game.classifyWithCargo()
    naming_count = len(log)
    game.routes[1].stops[2] = game.stop(10004)
    for _ in range(2):
        game.classify()
        game.classifyWithCargo()
    warning_count = len(log)
    game.failures.component = None
    game.classifyWithCargo()
    game.classify()
    return game, log, naming_count, warning_count
