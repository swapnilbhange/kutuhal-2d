from scenes import V, T
def build(m):
    m.music('playful', quiet=[(T[2], 99)]); m.scene(T[1:-1]); m.bed('room', 0, T[2])
    m.add('chai_pour', .1, .35); m.add('ping', V.at(0, 'heat')); m.roll(T[1] + .2, T[1] + 2.2, 26); m.add('success', T[2] + .3)
