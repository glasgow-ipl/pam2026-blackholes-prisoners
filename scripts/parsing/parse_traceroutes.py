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
import dns.message
import base64
import ipaddress
import json
import util_parse_dns
import os
import extract_hostname_arpa_loc
from sys import argv
import hashlib
from geopy import distance
import requests
from ripe.atlas.cousteau import Probe




dfs = []



ip_to_name = {
        "192.175.48.6": "blackhole-1.iana.org",
        "2620:4f:8000::6": "blackhole-1.iana.org",

        "192.175.48.42": "blackhole-2.iana.org",
        "2620:4f:8000::42": "blackhole-2.iana.org",

        "192.31.196.1": "blackhole.as112.arpa", 
        "2001:4:112::1": "blackhole.as112.arpa",

        "192.175.48.1": "prisoner.iana.org",
        "2620:4f:8000::1":"prisoner.iana.org"
        }






def get_prb_asn(prb_id, af):
    prb_to_asn = pd.read_csv("datasets/prb_to_asn.csv")
    res = prb_to_asn.query(f"prb_id=={prb_id} and af=={af}")
    if len(res) != 0:
        return res["asn"].values[0]
    return None



#from msci
def get_asn_from_addr(addr):
    global prefix_to_asn, not_found
    skip_pref = ["64:ff9b", "*", "::", "100::", "fc", "fe80", "fd", "192.168.", "10.", "172.16."]
    for pref in skip_pref:
        if addr.startswith(pref):
            return "*" 

    if addr in not_found.values:
        #print(f"{addr} not found (cached)")
        return "*"
        

    af = 6 if ":" in addr else 4

    for prefix, asn, af, net in prefix_to_asn.query(f"af=={af}").values:
        if ipaddress.ip_address(addr) in net:
            #print(f"{addr} found in {net}")
            return asn

    try:
        resp = requests.get(f"https://stat.ripe.net/data/network-info/data.json?resource={addr}")
        if resp.status_code == 200:
            info = json.loads(resp.content)
            if len(info['data']['asns']) > 0:

                #just picking the first asn?
                asn = info['data']['asns'][0]
                prefix = info['data']['prefix']
                new_row = pd.DataFrame([[prefix, asn, ipaddress.ip_network(prefix), af]], columns=['prefix', 'asn', 'net', 'af'])
                prefix_to_asn = pd.concat([prefix_to_asn, new_row])
                prefix_to_asn[["prefix", "asn", "af"]].to_csv(net_to_asn, index=False)
                #print(f"\033[93mapi: {addr} found in {prefix}\033[0m")
                return asn
            else:
                #print(f"\033[93m{addr} not found (new)\033[0m")
                not_found = pd.concat([not_found, pd.DataFrame([[addr]], columns=['ip'])], ignore_index=True)
                with open(not_found_ips, 'a') as f:
                    f.write(f"{addr}\n")
                return "*" 
    except Exception as e:
        #print(e)
        raise(e)
        return None

    

def get_last_shared_hop(traces):
    max_len = traces.apply(len).min()
    for i in range(max_len):
        hops = [traces.iloc[0][i], traces.iloc[1][i], traces.iloc[2][i], traces.iloc[3][i]]
        #if all hops are "***" they are taken to be the same one
        if len(set(hops)) != 1:
            last_shared_addr = traces.iloc[0][i-1] if i > 0 else None
            last_shared_idx = i
            return [last_shared_idx, last_shared_addr]
    return [max_len, traces.iloc[0][max_len-1]]

def get_last_shared_as(traces):
    max_len = traces.apply(len).min()
    for i in range(max_len):
        #all hops/ases at position 1
        hops = [traces.iloc[0][i], traces.iloc[1][i], traces.iloc[2][i], traces.iloc[3][i]]
        #if all ASes are "*" they are taken to be the same one
        if len(set(hops)) != 1:
            last_shared_as = traces.iloc[0][i-1] if i > 0 else None
            last_shared_idx = i
                
            #if the last shared AS = '*' work backwards to get to the last real shared AS
            #maybe do the same for the traceroutes above
            sub = 1
            while last_shared_as == '*':
                last_shared_as = traces.iloc[0][i-1-sub] if i-sub > 0 else None
                last_shared_idx = i-sub
                sub += 1
            return [last_shared_idx, last_shared_as]

    last_shared_idx = max_len
    last_shared_as = traces.iloc[0][max_len-1]
    sub = 1
    while last_shared_as == '*':
        last_shared_as = traces.iloc[0][max_len-1-sub] if max_len-sub > 0 else None
        last_shared_idx = max_len-sub
        sub += 1
    return [last_shared_idx, last_shared_as]


