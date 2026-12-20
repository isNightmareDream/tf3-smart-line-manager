import vedro

from contexts.network import created_network_with_lines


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
def created_local_return_line(closed):
    game = created_network_with_lines(count=1)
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
def created_freight_line_from_mine():
    game = created_coal_line(load_at_start=False, load_at_end=False)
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
