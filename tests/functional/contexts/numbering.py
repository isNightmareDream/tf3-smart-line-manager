import vedro

from contexts.network import created_network_with_lines
from interfaces.network import NetworkApi
from library.enums.vehicle_type import VehicleType


@vedro.context
def created_two_town_network():
    game = created_network_with_lines(count=10, codes=2)
    game.names[10006] = 'Leeds'
    game.names[10005], game.names[10007] = 'Port', 'Market'
    game.stationTowns[10007] = 10006
    for line in (3, 4):
        game.routes[line].stops[1] = game.stop(10005)
        game.routes[line].stops[2] = game.stop(10007)
    game.routes[5].stops[2] = game.stop(10005)
    game.routes[6].stops[1] = game.stop(10005)
    game.setLineFleet(2, VehicleType.ELECTRIC_BUS)
    return game


@vedro.context
def created_network_with_vacant_number():
    game = created_network_with_lines(count=3, codes=2)
    game.names[1] = 'York · BU01: Center — North'
    game.names[2] = 'York · BU02: Center — North'
    game.names[3] = 'York · BU03: Center — North 2'
    game.rename(1)
    game.removeLine(2)
    game.addLine(4)
    game.advance(250_000)
    return game


@vedro.context
def removed_first_route_after_preview():
    game = created_network_with_lines(count=3)
    api = NetworkApi(game)
    before = api.preview_names([2, 3])
    game.removeLine(1)
    game.advance(250_000)
    return game, before


@vedro.context
def previewed_in_reverse_order(names):
    game = created_network_with_lines(count=3)
    for i, name in enumerate(names, 1):
        game.names[i] = name
    api = NetworkApi(game)
    preview = api.preview_names([3, 2, 1])
    game.advance(250_000)
    return game, preview


@vedro.context
def previewed_routes_after_destination_change():
    game = created_network_with_lines(count=3)
    calls = game.trackNaming()
    api = NetworkApi(game)
    original = api.preview_names([1, 2, 3])
    initial_calls = calls.total
    game.routes[3].stops[2] = game.stop(10003)
    game.advance(250_000)
    names = api.preview_names([1, 2, 3])
    updated_calls = calls.total
    return game, original, initial_calls, names, updated_calls