def parse(files, outf):
    rows = []
    for file in files:
        if file.endswith("json"):
            with open(file) as f:
                data = json.load(f)
                for tr in data:
                    if 'dst_addr' in tr:
                        prb_id = tr['prb_id']
                        dst_addr = tr['dst_addr']
                        dst_name = ip_to_name[dst_addr]
                        timestamp = tr['endtime']
                        af = tr['af']
                        success = tr['destination_ip_responded']

                        rtts = []
                        hops = []
                        asns = []
                        target_rtt = None
                        for hop in tr['result']:
                            if 'result' not in hop:
                                pass
                            else:
                                result = hop['result']
                                addr = [a["from"] if "from" in a else "***" for a in result][0]
                                rtt = [a['rtt'] if 'rtt' in a else "***" for a in result][0]
                                hop_as = addr + "=" + str(get_asn_from_addr(addr)) if addr != "***" else addr + "=*"
                                hops.append(addr)
                                asns.append(hop_as)
                                if addr == dst_addr and not target_rtt:
                                    target_rtt = rtt

                        #get as path from ASNs (remove consecutive duplicates)
                        as_path = []
                        for asn in [ip_and_as.split("=")[1] for ip_and_as in asns]:
                            if len(as_path) == 0 or asn != as_path[-1]:
                                as_path.append(asn)
                        
                        rows.append([prb_id, dst_addr, dst_name, timestamp, af, success, hops, asns, rtts, target_rtt, as_path])
    df = pd.DataFrame(rows, columns=["prb_id", "server", "ns_name", "timestamp", "af", "success", "hops", "asns", "rtts", "target_rtt", "as_path"])

    if df["server"].nunique() == 4:
        four_targets = df.groupby("prb_id")["server"].nunique().reset_index().query("server==4")
        df = df.loc[df["prb_id"].isin(four_targets["prb_id"])]
        prb_to_last_shared = df.groupby("prb_id")["hops"].apply(get_last_shared_hop).reset_index().apply(lambda row:[row["prb_id"]] + row["hops"], result_type='expand', axis=1).rename(columns={0:"prb_id", 1:"last_shared_hop", 2:"last_shared_addr"})
        prb_to_last_shared["prb_id"] = prb_to_last_shared["prb_id"].astype(int)
        df = df.merge(prb_to_last_shared, on='prb_id', how='left')

        prb_to_last_shared_as = df.groupby("prb_id")["as_path"].apply(get_last_shared_as).reset_index().apply(lambda row:[row["prb_id"]] + row["as_path"], result_type='expand', axis=1).rename(columns={0:"prb_id", 1:"last_shared_as_position", 2:"last_shared_as"})
        prb_to_last_shared_as["prb_id"] = prb_to_last_shared_as["prb_id"].astype(int)
        df = df.merge(prb_to_last_shared_as, on='prb_id', how='left')


    #can't save list to csv directly, this makes it easier to split the string later
    df["hops"] = df["hops"].apply(lambda h:" ".join(h))
    df["asns"] = df["asns"].apply(lambda h:" ".join(h))
    df["as_path"] = df["as_path"].apply(lambda h:" ".join(h))
    df["prb_asn"] = df.apply(lambda row:get_prb_asn(row["prb_id"], row["af"]), axis=1)
    df.to_csv(outf)



outf = argv[1] 
net_to_asn = argv[2]
not_found_ips = argv[3]
dirs = argv[4:]

#not_found and prefix_to_asn are separed because prefix_to_asn maps prefixes, but not_found just contains IP addresses that aren't in any announced prefix (could maybe re-write the code so they are in the same dataframe, but this works)
try: 
    prefix_to_asn = pd.read_csv(net_to_asn)
    if len(prefix_to_asn) > 0:
        prefix_to_asn["net"] = prefix_to_asn.apply(lambda row:ipaddress.ip_network(row["prefix"]), axis=1)
except Exception as e:
    #print(e)
    prefix_to_asn = pd.DataFrame([], columns=["prefix", "asn", "af", "net"])

try:
    not_found = pd.read_csv(not_found_ips).drop_duplicates()
except:
    not_found = pd.DataFrame([], columns=["ip"])

parse(dirs, outf)
