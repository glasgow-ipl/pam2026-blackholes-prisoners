# Elizabeth Boswell <el@0x03c0.com>
# Copyright (C) 2025 Elizabeth Boswell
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

import sys
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from mpl_toolkits.basemap import Basemap
from shapely import centroid
from shapely.geometry import Polygon, Point
from shapely.geometry.polygon import orient
from matplotlib.patches import Polygon as matplotlib_polygon
from matplotlib.collections import PatchCollection

from utils.geography.convex_hull_area import get_convex_hull,convex_hull_area_on_sphere 
df=pd.read_csv(sys.argv[1],keep_default_na=False,na_values=["None","NaN",""], dtype={"prb_id":str, "nsid":object, 'ns_name':object, 'server':object})
fname = sys.argv[2]

def largest_convex_hull_map(df, fname):
    df["coords"] = df.apply(lambda row: str(row["lat_prb"])+str(row["lng_prb"]), axis=1)
    #can only consider servers that are contacted from at least 3 locations
    convex_hull_servers =df.loc[df["server_id"].isin(df.groupby("server_id")["coords"].nunique().reset_index().query("coords>2")["server_id"])]
    hull_areas = convex_hull_servers.groupby("server_id").apply(convex_hull_area_on_sphere).reset_index().rename(columns={0:"area"})

    max_hull_server_id = hull_areas.loc[hull_areas["area"].idxmax()]["server_id"]
    df = df.query(f"server_id=='{max_hull_server_id}'")

    latitudes = df["lat_prb"]
    longitudes = df["lng_prb"]

    projected_points, hull = get_convex_hull(df)
    hull_coords = np.array([[lon, lat] for lat, lon in zip(latitudes, longitudes)])[hull.vertices]

    hull_polygon = orient(Polygon(hull_coords), 1)
    hull_centroid = centroid(hull_polygon)

    plt.clf()
    fig, ax = plt.subplots()
    m = Basemap(projection='robin', lat_0=hull_centroid.y, lon_0=hull_centroid.x, resolution='c', ax=ax)

    m.drawmapboundary(fill_color='lightblue')
    m.drawcoastlines(linewidth=0.5)
    m.fillcontinents(color='lightblue', lake_color='lightblue')
    m.drawcountries(color='#ffffff', linewidth=0.2)
    x_prb, y_prb = m(df["lng_prb"], df["lat_prb"])


    #plot the probes and hull on the map
    x_hull, y_hull = m(x=[x[0] for x in hull_coords] +[hull_coords[0][0]], y=[x[1] for x in hull_coords] + [hull_coords[0][1]])
    plt.scatter(x_prb, y_prb, color='b', s=0.3)
    plt.plot(x_hull, y_hull, color='b', lw=0.3)
    polygon_patch = matplotlib_polygon(np.stack([x_hull, y_hull], axis=1))
    ax.add_collection(PatchCollection([polygon_patch], facecolor='white'))

    plt.savefig(fname, bbox_inches='tight', pad_inches=0)


largest_convex_hull_map(df, fname)
