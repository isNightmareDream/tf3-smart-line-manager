import json

import vedro

from contexts.network import created_network_with_lines, created_network_with_shared_station
from stand.runtime import TESTS


@vedro.context
def created_line_with_district(x, y):
    game = created_network_with_lines(count=1)
    game.names[10002], game.names[10003] = 'Bus Stop 1', 'Bus Stop 2'
    game.position(10002, 0, 0)
    game.position(10003, x, y)
    game.constructions[10002] = game.constructions[10003] = -1
    return game


@vedro.context
def created_line_around_square(clockwise, closed, count=1):
    game = created_network_with_lines(count=count)
    corners = [(0, 0), (0, 800), (800, 800), (800, 0)]
    for i, (x, y) in enumerate(corners, start=1):
        station = 10001 + i
        game.position(station, x, y)
        game.stationTowns[station] = 10001
        game.routes[1].stops[i] = game.stop(station)
    if not clockwise:
        game.routes[1].stops[2], game.routes[1].stops[4] = game.stop(10005), game.stop(10003)
    if closed:
        game.routes[1].stops[5] = game.stop(10002)
    return game


@vedro.context
def created_return_line(origin, destination, closed):
    game = created_network_with_lines(count=1)
    game.names[10001], game.names[10006], game.names[10009] = origin, 'Leeds', destination
    game.stationTowns[10007] = 10009
    for i, station in enumerate([10002, 10005, 10007, 10005], start=1):
        game.routes[1].stops[i] = game.stop(station)
    if closed:
        game.routes[1].stops[5] = game.stop(10002)
    return game


@vedro.context
def created_lines_with_shared_endpoints():
    return created_lines_via_landmarks([('RailStation', 'Port'), ('RailStation', 'Center')])


@vedro.context
def applied_landmark_name():
    game = created_lines_with_shared_endpoints()
    game.tick()
    game.names[2] = 'York · Bus 02: West — East via Center'
    return game


@vedro.context
def created_coal_line(load_at_start, load_at_end, limited=False):
    game = created_network_with_lines(count=1)
    game.names[10002], game.names[10003] = 'Depot', 'Port'
    for i, allowed in enumerate([load_at_start, load_at_end], start=1):
        stop = game.routes[1].stops[i]
        load = stop.stopConfig.load
        load[1], load[2] = limited, allowed
        if limited:
            game.capacity(stop, 0, 1 if i == 1 else 0)
    return game


@vedro.context
def created_local_return_line(closed, assigned):
    game = created_network_with_lines(count=1)
    if not assigned:
        for station in (10002, 10003, 10004):
            game.stationTowns[station] = None
    game.names[10004] = 'Port'
    stops = game.routes[1].stops
    stops[3], stops[4] = game.stop(10004), game.stop(10003)
    if closed:
        stops[5] = game.stop(10002)
    return game


@vedro.context
def created_lines_via_landmarks(routes):
    game = created_network_with_lines(count=len(routes))
    game.names[10002], game.names[10003] = 'West', 'East'
    stations = {}
    for line, labels in enumerate(routes, start=1):
        stops = game.routes[line].stops
        for index, label in enumerate(labels, start=2):
            station = stations.setdefault(label, 11000 + len(stations))
            game.names[station] = label
            game.stationTowns[station] = 10001
            stops[index] = game.stop(station)
        stops[len(labels) + 2] = game.stop(10003)
    return game


@vedro.context
def created_freight_line_with_intermediate_stop():
    game = created_coal_line(load_at_start=True, load_at_end=False)
    stops = game.routes[1].stops
    stops[3] = stops[2]
    stops[2] = game.stop(10004)
    stops[2].stopConfig.load[1] = False
    return game


@vedro.context
def created_freight_line_with_tied_cargos():
    game = created_coal_line(load_at_start=False, load_at_end=True)
    game.routes[1].stops[2].stopConfig.load[3] = True
    return game


