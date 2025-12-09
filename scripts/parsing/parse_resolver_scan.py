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
import json
import util_parse_dns
import hashlib
import ipaddress

from geopy import distance
from sys import argv

data = argv[1]
outf = argv[2]

hostname_arpa_locations = pd.read_csv("datasets/hostname_arpa_locations.csv", sep='#', keep_default_na=False, na_values=["None", "NaN", ""])
hostname_net_locations = pd.read_csv("datasets/hostname_net_locations.csv", sep='#', keep_default_na=False, na_values=["None", "NaN", ""])
hostname_locations = pd.concat([hostname_arpa_locations, hostname_net_locations])
airport_codes = pd.read_csv("datasets/iata-icao.csv", keep_default_na=False, na_values=["None", "NaN", ""], comment="#")


SCANNING_HOST = "130.209.247.52"

df_rows = []

censys_download = pd.read_csv("dfs/censys_download.csv", keep_default_na=False, na_values=["None", "NaN", ""])

with open("datasets/censys_target_ips.txt") as f:
    to_scan = [ip.strip() for ip in f.readlines()]


timestamps = []

with open(data) as f:
    data = json.load(f)
    for capture in data:
        if 'ip' in capture['_source']['layers']:
            src = capture['_source']['layers']['ip']['ip.src'] 
            dst = capture['_source']['layers']['ip']['ip.dst'] 
            #check that this is a response packet
            if src != SCANNING_HOST and src in to_scan:
                resolver = src 
                timestamp = capture['_source']['layers']['frame']['frame.time_epoch']
                answer, authority, additional, nsid = util_parse_dns.get_content_from_bytes(capture['_source']['layers']['udp']['udp.payload'])
                qid = capture['_source']['layers']['dns']['dns.id']
                df_rows.append([resolver, answer, authority, additional, nsid, float(timestamp), qid])
            #otherwise just save the timestamp, to calculate the response time
            elif src == SCANNING_HOST and dst in to_scan:
                qid = capture['_source']['layers']['dns']['dns.id']
                timestamp = capture['_source']['layers']['frame']['frame.time_epoch']
                timestamps.append([dst, qid, float(timestamp)])


df = pd.DataFrame(df_rows, columns=['resolver','answer', 'authority', 'additional', 'nsid', 'timestamp', 'qid'])
timestamps = pd.DataFrame(timestamps, columns=['resolver', 'qid', 'query_timestamp'])
df = df.merge(timestamps, on=['resolver', 'qid'])
#the result is in seconds, convert to ms
df['response_time'] = 1000*(df['timestamp']-df['query_timestamp'])
df = df.drop('query_timestamp', axis=1)


df = df.merge(hostname_locations[["answer", "nsid", "org", "category", "lat", "lng", "country", "location_source"]], on=["answer", "nsid"], how='left').drop_duplicates().rename(columns={"lat":"lat_as112", "lng":"lng_as112", "country":"as112_country", "org":"as112_org", "category":"as112_category"})

#cloudflare isn't in the table so need to merge this with the IATA table directly
df.loc[df["answer"].str.contains("cloudflare"), "as112_org"] = "Cloudflare"
df.loc[df["answer"].str.contains("cloudflare"), "as112_category"] = "CDN"
df.loc[df["answer"].str.contains("cloudflare"), "location_source"] = "text"
df["iata"] = df.apply(lambda row: row["answer"].split(",")[1][1:4].upper() if row["as112_org"]=="Cloudflare" else None, axis=1)
df = df.merge(airport_codes[["iata", "country_code", "latitude", "longitude"]], on='iata', how='left')
df["lat_as112"] = df.apply(lambda row: row["latitude"] if pd.isna(row["lat_as112"]) else row["lat_as112"], axis=1)
df["lng_as112"] = df.apply(lambda row: row["longitude"] if pd.isna(row["lng_as112"]) else row["lng_as112"], axis=1)
df["as112_country"] = df.apply(lambda row: row["country_code"] if pd.isna(row["as112_country"]) else row["as112_country"], axis=1)
df = df.drop(["latitude", "longitude", "country_code", "iata"], axis=1).drop_duplicates()



df = df.merge(censys_download.rename(columns={'ip':'resolver'}), on=['resolver'], how='left').rename(columns={'lat':'lat_res', 'lng':'lng_res', 'country':'res_country', 'asn':'res_asn'})

#save a df that includes the answers that couldn't be geolocated. Need to save this in anonymised form too
full = df.copy()
full["resolver_id"] = full["resolver"].apply(lambda i: hashlib.md5(i.encode('utf-8')).hexdigest())
full["resolver_prefix"] = full["resolver"].apply(lambda i: ipaddress.ip_network(i).supernet(new_prefix=24))
full = full.drop(labels=['resolver'], axis=1)
full.to_csv(f"{outf}_full.csv", index=False)


#drop the rows and proceed
df = df.dropna(subset='lat_as112')

#it's not enough to just remove the strings 'hostname.as112.arpa'/hostname.as112.net'. Many sites return several TXT records, which can appear in any order. In order to ensure consistency, I sort these in the util_parse_dns script. But I do this with the strings 'hostname.as112.arpa' etc still in there. This can lead to different sorting! So need to re-sort the record before calculating the ID. 
prepare_answer_for_nsid = lambda answer: 'in txt'.join(sorted(answer.replace('hostname.as112.arpa.', '').replace('hostname.as112.net.', '').split(' in txt')))

df["server_id"] = df[["answer", "lat_as112", "lng_as112"]].apply(lambda row: f"{prepare_answer_for_nsid(row['answer'])}{row['lat_as112']}{row['lng_as112']}".encode('utf-8'), axis=1).apply(lambda i: hashlib.md5(i).hexdigest())

#df["server_id"] = df[["answer", "lat_as112", "lng_as112"]].apply(lambda row: f"{row['answer'].replace('hostname.as112.arpa.', '').replace('hostname.as112.net.', '')}{row['lat_as112']}{row['lng_as112']}".encode('utf-8'), axis=1).apply(lambda i: hashlib.md5(i).hexdigest())




df["distance"] = df.apply(lambda row: int(distance.distance((row["lat_as112"], row["lng_as112"]), (row["lat_res"], row["lng_res"])).km), axis=1)


#df.to_csv("dfs/open_resolver_scan.csv", index=False)

#I think I can't store the raw results on github because of GDPR. Replacing the IP addresses with a hashand the /24 prefix (I guess this is anonymised enough)
df["resolver_id"] = df["resolver"].apply(lambda i: hashlib.md5(i.encode('utf-8')).hexdigest())
df["resolver_prefix"] = df["resolver"].apply(lambda i: ipaddress.ip_network(i).supernet(new_prefix=24))
df = df.drop(labels=['resolver'], axis=1)
df.to_csv(f"{outf}.csv", index=False)
