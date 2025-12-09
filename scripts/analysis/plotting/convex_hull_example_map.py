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
from utils.geography.convex_hull_area import convex_hull_map, get_convex_hull
from utils.create_basemap import map_setup
from mpl_toolkits.basemap import Basemap
import numpy as np
import matplotlib.gridspec as gridspec

df=pd.read_csv(sys.argv[1],keep_default_na=False,na_values=["None","NaN",""], dtype={'prb_id':str, 'nsid':object, 'ns_name':object, 'server':object})
fname = sys.argv[2]

def convex_hull_example_map(df, fname):
    ex = df.query("server_id=='611eff56106817bf7894e1f5446c50d8'").drop_duplicates(subset=['lat_prb', 'lng_prb'])

    fig, ax = plt.subplots(1, 3, figsize=(6.4*0.6, 3.8*0.6))
    ax1 = ax[0]
    ax2 = ax[1]
    ax3 = ax[2]


    #robinson projection ("normal map")
    robin = Basemap(projection='robin', lon_0=0, resolution='c', ax=ax1)
    robin.drawmapboundary(fill_color='white')
    robin.drawcoastlines(linewidth=0.5)
    robin.fillcontinents(color='#c0c0c0', lake_color='#ffffff')
    robin.drawcountries(color='#ffffff', linewidth=0.2)
    x_prb, y_prb = robin(ex["lng_prb"], ex["lat_prb"])
    ax1.scatter(x_prb, y_prb, c='navy', s=5)
    ax1.set_title("1) Get client coordinates", fontsize='small', fontweight='light')


    #convex hull aeqd map
    latitudes = ex["lat_prb"]
    longitudes = ex["lng_prb"]
    coords = np.column_stack((longitudes, latitudes))
    center_lat = np.mean(latitudes)
    center_lon = np.mean(longitudes)
    aeqd = Basemap(projection='aeqd', lat_0=center_lat, lon_0=center_lon, resolution='c', ax=ax2)
    aeqd.drawmapboundary(fill_color='white')
    aeqd.drawcoastlines(linewidth=0.5)
    aeqd.fillcontinents(color='#c0c0c0', lake_color='#ffffff')
    aeqd.drawcountries(color='#ffffff', linewidth=0.2)
    projected_points, hull = get_convex_hull(ex)
    hull_coords = coords[hull.vertices]
    x_prb, y_prb = aeqd(ex["lng_prb"], ex["lat_prb"])
    x_hull, y_hull = aeqd(x=[x[0] for x in hull_coords] +[hull_coords[0][0]], y=[x[1] for x in hull_coords] + [hull_coords[0][1]])
    ax2.scatter(x_prb, y_prb, color='navy', s=5)
    ax2.plot(x_hull, y_hull, color='navy', lw=1)
    ax2.set_title("2) Project onto AEQD,\ncalculate convex hull", fontsize='small', fontweight='light')


    #Geostationary Projection ("on the globe")
    geostationary = Basemap(projection='nsper',lat_0=center_lat,lon_0=center_lon,resolution='c', satellite_height=300000000, ax=ax3)
    geostationary.drawcoastlines(linewidth=0.5)
    geostationary.fillcontinents(color='#c0c0c0',lake_color='#ffffff')
    geostationary.drawcountries(color='#ffffff', linewidth=0.2)
    x_hull, y_hull = geostationary(x=[x[0] for x in hull_coords] +[hull_coords[0][0]], y=[x[1] for x in hull_coords] + [hull_coords[0][1]])
    x_prb, y_prb = geostationary(ex["lng_prb"], ex["lat_prb"])
    ax3.scatter(x_prb, y_prb, color='navy', s=5)
    
    for i in range(len(hull_coords)-1):
        try:
            geostationary.drawgreatcircle(hull_coords[i,0],hull_coords[i,1], hull_coords[i+1,0],hull_coords[i+1,1], lw=1, c='navy')
        except:
            print(f"{hull_coords[i,0]},{hull_coords[i,1]}, {hull_coords[i+1,0]},{hull_coords[i+1,1]}")

    geostationary.drawgreatcircle(hull_coords[-1,0],hull_coords[-1,1], hull_coords[0,0],hull_coords[0,1], lw=1, c='navy')
    ax3.set_title("3) Calculate convex\n hull area on globe", fontsize='small', fontweight='light')
    plt.tight_layout()
    plt.subplots_adjust(wspace=0.3)
    plt.savefig(fname, bbox_inches='tight', pad_inches=0)

convex_hull_example_map(df, fname)
