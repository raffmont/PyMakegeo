import numpy as np

from pymakegeo.grid import GridSpec, Raster, nearest_resample
from pymakegeo.projection import Projection, project_lonlat


def test_projected_grid_origin():
    grid = GridSpec(nx=2, ny=2, dx_m=1000.0, dy_m=1000.0, origin_x_m=500.0, origin_y_m=600.0)
    assert grid.x(1) == 1500.0
    assert grid.y(1) == 1600.0


def test_nearest_resample():
    src_grid = GridSpec(nx=2, ny=2, dx_m=1.0, dy_m=1.0)
    dst_grid = GridSpec(nx=3, ny=3, dx_m=0.5, dy_m=0.5)
    raster = Raster(src_grid, np.asarray([[1.0, 2.0], [3.0, 4.0]]))
    out = nearest_resample(raster, dst_grid)
    assert out.shape == (3, 3)
    assert out[2, 2] == 4.0


def test_latlon_origin_projection():
    x, y = project_lonlat(15.0, 0.0, Projection(pmap="UTM", iutmzn=33, utmhem="N"))
    assert x > 0
    assert abs(y) < 1e-6


def test_esri_ascii_origin_is_cell_center():
    from pathlib import Path
    from pymakegeo.terrain import read_terrain

    raster = read_terrain(Path("examples/sample_terrain.asc"))
    assert raster.grid.origin_x_m == 500.0
    assert raster.grid.origin_y_m == 500.0
