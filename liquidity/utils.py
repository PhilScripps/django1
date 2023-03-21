def basis_points_to_ratio(bp: int) -> float:
    if bp < 0:
        bp = 0
    return bp / 10000.0
