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
ripe_concat = pd.read_csv(sys.argv[1],keep_default_na=False,na_values=["None","NaN",""], dtype={'prb_id':str, 'nsid':object, 'ns_name':object, 'server':object}).query("dataset=='arpa' or dataset=='net'")
tr_concat = pd.read_csv(sys.argv[2],keep_default_na=False,na_values=["None","NaN",""], dtype={'prb_id':str})

fname = sys.argv[3]


def get_as_path_len(path):
    p = path.split(" ")
    new_p = [p[0]]
    last_as = p[0]
    missing = 0
    for asn in p[1:]:
        if asn != "*":
            if asn != last_as:
                new_p = new_p + ["*"]*missing
                new_p.append(asn)
                missing = 0
                last_as = asn
            else:
                missing = 0
        else:
            missing += 1
    new_p = new_p + ["*"]*missing
    return len(new_p)


def as_path_length_histogram(ripe_concat, tr_concat, fname):
    fig, ax = plt.subplots(figsize=((6.4*0.6, 3.49*0.6)))
    ripe_tr = ripe_concat.merge(tr_concat.query("success==True"), on=['prb_id', 'af', 'server', 'prb_asn'], how='inner')
    ripe_tr["as_path_len"] = ripe_tr["as_path"].apply(get_as_path_len)
    ripe_tr["as_path_len"].plot.hist(bins=10, xlabel="AS path length", ylabel="Traceroutes", ax=ax)
    plt.tight_layout()
    plt.savefig(fname, bbox_inches='tight', pad_inches=0)


as_path_length_histogram(ripe_concat, tr_concat, fname)
