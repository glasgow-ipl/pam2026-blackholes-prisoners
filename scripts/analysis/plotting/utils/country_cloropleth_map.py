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

import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
#from utils.create_basemap import map_setup
from mpl_toolkits.basemap import Basemap


from matplotlib.patches import Polygon
from matplotlib.collections import PatchCollection
import matplotlib as mpl

#takes df with (at least) columns "country" and "score" and creates a per-country cloropleth map
def country_cloropleth_map(df, fname, title, colour, min_value=None, max_value=None):
    plt.rcParams.update({'font.size': 13})

    #based on https://ramiro.org/notebook/basemap-choropleth/
    shapefile = "map_data/ne_110m_admin_0_countries"

    values = df['score'] 
    cm = plt.get_cmap(colour)
    num_colors = 11
    scheme = [cm(i / num_colors) for i in range(num_colors)]
    #optional argument makes it possible to specify max and min value for bins (useful if colours represent percentages)
    if max_value == None:
        max_value = values.max()
    if min_value == None:
        min_value = values.min()
    bins = np.linspace(min_value, max_value, num_colors)
    df['bin'] = np.digitize(values, bins) - 1

    fig = plt.figure(figsize=(22*0.5, 4.5*0.5))

    ax = fig.add_subplot(111)
    m = Basemap(projection='robin', lon_0=0, resolution='c')

    m.readshapefile(shapefile, 'units', color='#444444', linewidth=.2)
    for info, shape in zip(m.units_info, m.units):
        #data is from here
        #https://www.naturalearthdata.com/downloads/10m-cultural-vectors/10m-admin-0-countries/
        #for some reason, some countries (e.g. france) have -99 as ISO_A2 and the actual country code in ISO_A2_EH
        #don't know what the difference is
        iso = info['ISO_A2']
        if iso == "-99":
            iso = info['ISO_A2_EH']
        if iso not in df['country'].values:
            color = '#dddddd'
        else:
            color = scheme[df.loc[df["country"] == iso]['bin'].values[0]]

        patches = [Polygon(np.array(shape))]
        pc = PatchCollection(patches)
        pc.set_facecolor(color)
        ax.add_collection(pc)

    ax_legend = fig.add_axes([0.36, 0.09, 0.31, 0.03], zorder=3)
    cmap = mpl.colors.ListedColormap(scheme)
    #this is from the instructions, but doesn't work if the range goes above 100, the below seems to be the current way to do it, based on the documentation
    #cb = mpl.colorbar.ColorbarBase(ax_legend, cmap=cmap, ticks=bins, boundaries=bins, orientation='horizontal')
    cb = plt.colorbar(mpl.cm.ScalarMappable(mpl.colors.Normalize(vmin=min_value, vmax=max_value), cmap=cmap), cax=ax_legend, orientation='horizontal', boundaries=bins)
    cb.set_ticks(ticks=bins, labels=[f"{i:.0f}" for i in bins])
    plt.savefig(fname, bbox_inches='tight', pad_inches=0)

