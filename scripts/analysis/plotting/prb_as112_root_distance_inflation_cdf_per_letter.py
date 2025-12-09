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
import matplotlib as mpl
from utils import make_cdf
as112 = pd.read_csv(sys.argv[1],keep_default_na=False,na_values=["None","NaN",""], dtype={"prb_id":str, "nsid":object, 'ns_name':object, 'server':object})
root = pd.read_csv(sys.argv[2],keep_default_na=False,na_values=["None","NaN",""])
fname = sys.argv[3]

def prb_as112_root_distance_inflation_cdf_per_letter(as112, root, fname):
    root = root.drop_duplicates(subset=["prb_id", "server_id"])

    root_closest_instances = pd.read_csv("dfs/root_to_closest_instance.csv")
    as112_closest_instances = pd.read_csv("dfs/as112_to_closest_instance.csv")
    root = root.merge(root_closest_instances, on=['prb_id', 'ns_name'], how='inner')
    root["geo_inflation"] = root["distance"] - root["closest_distance"]

    as112 = as112.drop_duplicates(subset=["prb_id", "server_id"])
    as112 = as112.merge(as112_closest_instances, on=['prb_id'], how='inner')
    as112["geo_inflation"] = as112["distance"] - as112["closest_distance"]
    as112["ns_name"] = "AS112"

    both = pd.concat([as112, root])
    both = both.replace({"a.root-servers.net.":"a",
                        "b.root-servers.net.":"b",
                        "c.root-servers.net.":"c",
                        "d.root-servers.net.":"d",
                        "e.root-servers.net.":"e",
                        "f.root-servers.net.":"f",
                        "g.root-servers.net.":"g",
                        "h.root-servers.net.":"h",
                        "i.root-servers.net.":"i",
                        "j.root-servers.net.":"j",
                        "k.root-servers.net.":"k",
                        "l.root-servers.net.":"l",
                        "m.root-servers.net.":"m",
                  })



    fig, ax = plt.subplots(1,1, figsize=(6.4*0.7, 2.2*0.7))

    both.plot.box(by="ns_name", column="geo_inflation", ax=ax, ylabel="Inflation (km)", color='k', xlabel="Deployment")

    plt.title('')


    #fig.tight_layout()
    plt.savefig(fname, bbox_inches='tight', pad_inches=0.04)


prb_as112_root_distance_inflation_cdf_per_letter(as112, root, fname)
