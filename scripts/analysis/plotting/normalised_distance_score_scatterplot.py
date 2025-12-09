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
import matplotlib as mpl
import matplotlib.pyplot as plt
as112 = pd.read_csv(sys.argv[1],keep_default_na=False,na_values=["None","NaN",""], dtype={'prb_id':str, 'nsid':object, 'ns_name':object, 'server':object})
root = pd.read_csv(sys.argv[2],keep_default_na=False,na_values=["None","NaN",""], dtype={"prb_id":str})

from utils import make_cdf

fname = sys.argv[3]


def normalised_distance_score_scatterplot(as112, root, fname):
    as112 = as112.query("dataset!='res_arpa' and dataset!='res_net'")
    root_min = root.groupby("prb_id")["distance"].apply(min).reset_index()
    root_max = root.groupby("prb_id")["distance"].apply(max).reset_index()
    as112_dist = as112.groupby("prb_id")["distance"].apply(max).reset_index()
    as112_root_min_max = as112_dist.merge(root_min, on=['prb_id'], suffixes=['_as112', '_root_min'], how='inner').merge(root_max, on=['prb_id'], how='inner').rename(columns={"distance":"distance_root_max"})
    as112_root_min_max = as112_root_min_max.query("distance_root_max!=distance_root_min")
    as112_root_min_max["normalised_score"] = as112_root_min_max.apply(lambda row: (row["distance_as112"] - row["distance_root_min"])/(row["distance_root_max"] - row["distance_root_min"]), axis=1)
    as112_root_min_max = as112_root_min_max.sort_values(by='normalised_score').reset_index().reset_index()
    #to get % of all probes on the x axis
    as112_root_min_max["prb_idx"] = as112_root_min_max["level_0"]*100/(as112_root_min_max["level_0"].max())


    fig, ax = plt.subplots(1,1, figsize=(6.4*0.7, 2*0.7))
    ax.set_yscale('symlog')
    as112_root_min_max.plot.scatter(x='prb_idx', y='normalised_score', ax=ax,s=1)

    nds = "$\overline{D}$"

    ax.axhline(y=1, color='k', dashes=(2,2))
    ax.axhline(y=0, color='k', dashes=(2,2))
    ax.annotate("distance to AS112 < furthest root", (2,2))
    ax.annotate("distance to AS112 > closest root", (2,-1.2))
    ax.set_xlabel(f"% Probes (sorted by {nds})")
    ax.xaxis.set_major_formatter(mpl.ticker.PercentFormatter())
    ax.set_ylabel(nds)
    #plt.tight_layout()
    plt.savefig(fname, bbox_inches='tight', pad_inches=0.04)


normalised_distance_score_scatterplot(as112, root, fname)
