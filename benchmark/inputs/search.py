"""Replay the initial bulk search on saved band pairs, without running QE."""


def initial(bands):
    """Input and output use ticks of 1/3072 along both reciprocal axes."""
    # In the original search, the y step was twice the x step.
    points = {(i*128, j*256) for i in range(13) for j in range(7)}

    def sites():
        return {max(points, key=lambda k: bands[k][0]),
                min(points, key=lambda k: bands[k][1]),
                min(points, key=lambda k: bands[k][1] - bands[k][0])}

    def patch(centers, radius, step, y_limit):
        # Every patch in these eight cases lies inside the zone after reflection.
        return {(abs(x+i), abs(y+2*j)) for x, y in centers
                for i in range(-radius, radius+1, step)
                for j in range(-y_limit, y_limit+1, step)}

    centers = sites()
    points |= patch(centers, 128, 32, 128) | patch(centers, 64, 16, 64)
    centers = sites() - {(0, 0)}
    for level in [(16, 8, 16), (8, 4, 8), (4, 2, 4), (4, 1, 2)]:
        points |= patch(centers, *level)
    for _ in range(3):
        missing = {k for k in sites() - {(0, 0)} if patch([k], 1, 1, 1) - points}
        if not missing:
            break
        points |= patch(missing, 4, 2, 2) | patch(missing, 2, 1, 2)
    if not points <= bands.keys() or any(patch([k], 1, 1, 1) - points
                                         for k in sites() - {(0, 0)}):
        raise ValueError("Initial search lacks an extremum or a neighboring point")
    return points
