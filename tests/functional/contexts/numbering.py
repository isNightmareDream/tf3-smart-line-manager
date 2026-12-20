import vedro

from contexts.network import created_network_with_lines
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
    game = created_network_with_lines(count=4, codes=2)
    game.names[1] = 'York · BU01: Center — North'
    game.names[2] = 'York · BU02: Center — North'
    game.names[3] = 'York · BU03: Center — North 2'
    game.rename(1)
    game.routes[2] = None
    game.routes[4].stops[1] = game.stop(10002)
    game.routes[4].stops[2] = game.stop(10003)
    game.advance(250_000)
    return game
