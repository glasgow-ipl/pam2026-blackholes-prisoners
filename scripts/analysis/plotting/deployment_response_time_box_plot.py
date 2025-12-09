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
as112 = pd.read_csv(sys.argv[1],keep_default_na=False,na_values=["None","NaN",""], dtype={"prb_id":str, "nsid":object, 'ns_name':object, 'server':object})
root = pd.read_csv(sys.argv[2],keep_default_na=False,na_values=["None","NaN",""])
fname = sys.argv[3]

def deployment_response_time_box_plot(as112, root, fname):
    #don't consider resolver response times
    as112 = as112.query("dataset!='res_arpa' and dataset!='res_net'")
    #if a probe queries the same site in the same address family several times, first average over the response times (this only happens with AS112 data)
    #removes outlier probe
    as112 = as112.groupby(["prb_id", "server_id"])["response_time"].mean().drop_duplicates().reset_index()

    fig, ax = plt.subplots(figsize=(6.4*0.5, 3.4*0.5))
    ax.set_yscale('log')
    as112["ns_name"] = "AS\n112"
    root= root.replace({"a.root-servers.net.":"a",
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

    pd.concat([as112, root]).rename(columns={"response_time":"Response Time"}).plot.box(by="ns_name", column="Response Time", ylabel="Resp. time (ms)", ax=ax, color='k')

    plt.title('')
    plt.savefig(fname, bbox_inches='tight', pad_inches=0)


deployment_response_time_box_plot(as112, root, fname)
