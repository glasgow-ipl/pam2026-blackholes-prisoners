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

import pandas as pd

ds1_to_concat = pd.read_csv("dfs/ds1_hostname_arpa_concat.csv", keep_default_na=False, na_values=["None", "NaN", ""])
net_to_concat = pd.read_csv("dfs/hostname_net_concat.csv", keep_default_na=False, na_values=["None", "NaN", ""])
res_arpa_to_concat = pd.read_csv("dfs/open_resolver_scan_anonymised_arpa.csv", keep_default_na=False, na_values=["None", "NaN", ""])
res_net_to_concat = pd.read_csv("dfs/open_resolver_scan_anonymised_net.csv", keep_default_na=False, na_values=["None", "NaN", ""])


res_arpa_to_concat = res_arpa_to_concat.drop(['qid', 'resolver_prefix', 'anycast'], axis=1)
res_net_to_concat = res_net_to_concat.drop(['qid', 'resolver_prefix', 'anycast'], axis=1)

#calling resolvers "probes" here, this makes handling easier since all my code is in terms of prb_ids
res_arpa_to_concat = res_arpa_to_concat.rename({'lat_res':'lat_prb', 'lng_res':'lng_prb', 'res_country':'prb_country', 'resolver_id':'prb_id', 'res_asn':'prb_asn'}, axis=1)
res_net_to_concat = res_net_to_concat.rename({'lat_res':'lat_prb', 'lng_res':'lng_prb', 'res_country':'prb_country', 'resolver_id':'prb_id', 'res_asn':'prb_asn'}, axis=1)
res_arpa_to_concat["af"] = 4
res_net_to_concat["af"] = 4
ds1_to_concat["dataset"] = "arpa"
net_to_concat["dataset"] = "net"
res_arpa_to_concat["dataset"] = "res_arpa"
res_net_to_concat["dataset"] = "res_net"
as112_concat = pd.concat([net_to_concat, ds1_to_concat, res_arpa_to_concat, res_net_to_concat])
as112_concat.to_csv("dfs/all_as112_concat.csv", index=False)

