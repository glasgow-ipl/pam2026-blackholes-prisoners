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
from utils.create_basemap import map_setup
all_as112 =pd.read_csv(sys.argv[1],keep_default_na=False,na_values=["None","NaN",""], dtype={"prb_id":str, 'nsid':object, 'ns_name':object, 'server':object})
recursive = pd.read_csv(sys.argv[2],keep_default_na=False,na_values=["None","NaN",""], dtype={"prb_id":str, 'nsid':object, 'ns_name':object, 'server':object})

fname = sys.argv[3]


def atlas_as112_server_distribution(all_as112, recursive, fname):
    fig, ax = plt.subplots(figsize=(6.4, 2.5))
    #plt.rcParams.update({'font.size': 4})
    m = map_setup(ax=ax)
    recursive["dataset"] = "atlas_recursive"
    df = pd.concat([all_as112, recursive])
    atlas = df.query("dataset=='net' or dataset=='arpa'")
    res = df.query("dataset=='res_net' or dataset=='res_arpa'")
    both_server_id = atlas.loc[atlas["server_id"].isin(res["server_id"])]["server_id"].drop_duplicates()
    df = df.drop_duplicates(['lat_as112', 'lng_as112'])

    both = df.loc[df["server_id"].isin(both_server_id)]
    atlas = atlas.loc[~atlas["server_id"].isin(both_server_id)]
    res = res.loc[~res["server_id"].isin(both_server_id)]

    x_atlas, y_atlas = m(atlas["lng_as112"], atlas["lat_as112"])
    x_res, y_res = m(res["lng_as112"], res["lat_as112"])
    x_both, y_both = m(both["lng_as112"], both["lat_as112"])
    plt.scatter(x_atlas, y_atlas, c='#785EF0', s=2, marker="o", label='found by RIPE', alpha=0.7)
    plt.scatter(x_res, y_res, c='#DC267F', s=2, marker='1', label='found by resolver', alpha=0.7)
    plt.scatter(x_both, y_both, c='#FE6100', s=2, marker='D', label='found by both', alpha=0.7)
    plt.legend()
    plt.savefig(fname, bbox_inches='tight', pad_inches=0)

atlas_as112_server_distribution(all_as112, recursive, fname)
