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
import numpy as np
from ripe.atlas.cousteau import Probe



hostname_arpa_locations = pd.read_csv("datasets/hostname_arpa_locations.csv", sep='#', keep_default_na=False, na_values=["None", "NaN", ""])
hostname_net_locations = pd.read_csv("datasets/hostname_net_locations.csv", sep='#', keep_default_na=False, na_values=["None", "NaN", ""])
hostname_locations = pd.concat([hostname_arpa_locations, hostname_net_locations])
airport_codes = pd.read_csv("datasets/iata-icao.csv", keep_default_na=False, na_values=["None", "NaN", ""], comment="#")
prb_to_coords = pd.read_csv("datasets/prb_to_coords.csv", keep_default_na=False, na_values=["None", "NaN", ""])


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
    else:
        if af == "4":
            asn = Probe(id=prb_id).asn_v4
            print(prb_id)
            print(asn)
        else:
            asn = Probe(id=prb_id).asn_v6
        with open("datasets/prb_to_asn.csv", 'a') as f:
            f.write(f"{prb_id},{af},{asn}\n")
    return asn




def parse(files, af, outf):
    for fname in files:
        if fname.endswith("json"):
            with open(fname) as f:
                data = json.load(f)
                df = util_parse_dns.parse_dns(data)
                dfs.append(df)

    df = pd.concat(dfs)


    #I don't care about the recursive resolver NSID
    if recursive:
        df["nsid"] = None

    #need as112_org, as112_category, lat_as112, lng_as112, as112_country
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



    temp = df.merge(prb_to_coords[["prb_id", "lat", "lng", "country"]], on=["prb_id"], how='left').rename(columns={"lat":"lat_prb", "lng":"lng_prb", "country":"prb_country"})
    #create the "temp" merged dataframe to see if it needs to look up any probe locations, then merge again. Probably should find a better way to do this
    temp.loc[temp["lat_prb"].isna()].apply(extract_hostname_arpa_loc.get_probe_location, axis=1)
    df = df.merge(prb_to_coords[["prb_id", "lat", "lng", "country"]], on=["prb_id"], how='left').rename(columns={"lat":"lat_prb", "lng":"lng_prb", "country":"prb_country"})
    df = df.dropna(subset=["prb_country"])

    df["ns_name"] = df["server"].apply(lambda res: ip_to_name.get(res))

    #it's not enough to just remove the strings 'hostname.as112.arpa'/hostname.as112.net'. Many sites return several TXT records, which can appear in any order. In order to ensure consistency, I sort these in the util_parse_dns script. But I do this with the strings 'hostname.as112.arpa' etc still in there. This can lead to different sorting! So need to re-sort the record before calculating the ID. 
    prepare_answer_for_nsid = lambda answer: 'in txt'.join(sorted(answer.replace('hostname.as112.arpa.', '').replace('hostname.as112.net.', '').split(' in txt')))

    df["server_id"] = df[["answer", "lat_as112", "lng_as112"]].apply(lambda row: f"{prepare_answer_for_nsid(row['answer'])}{row['lat_as112']}{row['lng_as112']}".encode('utf-8'), axis=1).apply(lambda i: hashlib.md5(i).hexdigest())

    #exclude the responses that were sent via GPDNS for some reason. Done by setting lat_as112 to nan, so that they are dropped the same way as all queries that can't be geolocated (maybe a stupid workaround)
    df["lat_as112"] = df.apply(lambda row: np.nan if isinstance(row["nsid"], str) and "gpdns" in row["nsid"] else row["lat_as112"], axis=1)
    
    df["af"] = af
    #this df includes all the responses that don't give location information 
    df.to_csv(f"{outf}_full.csv", index=False)



    #df = df.loc[~df["answer"].isin(["SERVFAIL", "REFUSED", "NOERROR", "FORMERR", "hostname.as112.arpa. in txt  name of facility or similar   city, country  hostname.as112.arpa. in txt  see http://www.as112.net/ for more information.  hostname.as112.arpa. in txt  unique ip: 203.0.113.1. ","hostname.as112.net. in txt  name of facility or similar   city, country  hostname.as112.net. in txt  see http://www.as112.net/ for more information.  hostname.as112.net. in txt  unique ip: 203.0.113.1. "])]
    #the .loc above is technically not necessary, but makes it clearer what's not excluded.
    #This excludes some additional Misaka replies with no nsid
    df = df.dropna(subset=["lat_as112"])

    
    df["distance"] = df.apply(lambda row: int(distance.distance((row["lat_as112"], row["lng_as112"]), (row["lat_prb"], row["lng_prb"])).km), axis=1)

    df["prb_asn"] = df.apply(lambda row: get_prb_asn(row["prb_id"], row["af"]), axis=1)
    df.to_csv(f"{outf}.csv", index=False)


    try:
        not_found = pd.read_csv(f"not_found_{af}.csv", sep='#', keep_default_na=False, na_values=["None", "NaN", ""])
        not_found = not_found.drop_duplicates()
        not_found.to_csv(f"not_found_{af}.csv", sep='#')
    except:
        pass


#dirs = argv[1]
af = argv[1]
recursive = argv[2]
outf = argv[3]
dirs = argv[4:]
if recursive == "True":
    recursive = True
elif recursive == "False":
    recursive = False
else:
    raise("Need to specify recursive")
parse(dirs, af, outf)
