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
import numpy as np
from ripe.atlas.cousteau import Probe
import json


#this was created manually
hostname_arpa_locations = pd.read_csv("datasets/hostname_arpa_locations.csv", sep='#', keep_default_na=False, na_values=["None", "NaN", ""])
hostname_net_locations = pd.read_csv("datasets/hostname_net_locations.csv", sep='#', keep_default_na=False, na_values=["None", "NaN", ""])
airport_codes = pd.read_csv("datasets/iata-icao.csv", keep_default_na=False, na_values=["None", "NaN", ""])

def get_airport_location(airport):
    try:
        lat, lng = [*airport_codes.query(f"iata=='{airport}'")[["latitude", "longitude"]].values[0]]
        return [float(lat), float(lng)]
    except Exception as e:
        raise(e)


def get_probe_location(row):
    prb_id = row["prb_id"]
    prb = Probe(id=prb_id)
    try:
        lng, lat = prb.geometry['coordinates']
        country = prb.country_code
        #if country == "XK":
        #    country = None
    except:
        lat, lng = None,None
        country = None
    with open("datasets/prb_to_coords.csv", 'a') as f:
        f.write(f"{prb_id},{lng},{lat},{country}\n")
    return [lat, lng, country]



root_locations = {}
letters = ["a", "b", "c", "d", "e", "f", "g", "h", "i", "k", "l", "m"]
for l in letters:
    with open(f"datasets/root_server_locations/{l}-root.json") as f:
        data = json.load(f)
        root_locations[l] = data


def get_root_server_location(row):
    if "hostname.bind. ch txt" in row["answer"]:
        try:
            if row["ns_name"] == "i.root-servers.net.":
                #https://root-servers.org/archives/2025/08/21/i-root.json
                #'Responds to "hostname.bind. IN TXT" with "sN.XXX", (e.g., "s1.sth") which means server N at site with Netnod identifier "XXX". These identifiers should _not_ be interpreted as airport codes, though that may coincidentally be the case.'
                server_id = row["answer"].split(" ")[-2]
                if server_id != "":
                    server_id = server_id.split(".")[1].strip()
            else:
                server_id = row["answer"].split(" ")[-2].strip()

            if server_id and server_id != "":
                if row["ns_name"] in ["a.root-servers.net.", "j.root-servers.net.", "c.root-servers.net.", "e.root-servers.net."]:
                    airport = None
                    if row["ns_name"] == "a.root-servers.net.":
                        #pattern example: nnn1-oak3 or  nnn1-nlams-1b
                        parts = server_id.split("-")
                        if len(parts) == 2:
                            airport = parts[1][:3]
                        elif len(parts) == 3:
                            airport = parts[1][2:]
                    if row["ns_name"] == "c.root-servers.net.":
                        #pattern example: fra1b.c.root-servers.org
                        parts = server_id.split(".")
                        if len(parts) == 4:
                            airport = parts[0][:3]
                    elif row["ns_name"] == "e.root-servers.net.":
                        #pattern example: c01.SJC.eroot or p02.lpb2.eroot
                        parts = server_id.split(".")
                        if len(parts) == 3:
                            airport = parts[1]
                            if len(airport) > 3:
                                airport = airport[:3]
                    elif row["ns_name"] == "j.root-servers.net.":
                        #pattern example:rootns-lax8 or rootns-elsof3  or rootns-defra-4
                        #similar pattern to A root (both Verisign), but I don't know what the "el" prefix (e.g.) means
                        #so not entirely sure this is right
                        parts = server_id.split("-")
                        if len(parts) == 2 or len(parts) == 3:
                            if len(parts[1]) == 4:
                                airport = parts[1][:3]
                            elif len(parts[1]) == 5:
                                airport = parts[1][2:]
                            elif len(parts[1]) == 6:
                                airport = parts[1][2:5]
                    if airport:
                        airport = airport.upper()
                        lat, lon = get_airport_location(airport)
                        country = [*airport_codes.query(f"iata=='{airport}'")[["country_code"]].values[0]][0]
                        return  lat, lon, country
                    else:
                        return np.nan, np.nan, np.nan
                else:
                    letter = row["ns_name"].split(".")[0]
                    root_data = root_locations[letter]
                    for site in root_data["Sites"]:
                        if server_id in [l.lower() for l in site["Identifiers"]]:
                            return site['Latitude'], site['Longitude'], site['Country']

        except:
            print(row["answer"])
        return [np.nan, np.nan, np.nan]
