import vedro

from stand.runtime import STAND, runtime


@vedro.context
def created_network_with_lines(count=4, colors=2, separator_index=None, codes=None):
    lua = runtime(teal=True)
    lua.globals().line_count = count
    lua.globals().line_colors = colors
    lua.globals().slm_sep = separator_index
    lua.globals().slm_codes = codes
    game = lua.execute((STAND / 'network.lua').read_text(encoding='utf-8'))
    game.tick = game.simulationStep
    return game


@vedro.context
def created_line_with_transport(first, last, fleet, separator_index=None, codes=None):
    game = created_network_with_lines(count=1, separator_index=separator_index, codes=codes)
    game.setTransport(first, last, *fleet)
    return game


@vedro.context
def created_freight_line_with_two_cargos():
    game = created_network_with_lines(count=1)
    for i, stop in game.routes[1].stops.items():
        load = stop.stopConfig.load
        load[1], load[2], load[3] = False, i == 1, True
    return game


@vedro.context
def created_network_with_same_named_towns():
    game = created_network_with_lines()
    game.names[10005] = 'Port'
    game.names[10006] = 'York'
    game.routes[1].stops[2] = game.stop(10005)
    return game


@vedro.context
def created_network_with_unassigned_start(loop=False):
    game = created_network_with_lines(count=1)
    game.names[10007] = 'Mine'
    game.names[10006] = 'Leeds'
    game.names[10005] = 'Port'
    stops = game.routes[1].stops
    stops[1] = game.stop(10007)
    stops[3] = game.stop(10005)
    if loop:
        stops[4] = game.stop(10007)
    return game


@vedro.context
def created_network_with_loop():
    return created_network_with_unassigned_start(loop=True)


@vedro.context
def created_network_with_industry_stop():
    game = created_network_with_lines(count=1)
    game.names[10006] = 'Leeds'
    game.routes[1].stops[1] = game.stop(10008)
    return game


@vedro.context
def renamed_lines_in_bulk(colors, previous_scans, count=1000):
    game = created_network_with_lines(count=count, colors=colors)
    game.tick()
    for line in game.ids.values():
        game.names[line] = game.rename(line)
    for _ in range(previous_scans):
        game.tick()
    return game


@vedro.context
def renamed_stop_after_preview(delay):
    game = created_network_with_lines()
    game.rename(1)
    game.names[10003] = 'Harbor'
    game.advance(delay)
    return game


@vedro.context
def previewed_all_but_last_line(count):
    game = created_network_with_lines(count=count)
    ids = list(game.ids.values())
    last_id = ids.pop()
    names = {i: game.rename(i) for i in ids}
    return game, last_id, names


@vedro.context
def discarded_preview_with_damaged_name():
    game = created_network_with_lines()
    name = '\N{CYRILLIC CAPITAL LETTER A}BC'
    encoded = name.encode('utf-8')
    game.names[2] = encoded[:1] + encoded[2:]
    game.names[3] = name
    game.rename(1)
    game.advance(500_000)
    return game


@vedro.context
def redrawn_line_preview(count, interval):
    game = created_network_with_lines(count=1000)
    for _ in range(count):
        game.rename(1)
        game.advance(interval)
    return game


@vedro.context
def fetched_network_stats(game):
    return dict(game.stats())


@vedro.context
def added_line_between_previews():
    game = created_network_with_lines(count=1)
    game.rename(1)
    game.advance(100_000)
    game.addLine(2)
    return game


@vedro.context
def created_network_for_coloring(initial_scan, name, switch_player=False):
    game = created_network_with_lines(count=1)
    if initial_scan:
        game.frame()
        game.addLine(2)
    if switch_player:
        game.switchPlayer()
    game.names[len(game.ids)] = name
    return game


@vedro.context
def fetched_commands(game, *, round_colors=True):
    commands = []
    for index in range(1, len(game.commands) + 1):
        command = dict(game.commands[index])
        if 'color' in command:
            color = command['color']
            command['color'] = [
                round(color[i], 6) if round_colors else color[i] for i in range(1, len(color) + 1)
            ]
        commands.append(command)
    return commands


@vedro.context
def scanned_new_line(name):
    game = created_network_for_coloring(initial_scan=True, name=name)
    game.tick()
    return game, fetched_commands(game), game.lineColors[2]


@vedro.context
def precolored_line_with_the_suggested_name(name, color):
    game = created_network_for_coloring(initial_scan=True, name=name)
    game.setColor(len(game.ids), *color)
    game.tick()
    return game


@vedro.context
def created_network_with_shared_station():
    game = created_network_with_lines(count=1)
    game.names[10006] = 'Leeds'
    game.join(10003, 10005)
    game.constructions[10005] = 20008
    return game


@vedro.context
def created_network_with_nearby_town():
    game = created_network_with_lines(count=1)
    game.names[10006] = 'Leeds'
    game.names[10007] = 'Mine'
    game.routes[1].stops[1] = game.stop(10007)
    game.constructions[10007] = 20007
    return game


@vedro.context
def created_line_with_deleted_town():
    game = created_network_with_nearby_town()
    game.stationTowns[10007] = 99999
    return game


@vedro.context
def created_network_with_numbered_places():
    game = created_network_with_lines(count=1)
    game.names[10006] = 'Leeds'
    for station, name in enumerate(['North', 'North', 'North 2'], start=10009):
        game.names[station] = name
        game.constructions[station] = 20008
    game.routes[1].stops[1] = game.stop(10009)
    game.routes[1].stops[2] = game.stop(10010)
    return game


@vedro.context
def created_network_with_second_passenger_slot():
    game = created_network_with_lines(count=2)
    game.setPassengerId(1)
    for stop in game.routes[2].stops.values():
        stop.stopConfig.load[1], stop.stopConfig.load[2] = False, True
    return game


@vedro.context
def fetched_line_color(game, line_id: int) -> list[float]:
    return [round(channel, 6) for channel in game.lineColors[line_id].values()]


@vedro.context
def fetched_stop_name(game, stop_id: int) -> str:
    return game.names[stop_id]
