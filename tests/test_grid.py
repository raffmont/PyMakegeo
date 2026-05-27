from pymakegeo.grid import GridSpec, Raster, nearest_resample


def test_grid_extent_and_resample():
    src_grid = GridSpec(nx=2, ny=2, dx_m=1, dy_m=1)
    raster = Raster(src_grid, [[1.0, 2.0], [3.0, 4.0]])
    target = GridSpec(nx=3, ny=3, dx_m=0.5, dy_m=0.5)
    out = nearest_resample(raster, target)
    assert out[0][0] == 1.0
    assert out[-1][-1] == 4.0
    assert target.extent() == (0.0, 1.0, 0.0, 1.0)
