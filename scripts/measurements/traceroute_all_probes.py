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

from ripe.atlas.cousteau import Traceroute, AtlasSource, AtlasCreateRequest, Measurement, AtlasResultsRequest
import pandas as pd
import json
import time
from datetime import datetime
import os
from sys import argv

#add here
ATLAS_API_KEY=""


target = argv[1]
af = argv[2]
proto = argv[3]
outdir = argv[4]
prb_file = argv[5] if len(argv) == 6 else "datasets/all_probes.csv"


already_tested = []

msm_name = f"{target}_{af}_{proto}"

try:
    files = os.listdir(f"{outdir}/tr_{msm_name}")
    for fname in files:
        with open(f"{outdir}/tr_{msm_name}/"+fname) as f:
            data = json.load(f)

            for msm in data:
                prb_id = msm["prb_id"]
                already_tested.append(prb_id)
except FileNotFoundError:
    pass



all_prbs = pd.read_csv(prb_file, keep_default_na=False, na_values=["None", "NaN", ""])

all_prbs = all_prbs["prb_id"].drop_duplicates().reset_index()

missing = all_prbs.loc[~all_prbs["prb_id"].isin(already_tested)]
missing.to_csv(f"missing_{msm_name}.csv")

print(missing)

to_test = list(missing["prb_id"].drop_duplicates())

print(f"{proto} traceroute to {target} (af = {af}, outdir = {outdir}, prb_file = {prb_file})")
print(f"To test: {len(to_test)} probes")


def tr_all(prbs):
    resp = []
    source = AtlasSource(
            type="probes",
            value=",".join(str(p) for p in prbs),
            requested=len(prbs)
            )

    #change to only send one packet?
    tr = Traceroute(
            af=af,
            target=target,
            description=f"IPv{af} {proto} tr to {target}",
            protocol=proto,
            packets=1,
            gap_limit=32
            )


    atlas_request = AtlasCreateRequest(
            start_time=datetime.utcnow(),
            #start_time=1739031600,
            key=ATLAS_API_KEY,
            measurements=[tr],
            sources=[source],
            is_oneoff=True,
            )
    print(atlas_request)

    is_success, response = atlas_request.create()

    if is_success:
        with open(f"done_{msm_name}", 'a') as f:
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
    response = tr_all(to_test[i:i+1000])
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
                    with open(f"{outdir}/tr_{msm_name}/tr_{msm_name}_{res_id}.json".replace(":", "-"), 'w') as f:
                        json.dump(results, f)
        except Exception as e:
            print(f"couldn't get data for {res_id}: {e}")
            with open(f"no_data_{msm_name}", 'a') as f:
                f.write(f"{res_id}\n")
            continue

