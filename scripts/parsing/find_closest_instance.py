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

from geopy import distance
import pandas as pd
import sys

df = pd.read_csv(sys.argv[1], dtype={'prb_id':str, 'nsid':object, 'ns_name':object, 'server':object}, keep_default_na=False, na_values=["None", "NaN", ""])

#root, as112 or resolver
df_type = sys.argv[2]

#prb_to_dist = {}
coord_cache = pd.read_csv("datasets/coord_cache.csv") 
if len(coord_cache) > 0:
    coord_cache_dict = coord_cache.set_index(['lat_p1', 'lng_p1', 'lat_p2', 'lng_p2']).apply(tuple).to_dict()["dist"]
else:
    coord_cache_dict = {}

def find_closest_instance_as112(row, main_df):
    main_df["dist"] = main_df.apply(lambda row_df: distance_prb_server(row["prb_id"], row_df["server_id"], row["lat_prb"], row["lng_prb"], row_df["lat_as112"], row_df["lng_as112"]), axis=1)
    dist, server_id = main_df.sort_values(by="dist")[["dist", "server_id"]].values[0]
    return row["prb_id"], dist, server_id


def find_closest_instance_root(row, main_df):
    main_df["dist"] = main_df.apply(lambda row_df: distance_prb_server(row["prb_id"], row_df["server_id"], row["lat_prb"], row["lng_prb"], row_df["lat_root"], row_df["lng_root"]), axis=1)
    dist, server_id = main_df.sort_values(by="dist")[["dist", "server_id"]].values[0]
    return row["prb_id"], dist, server_id


def distance_prb_server(prb_id, server_id, lat_prb, lng_prb, lat_srv, lng_srv):
    global coord_cache_dict
    if (lat_prb, lng_prb, lat_srv, lng_srv) in coord_cache_dict:
        return coord_cache_dict[(lat_prb, lng_prb, lat_srv, lng_srv)]
    elif (lat_srv, lng_srv, lat_prb, lng_prb) in coord_cache_dict:
        return coord_cache_dict[(lat_srv, lng_srv, lat_prb, lng_prb)]
    else:
       dist = int(distance.distance((lat_srv, lng_srv), (lat_prb, lng_prb)).km)
       coord_cache_dict[(lat_prb, lng_prb, lat_srv, lng_srv)] = dist
       coord_cache_dict[(lat_srv, lng_srv, lat_prb, lng_prb)] = dist
       with open("datasets/coord_cache.csv", 'a') as f:
           f.write(f"{lat_prb},{lng_prb},{lat_srv},{lng_srv},{dist}\n")
       if len(coord_cache_dict) % 1000 == 0:
           print(len(coord_cache_dict))
    return dist


if df_type == 'root':
    root = df
    letters = [
        root.query("ns_name == 'a.root-servers.net.'"),
        root.query("ns_name == 'b.root-servers.net.'"),
        root.query("ns_name == 'c.root-servers.net.'"),
        root.query("ns_name == 'd.root-servers.net.'"),
        root.query("ns_name == 'e.root-servers.net.'"),
        root.query("ns_name == 'f.root-servers.net.'"),
        root.query("ns_name == 'g.root-servers.net.'"),
        root.query("ns_name == 'h.root-servers.net.'"),
        root.query("ns_name == 'i.root-servers.net.'"),
        root.query("ns_name == 'k.root-servers.net.'"),
        root.query("ns_name == 'l.root-servers.net.'"),
        root.query("ns_name == 'm.root-servers.net.'")
    ]
    letters_closest = []


    for root in letters:
        closest = root.drop_duplicates(["prb_id", "server_id"]).apply(lambda row: find_closest_instance_root(row, root.drop_duplicates(subset=["server_id"])), axis=1, result_type='expand').rename(columns={0:"prb_id", 1:"closest_distance", 2:"closest_server_id"})
        closest["ns_name"] = root["ns_name"].values[0] 
        letters_closest.append(closest)

    root_closest = pd.concat(letters_closest).drop_duplicates()
    root_closest.to_csv("dfs/root_to_closest_instance.csv", index=False)


elif df_type == 'as112':
    as112 = df
    as112_closest = as112.drop_duplicates(["prb_id", "server_id"]).apply(lambda row: find_closest_instance_as112(row, as112.drop_duplicates(subset=["server_id"])), axis=1, result_type='expand').rename(columns={0:"prb_id", 1:"closest_distance", 2:"closest_server_id"})
    as112_closest["ns_name"] = "AS112"
    as112_closest = as112_closest.drop_duplicates()
    as112_closest.to_csv("dfs/as112_to_closest_instance.csv", index=False)