@vedro.context
def created_freight_line_from_mine(language='en'):
    game = created_coal_line(load_at_start=False, load_at_end=False)
    strings = json.loads((TESTS.parent / 'strings.json').read_text(encoding='utf-8'))
    game.translations.ind_coal_mine = strings[language]['ind_coal_mine']
    game.constructions[10008] = 20008
    game.names[10006], game.names[10008] = 'Leeds', 'Mine'
    mine = game.stop(10008)
    mine.stopConfig.load[1], mine.stopConfig.load[2] = False, True
    game.routes[1].stops[2] = mine
    return game


@vedro.context
def created_intercity_coal_line():
    game = created_coal_line(load_at_start=False, load_at_end=True)
    game.names[10006] = 'Leeds'
    game.stationTowns[10003] = 10006
    return game


@vedro.context
def created_intercity_loop():
    game = created_line_around_square(clockwise=True, closed=True)
    game.names[10006] = 'Leeds'
    game.stationTowns[10003] = game.stationTowns[10004] = 10006
    return game


@vedro.context
def created_line_along_straight_road(closed):
    game = created_network_with_lines(count=1)
    game.names[10004] = 'Port'
    game.routes[1].stops[3] = game.stop(10004)
    for station in range(10002, 10005):
        game.position(station, (station - 10002) * 500, 0)
    if closed:
        game.routes[1].stops[4] = game.stop(10002)
    return game


@vedro.context
def created_routes_with_shared_hub():
    game = created_network_with_lines(count=2)
    for line, via in enumerate(('Derby', 'Selby'), 1):
        for i, town in enumerate(('York', 'Leeds', 'Leeds', via, 'Hull'), 1):
            station = 11000 + line * 10 + i
            city = 12000 + ['York', 'Leeds', 'Derby', 'Selby', 'Hull'].index(town)
            game.names[city] = town
            game.stationTowns[station] = city
            game.routes[line].stops[i] = game.stop(station)
    return game


@vedro.context
def created_opposite_loops():
    game = created_line_around_square(clockwise=True, closed=True, count=2)
    game.names[10004] = 'Airport'
    for i, station in enumerate((10004, 10003, 10002, 10005, 10004), 1):
        game.routes[2].stops[i] = game.stop(station)
    return game


@vedro.context
def created_shifted_return():
    game = created_network_with_lines(count=1)
    for i, label in enumerate('CDEDCBABC', 1):
        station = 11000 + ord(label)
        game.names[station] = label
        game.stationTowns[station] = 10001
        game.routes[1].stops[i] = game.stop(station)
    return game


@vedro.context
def created_rail_stations(first, last):
    game = created_network_with_lines(count=1)
    game.names[10002], game.names[10003] = first, last
    game.constructions[10002] = game.constructions[10003] = 20009
    game.position(10002, 0, 0)
    game.position(10003, 0, 800)
    return game


@vedro.context
def created_line_between_same_named_stations():
    game = created_line_with_district(800, 0)
    game.names[10002] = game.names[10003] = 'Market'
    return game


@vedro.context
def created_mine_with_missing_data(missing):
    game = created_freight_line_from_mine()
    if missing == 'industry':
        game.industries[30008] = None
    elif missing == 'stock':
        game.stocks[40008] = None
    elif missing == 'station':
        game.terminals[10008] = None
    elif missing == 'terminals':
        game.terminals[10008][2] = game.terminals[10008][1] = None
    return game, game.captureLog()


@vedro.context
def created_numbered_stop_east_of_center(name):
    game = created_line_with_district(800, 0)
    game.names[10003] = name
    return game


@vedro.context
def created_numbered_stop_without_position():
    game = created_network_with_lines(count=1)
    game.constructions[10003] = -1
    game.names[10003] = 'Остановка 12'
    return game


@vedro.context
def classified_shared_station_with_one_town():
    game = created_network_with_shared_station()
    game.stationTowns[10003] = None
    intercity = game.classify()[1].intercity
    return game, intercity


@vedro.context
def failed_station_map_again_after_recovery():
    game = created_network_with_lines(count=1)
    log = game.captureLog()
    restore = game.failStationMap()
    previews = [game.rename(1)]
    game.advance(250_000)
    previews.append(game.rename(1))
    warning_count = len(log)
    restore()
    for _ in range(2):
        game.advance(250_000)
        previews.append(game.rename(1))
    game.failStationMap()
    game.advance(250_000)
    return game, log, previews, warning_count
