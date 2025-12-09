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
prb_to_coords = pd.read_csv("datasets/prb_to_coords.csv", keep_default_na=False, na_values=["None", "NaN", ""])




dfs = []

ip_to_name = {
        "198.41.0.4"          : "a.root-servers.net.",
        "170.247.170.2"       : "b.root-servers.net.",	
        "192.33.4.12"         : "c.root-servers.net.",	
        "199.7.91.13"         : "d.root-servers.net.",	
        "192.203.230.10"      : "e.root-servers.net.",	
        "192.5.5.241"         : "f.root-servers.net.",	
        "192.112.36.4"        : "g.root-servers.net.",	
        "198.97.190.53"       : "h.root-servers.net.",	
        "192.36.148.17"       : "i.root-servers.net.",	
        "192.58.128.30"       : "j.root-servers.net.",	
        "193.0.14.129"        : "k.root-servers.net.",	
        "199.7.83.42"         : "l.root-servers.net.",	
        "202.12.27.33"        : "m.root-servers.net.",	
        "2001:503:ba3e::2:30" : "a.root-servers.net.",	
        "2801:1b8:10::b"      : "b.root-servers.net.",	
        "2001:500:2::c"       : "c.root-servers.net.",	
        "2001:500:2d::d"      : "d.root-servers.net.",	
        "2001:500:a8::e"      : "e.root-servers.net.",	
        "2001:500:2f::f"      : "f.root-servers.net.",	
        "2001:500:12::d0d"    : "g.root-servers.net.",	
        "2001:500:1::53"      : "h.root-servers.net.",	
        "2001:7fe::53"        : "i.root-servers.net.",	
        "2001:503:c27::2:30"  : "j.root-servers.net.",	
        "2001:7fd::1"         : "k.root-servers.net.",	
        "2001:500:9f::42"     : "l.root-servers.net.",	
        "2001:dc3::35"        : "m.root-servers.net.",	
}


def parse(files, af):
    for fname in files:
        if fname.endswith("json"):
            with open(fname) as f:
                data = json.load(f)

            df = util_parse_dns.parse_dns(data)
            print(f"parsed {fname}")
            dfs.append(df)

    df = pd.concat(dfs)

    df["ns_name"] = df["server"].apply(lambda res: ip_to_name[res])
    df = df.drop_duplicates(subset=["prb_id", "ns_name"])



    #exclude the probes that didn't also do either hostname.as112.arpa / hostname.as112.net measurements in the same address family
    ripe_concat = pd.read_csv("dfs/ripe_as112_concat.csv", keep_default_na=False, na_values=["None", "NaN", ""])

    df = df.loc[df["prb_id"].isin(ripe_concat.query(f"af=={af}")["prb_id"])]



    df = df.loc[~df["answer"].isin(["NOTIMP", "NXDOMAIN", "REFUSED", "SERVFAIL"])]

    df[["lat_root", "lng_root", "root_country"]] = df.apply(extract_hostname_arpa_loc.get_root_server_location, axis=1, result_type='expand')


    #temp = df.merge(prb_to_coords[["prb_id", "lat", "lng", "country"]], on=["prb_id"], how='left').rename(columns={"lat":"lat_prb", "lng":"lng_prb", "country":"prb_country"})
    #create the "temp" merged dataframe to see if it needs to look up any probe locations, then merge again. Probably should find a better way to do this
    #temp.loc[temp["lat_prb"].isna()].apply(extract_hostname_arpa_loc.get_probe_location, axis=1)
    df = df.merge(prb_to_coords[["prb_id", "lat", "lng", "country"]], on=["prb_id"], how='left').rename(columns={"lat":"lat_prb", "lng":"lng_prb", "country":"prb_country"})

    df["server_id"] = df[["ns_name", "lat_root", "lng_root"]].apply(lambda row: f"{row['ns_name']}{row['lat_root']}{row['lng_root']}".encode('utf-8'), axis=1).apply(lambda i: hashlib.md5(i).hexdigest())

    df["af"] = af


    df.to_csv(f"dfs/root_hostname_bind_v{af}_full.csv", index=False)

    df = df.dropna(subset=["lat_prb"])
    df = df.dropna(subset=["lat_root"])

    not_all = df.groupby("prb_id")["ns_name"].nunique().reset_index().query("ns_name!=13")["prb_id"]

    df = df.loc[~df["prb_id"].isin(not_all)].copy()

    df["distance"] = df.apply(lambda row: int(distance.distance((row["lat_root"], row["lng_root"]), (row["lat_prb"], row["lng_prb"])).km), axis=1)


    df.to_csv(f"dfs/root_hostname_bind_v{af}.csv", index=False)

af = argv[1]
dirs = argv[2:]
parse(dirs, af)
