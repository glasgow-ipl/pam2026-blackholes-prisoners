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
import requests
import json
import os
import sys
site_ixps = pd.read_csv(sys.argv[1], sep='#', keep_default_na=False, na_values=["None", "NaN", ""], dtype={'prb_id':str})
site_ops = pd.read_csv(sys.argv[2], sep='#', keep_default_na=False, na_values=["None", "NaN", ""], dtype={'prb_id':str})
as112_concat = pd.read_csv("dfs/all_as112_concat.csv", keep_default_na=False, na_values=["None", "NaN", ""], dtype={'prb_id':str, 'nsid':object, 'ns_name':object, 'server':object})


website_all = pd.concat([site_ixps, site_ops])
sites_not_found = website_all.loc[~website_all["Operator"].isin(as112_concat["as112_org"])].copy()


with open("datasets/peeringdb_2_dump_2025_09_14.json") as f:
    peering = json.load(f)

ix = pd.concat([pd.DataFrame.from_dict([p]) for p in peering['netixlan']['data']])
as112_ix = ix.query("asn==112")



def check_as112_in_peers(asn):
    asn = int(asn)
    try:
        if os.path.isfile(f"datasets/ripe_stat_as_info/{asn}.json"):
            with open(f"datasets/ripe_stat_as_info/{asn}.json") as f:
                info = json.load(f)
    
        else:
            resp = requests.get(f"https://stat.ripe.net/data/asn-neighbours/data.json?resource=AS{asn}&query_time=1757570400")
            if resp.status_code == 200:
                info = json.loads(resp.content)
                with open(f"datasets/ripe_stat_as_info/{asn}.json", 'w') as f:
                    json.dump(info, f)

            else:
                return None 
        if len(info['data']['neighbours']) > 0:
            for n in info['data']['neighbours']:
                if n['asn'] == 112:
                    return True
        return False

    except Exception as e:
        raise(e)
        return None



#check if it was listed as a peer on RIPE Stat
sites_not_found["ripe_stat_peer_112"] = sites_not_found["Transit_AS"].apply(lambda asn: None if pd.isnull(asn) else check_as112_in_peers(asn))

#check if it's a peer on peeringDB
sites_not_found["peering_db_peer_112"] = sites_not_found.apply(lambda row: True if (as112_ix["name"].str.contains(row["Operator"], regex=False).any() or (not pd.isnull(row["Exchange"]) and as112_ix["name"].str.contains(row["Exchange"]).any())) else False, axis=1)

sites_not_found.to_csv("dfs/on_website_not_found_org.csv", sep='#')
