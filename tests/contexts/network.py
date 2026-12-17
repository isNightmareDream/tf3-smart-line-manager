import vedro

from library.runtime import TESTS, runtime


@vedro.context
def created_network_with_lines(count=4, colors=1):
    lua = runtime(teal=True)
    lua.globals().line_count = count
    lua.globals().line_colors = colors
    return lua.execute((TESTS / "library/network.lua").read_text())


@vedro.context
def created_network_with_same_named_towns():
    game = created_network_with_lines()
    game.names[10005] = "Port"
    game.names[10006] = "York"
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
def renamed_lines_in_bulk(colors, previous_scans):
    game = created_network_with_lines(count=1000, colors=colors)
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
    game.names[10003] = "Север"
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
    game.names[2] = b'\xd0' + 'ес'.encode()
    game.names[3] = 'Лес'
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
def fetched_name_repairs(game):
    return [dict(cmd) for cmd in game.repairs.values()]
