import vedro

from contexts.network import created_network_with_lines, fetched_commands


@vedro.context
def reached_color_check_interval():
    game = created_network_with_lines(count=1)
    game.frame()
    game.names[1] = game.rename(1)
    game.advance(499_999)
    for _ in range(120):
        game.frame()

    before = fetched_commands(game)
    game.advance(1)
    return game, before


@vedro.context
def applied_current_name_after_stale_suggestion():
    game = created_network_with_lines(count=3)
    game.names[10009] = 'Museum'
    game.stationTowns[10009] = 10001
    for station in (10002, 10003, 10009):
        game.constructions[station] = -1
    game.routes[2].stops[2] = game.stop(10009)
    game.routes[2].stops[3] = game.stop(10003)
    calls = game.trackNaming()
    game.tick()
    game.names[1] = game.rename(1)
    old = game.rename(2)
    game.tick()
    initial = fetched_commands(game)
    before = calls.total
    game.routes[1].stops[2] = game.stop(10009)
    game.routes[1].stops[3] = game.stop(10003)
    game.names[2] = old
    game.tick()

    after_stale = fetched_commands(game)
    updated_calls = calls.total
    game.names[2] = 'York · Bus 02: Center — North'
    return game, calls, old, initial, before, after_stale, updated_calls


@vedro.context
def retried_coloring_after_partial_failures():
    game = created_network_with_lines(count=2)
    log = game.captureLog()
    game.tick()
    game.failColor(2)
    for _ in range(2):
        game.setColor(1, 0, 1, 0)
        for line in (1, 2):
            game.names[line] = game.rename(line)
        game.tick()
        game.tick()
        for line in (1, 2):
            game.names[line] = 'Manual'
        game.tick()

    before_recovery = fetched_commands(game)
    warnings = list(log.values())
    game.failColor(None)
    game.names[2] = game.rename(2)
    game.tick()
    return game, log, before_recovery, warnings


@vedro.context
def renamed_nonlocal_lines():
    game = created_network_with_lines(count=2)
    game.names[10005] = 'Port'
    game.names[10006] = 'Leeds'
    for line in (1, 2):
        game.routes[line].stops[2] = game.stop(10005)
    for stop in game.routes[2].stops.values():
        stop.stopConfig.load[1] = False
        stop.stopConfig.load[2] = True
    game.tick()
    for line in (1, 2):
        game.names[line] = game.rename(line)
    return game


@vedro.context
def added_town_after_reordering_and_replacing():
    game = created_network_with_lines(count=1)
    ids = game.townIds
    for i in range(1, 15):
        ids[i] = 10000 + i
        game.townCenter(ids[i], i * i % 17, i % 3)
    initial = dict(game.palette())
    ids[1], ids[7] = ids[7], ids[1]
    repeated = dict(game.palette())
    center_reads = game.geoReads.centers
    ids[14] = 10015
    game.townCenter(10015, 0, 0)
    replaced = dict(game.palette())
    ids[15] = 10016
    game.townCenter(10016, 0, 0)
    return game, initial, repeated, center_reads, replaced


@vedro.context
def added_town_after_position_recovery():
    game = created_network_with_lines(count=1)
    game.townIds[2] = 10006
    game.failures.center = 10001
    log = game.captureLog()
    game.palette()
    game.townIds[3] = 10007
    palette = game.palette()
    warnings = list(log.values())
    game.failures.center = None
    game.palette()
    cached_count = len(log)
    game.townIds[4] = 10008
    return game, log, palette, warnings, cached_count
