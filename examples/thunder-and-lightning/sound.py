from scenes import V, T
def build(m):
    m.music('curious', quiet=[(T[6], T[7]), (T[8], 99)])
    m.scene(T[1:-1], level=.5)
    m.bed('rain', 0, T[1], .5); m.bed('rain', T[5], T[7], .5); m.bed('room', T[7], T[-1])
    m.add('thunder', V.at(0, 'thunder'), .9)                    # the boom arrives late, as in life
    m.roll(V.at(1, 'heat'), V.at(1, 'degrees')); m.add('ping_high', V.at(1, 'degrees'), .8)
    m.add('success', V.at(2, 'five'), .7)
    m.add('boom', V.at(3, 'booms'), .9)
    m.add('swipe', V.at(4, 'light'), .5, pan=.3); m.add('ping', V.at(4, 'sound') + 1000 / 343, .6)
    m.repeat('tick', V.at(5, 'count'), V.at(5, 'seconds'), .4, .5); m.add('ping', V.at(5, 'two'))
    m.add('thunder', V.at(6, 'close') + .3, .8)
    m.add('school_bell', V.at(7, 'last'), .3); m.add('chime_up', T[8] + .3)
