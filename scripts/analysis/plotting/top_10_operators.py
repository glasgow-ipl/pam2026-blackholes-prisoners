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
from matplotlib import patches as mpatches
from utils.create_basemap import map_setup
df=pd.read_csv(sys.argv[1],keep_default_na=False,na_values=["None","NaN",""], dtype={"prb_id":str, "nsid":object, 'ns_name':object, 'server':object})
site_ixps = pd.read_csv(sys.argv[3], sep='#', keep_default_na=False, na_values=["None", "NaN", ""], dtype={'prb_id':str})
site_ops = pd.read_csv(sys.argv[4], sep='#', keep_default_na=False, na_values=["None", "NaN", ""], dtype={'prb_id':str})

fname = sys.argv[2]


def top_10_operators(df, fname):
    all_website_operators = pd.concat([site_ops["Operator"], site_ixps["Operator"]]).reset_index()

    top_10 = df.groupby("as112_org")["prb_id"].nunique().sort_values(ascending=False).iloc[:10].reset_index()
    top_10["in_operator_listing"] = ~top_10.merge(top_10.loc[top_10["as112_org"].isin(all_website_operators["Operator"])], on='as112_org', how='left')["prb_id_y"].isna()


    fig, ax = plt.subplots(figsize=(6.4*0.4, 4.3*0.4))
    #fig, ax = plt.subplots(figsize=(6.4*0.7, 2.8*0.7))

    plt.rcParams.update({'font.size':8})

    colors = {True:"#785EF0", False:"#DC267F"}
    hatch_patterns = {True:"x", False:"|"}
    top_10[::-1].plot.barh(y="prb_id", x="as112_org", color=[colors[i] for i in top_10["in_operator_listing"]][::-1], ylabel="", xlabel="Number of VPs", ax=ax)

    bars = ax.patches
    hatches = [hatch_patterns[i] for i in top_10["in_operator_listing"][::-1]]
    for bar, hatch in zip(bars, hatches):
        bar.set_edgecolor('black')
        bar.set_hatch(hatch)

    #https://stackoverflow.com/questions/59973931/bar-chart-legend-based-on-coloring-of-bars-by-group-not-value
    handles = [mpatches.Patch(facecolor=colors[i], edgecolor='black', hatch=hatch_patterns[i]) for i in colors]
    labels = ["In Operator Listing" if i else "Not in Operator Listing" for i in colors]
    plt.legend(handles, labels)

    plt.savefig(fname, bbox_inches='tight', pad_inches=0)

top_10_operators(df, fname)


