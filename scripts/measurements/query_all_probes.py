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

from ripe.atlas.cousteau import Dns, AtlasSource, AtlasCreateRequest, Measurement, AtlasResultsRequest
import pandas as pd
import json
import time
import datetime
import os
from sys import argv

#add here
ATLAS_API_KEY=""


qname = argv[1]
ns = argv[2]
qtype = argv[3]
af = int(argv[4])
outdir = argv[5]
#prb_file = argv[6] if len(argv) == 7 else "datasets/all_probes.csv"
prb_file = argv[6]
start_time = int(argv[7]) if len(argv) == 8 else None
#datetime.datetime.utcnow() + datetime.timedelta(seconds=5) 


already_tested = []

try:
    files = os.listdir(f"{outdir}/query_{ns}_{qname}_{qtype}")
    for fname in files:
        with open(f"{outdir}/query_{ns}_{qname}_{qtype}/"+fname) as f:
            data = json.load(f)

            for msm in data:
                prb_id = msm["prb_id"]
                already_tested.append(prb_id)
except FileNotFoundError:
    pass


all_prbs = pd.read_csv(prb_file, keep_default_na=False, na_values=["None", "NaN", ""])

missing = all_prbs.loc[~all_prbs["prb_id"].isin(already_tested)]
missing.to_csv(f"missing_{ns}_{qname}_{qtype}.csv")

print(missing)

to_test = list(missing["prb_id"].drop_duplicates())

print(f"Sending {qtype} query for {qname} to {ns} (af = {af}, outdir = {outdir}, prb_file = {prb_file}), start time {start_time}")
print(f"To test: {len(to_test)} probes")


def query_all(prbs, name):
    resp = []
    source = AtlasSource(
            type="probes",
            value=",".join(str(p) for p in prbs),
            requested=len(prbs)
            )

    dns = Dns(
            af=af,
            description=f"{name} to {ns}",
            query_class="IN",
            query_type=qtype,
            query_argument=name,
            use_probe_resolver=False,
            set_rd_bit=False,
            target=ns,
            set_nsid_bit=True
            )

    atlas_request = AtlasCreateRequest(
            start_time=start_time if start_time != None else datetime.datetime.utcnow(),
            key=ATLAS_API_KEY,
            measurements=[dns],
            sources=[source],
            is_oneoff=True
            )

    is_success, response = atlas_request.create()

    if is_success:
        with open(f"done_{qname}_{ns}_{qtype}", 'a') as f:
            for res_id in response['measurements']:
                f.write(f"{res_id}\n")
                print(f"{res_id}")
        return response
    else:
        print(f"failed {response}")
        return None


resp = []
for i in range(0, len(to_test), 1000):
    print(f"running measurements {i} to {i+1000-1}")
    response = query_all(to_test[i:i+1000], qname)
    if response:
        print(response)
        resp.append(response)


for response in resp:
    for res_id in response["measurements"]:
        try:
            m  = Measurement(id=res_id)
            print(m.status)
            #while m.status == 'Ongoing' or m.status == 'Scheduled':
            while m.status != 'Stopped' and m.status != 'Failed' and m.status != 'No suitable probes':
                time.sleep(60)
                print(m.status)
                m = Measurement(id=res_id)
            if m.status == 'Stopped':
                is_success, results = AtlasResultsRequest(msm_id=res_id).create()
                if is_success:
                    ns = ns.replace(":", "-")
                    with open(f"{outdir}/query_{ns}_{qname}_{qtype}/query_{ns}_{qname}_{qtype}_{res_id}.json", 'w') as f:
                        json.dump(results, f)
        except Exception as e:
            print(f"couldn't get data for {res_id}: {e}")
            with open(f"no_data_{ns}_{qname}_{qtype}", 'a') as f:
                f.write(f"{res_id}\n")
            continue

