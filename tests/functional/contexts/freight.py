import vedro

from contexts.naming import created_freight_line_from_mine
from contexts.network import created_network_with_lines


@vedro.context
def created_three_stop_mine_route():
    game = created_freight_line_from_mine()
    stops = game.routes[1].stops
    stops[3] = game.stop(10005)
    stops[3].stopConfig.load[1] = False
    return game


@vedro.context
def created_local_route_with_intermediate_mine(endpoint):
    game = created_three_stop_mine_route()
    game.translations.ind_coal_mine = 'Forest'
    game.names[10002], game.names[10005] = endpoint, 'Depot'
    game.stationTowns[10002], game.stationTowns[10005] = None, None
    return game


@vedro.context
def changed_second_product_to_grain():
    game = created_freight_line_from_mine()
    game.mine.industries[2] = 30009
    game.setProducts(30009, 1)
    initial = game.rename(1)
    game.setProducts(30009, 2)
    game.advance(250_000)
    return game, initial


@vedro.context
def removed_localized_mine_label(station, translation):
    game = created_freight_line_from_mine(language='ru')
    game.names[10008] = station
    initial = game.rename(1)
    game.translations.ind_coal_mine = None
    game.translations.INDUSTRIES_COAL_MINE_NAME = translation
    game.advance(250_000)
    return game, initial


@vedro.context
def switched_loading_station_after_preview():
    game = created_network_with_lines(count=2)
    game.names[10006] = 'Leeds'
    game.names[10008] = 'Terminal'
    game.join(10008, 10009)
    game.translations.ind_coal_mine = 'Coal Mine'
    game.constructions[10008] = 20008
    game.constructions[10009] = 20009
    game.stationTowns[10008] = 10006
    for line in (1, 2):
        stops = game.routes[line].stops
        stops[1].stopConfig.load[1] = False
        stops[2] = game.stop(10008)
        stops[2].stopConfig.load[1] = False
        stops[2].stopConfig.load[2] = True
        stops[2].station, stops[2].terminal = 2 - line, 0
    terminal = game.rename(1)
    mine = game.rename(2)
    game.routes[2].stops[2].station = 1
    game.advance(250_000)
    return game, terminal, mine


@vedro.context
def created_shared_loading_group(station, product, alternatives):
    game = created_freight_line_from_mine()
    game.join(10008, 10009)
    game.constructions[10008] = 20008
    game.constructions[10009] = 20009 if product is None else 20010
    if product is not None:
        game.setProducts(30010, product)
    stop = game.routes[1].stops[2]
    stop.station, stop.terminal = station, -1 if station == -1 else 0
    for station, terminal in alternatives:
        game.addAlternative(stop, station, terminal)
    return game


@vedro.context
def previewed_industry_line(outputs, custom):
    game = created_freight_line_from_mine()
    log = game.captureLog()
    if custom:
        game.mine.fileName = 'custom::/buildings/mine/main'
        game.names[10008] = 'North Terminal'
    if outputs is None:
        game.mine.industries[1] = 30009
    else:
        game.setProducts(30008, *outputs)
    preview = game.rename(1)
    warnings = list(log.values())
    return game, preview, warnings
