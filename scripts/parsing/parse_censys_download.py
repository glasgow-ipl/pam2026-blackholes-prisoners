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

import json
import pandas as pd
import os
from sys import argv
import ipaddress

anycast_census = argv[1]
download_files = argv[2:]



anycast = pd.read_parquet(anycast_census)

anycast_high_confidence = anycast.query("(AB_ICMPv4 > 3 or AB_TCPv4 > 3 or AB_DNSv4 > 3) or (GCD_ICMPv4 > 1 or GCD_TCPv4 > 1)")
anycast_high_confidence.loc[:,"prefix"] = anycast_high_confidence["prefix"].apply(ipaddress.IPv4Network)


def check_in_prefix(prefixes, ip):
    for p in prefixes:
        if ip in p:
            return True
    return False


def parse_censys_data(data):
    df = []
    for host in data['result']['hits']:
        ip = host['ip']
        lat = host['location']['coordinates']['latitude']
        lng = host['location']['coordinates']['longitude']
        country = host['location']['country_code']
        anycast = check_in_prefix(anycast_high_confidence["prefix"].values, ipaddress.IPv4Address(ip))

        if 'autonomous_system' in host:
            asn = host['autonomous_system']['asn']
            prefix = host['autonomous_system']['bgp_prefix']
        else:
            asn = None 
            prefix = None
        df.append([ip, lat, lng, country, asn, prefix, anycast])
    return pd.DataFrame(df, columns=['ip', 'lat', 'lng', 'country', 'asn', 'prefix', 'anycast'])


dfs = []
for fname in download_files:
    if fname.endswith("json"):
        with open(fname) as f:
            data = json.load(f)

        df = parse_censys_data(data)
        dfs.append(df)


df = pd.concat(dfs).drop_duplicates()
df.to_csv("dfs/censys_download.csv", index=False)
#actual list of target ips
with open("datasets/censys_target_ips.txt", 'w') as f:
    #randomize the order of ips (with seed 22)
    for ip in df["ip"].sample(frac=1,random_state=22).values:
        f.write(f"{ip}\n")
