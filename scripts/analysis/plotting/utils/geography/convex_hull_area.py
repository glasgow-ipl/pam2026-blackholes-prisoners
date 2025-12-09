# Elizabeth Boswell <el@0x03c0.com>, Xinyan Xian <x.xian.1@research.gla.ac.uk>
# Copyright (C) 2025 Elizabeth Boswell, Xinyan Xian
#
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions are met:
#
# 1. Redistributions of source code must retain the above copyright notice,
#    this list of conditions and the following disclaimer.
#
# 2. Redistributions in binary form must reproduce the above copyright notice,
#    this list of conditions and the following disclaimer in the documentation
#    and/or other materials provided with the distribution.
#
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
# AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
# IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE
# ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE
# LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR
# CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF
# SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS
# INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN
# CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE)
# ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE
# POSSIBILITY OF SUCH DAMAGE.

import pandas as pd
import numpy as np
from scipy.spatial import ConvexHull
from pyproj import Proj, Transformer
from pyproj import Geod
from shapely.geometry import Polygon, Point
from shapely.geometry.polygon import orient
from mpl_toolkits.basemap import Basemap
import matplotlib.pyplot as plt
import spherical_geometry
import spherical_geometry.polygon
import spherical_geometry.vector

from geographiclib.polygonarea import PolygonArea
from geographiclib.geodesic import Geodesic

from pyproj import Geod

def get_convex_hull(df):
    # Extract client latitude and longitude
    latitudes = df["lat_prb"].values
    longitudes = df["lng_prb"].values
    
    # Compute the central reference point (mean latitude and longitude) for projection
    center_lat = np.mean(latitudes)
    center_lon = np.mean(longitudes)

    # Define an Azimuthal Equidistant Projection centered at the mean location
    proj_wgs84 = Proj(proj="latlong", datum="WGS84")
    proj_aeqd = Proj(proj="aeqd", lat_0=center_lat, lon_0=center_lon, datum="WGS84")

    transformer = Transformer.from_proj(proj_wgs84, proj_aeqd)
    # Convert latitude and longitude to projected coordinates (meters)
    projected_points = np.array([transformer.transform(lon, lat) for lat, lon in zip(latitudes, longitudes)])

    # Compute convex hull
    hull = ConvexHull(projected_points)
    return projected_points, hull


def convex_hull_area_on_sphere(df):
    latitudes = df["lat_prb"]
    longitudes = df["lng_prb"]

    coords = np.column_stack((longitudes, latitudes))
    projected_points, hull = get_convex_hull(df)
    hull_coords = coords[hull.vertices]

    internal_vector = None
    for c in coords:
        if c.all() and c not in hull_coords:
            internal_vector = spherical_geometry.vector.lonlat_to_vector(c[0], c[1])
            break

    vector_coords = [spherical_geometry.vector.lonlat_to_vector(c[0], c[1]) for c in hull_coords]
    polygon = spherical_geometry.polygon.SphericalPolygon(vector_coords, internal_vector)
   
    area_steradians = polygon.area()
    #https://gis.stackexchange.com/questions/124853/converting-area-of-a-polygon-from-steradians-to-square-kilometers-using-d3-js
    area_km2 = (area_steradians / (np.pi*4))*510072000
    if not internal_vector:
        earth = 5.1e+8
        if area_km2 > earth/2:
            return earth - area_km2
    return area_km2

def convex_hull_map(df, fname):
    plt.clf()
    latitudes = df["lat_prb"]
    longitudes = df["lng_prb"]
    center_lat = np.mean(latitudes)
    center_lon = np.mean(longitudes)

    #set up aeqd map centered on the mean coord
    m = Basemap(projection='robin', lat_0=center_lat, lon_0=center_lon, resolution='c')

    m.drawmapboundary(fill_color='white')
    m.drawcoastlines(linewidth=0.5)
    m.fillcontinents(color='#c0c0c0', lake_color='#ffffff')
    m.drawcountries(color='#ffffff', linewidth=0.2)
    x_prb, y_prb = m(df["lng_prb"], df["lat_prb"])

    projected_points, hull = get_convex_hull(df)


    #plot the probes and hull on the map
    hull_coords = np.array([[lon, lat] for lat, lon in zip(latitudes, longitudes)])[hull.vertices]


    x_hull, y_hull = m(x=[x[0] for x in hull_coords] +[hull_coords[0][0]], y=[x[1] for x in hull_coords] + [hull_coords[0][1]])
    plt.scatter(x_prb, y_prb, color='b', s=0.3)
    plt.plot(x_hull, y_hull, color='b', lw=0.3)

    plt.savefig(fname, bbox_inches='tight')
