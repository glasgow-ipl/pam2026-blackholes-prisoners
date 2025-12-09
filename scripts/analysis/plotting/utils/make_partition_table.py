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


def get_partitions(row, to_partition):
    out = {}
    for as112, host in zip(row[to_partition], row['ns_name']):
        if as112 not in out:
            out[as112] = []
        out[as112].append(host)
    return sorted([sorted(v) for v in out.values()])


name_replacements = {
        "blackhole-1.iana.org": "b-1",
        "blackhole-2.iana.org": "b-2",
        "blackhole.as112.arpa": "b-as112",
        "prisoner.iana.org": "prisoner"
        }


#mapping each probe to the partitions of the nameservers, based on what was the same/different in their DNS queries/traceroutes to that server
def make_partition_table(diff_merged):
    diff_partitions_server_id = diff_merged.replace(name_replacements).groupby(["prb_id"])[["server_id", "ns_name"]].apply(lambda row:get_partitions(row, "server_id")).reset_index().rename(columns={0:"partition"})
    diff_partitions_server_id["partition"] = diff_partitions_server_id["partition"].apply(str).apply(lambda p: p.replace("'", ""))

    diff_partitions_as_path = diff_merged.replace(name_replacements).groupby(["prb_id"])[["as_path", "ns_name"]].apply(lambda row:get_partitions(row, "as_path")).reset_index().rename(columns={0:"partition"})
    diff_partitions_as_path["partition"] = diff_partitions_as_path["partition"].apply(str).apply(lambda p: p.replace("'", ""))


    diff_partitions_hops = diff_merged.replace(name_replacements).groupby(["prb_id"])[["hops_without_final", "ns_name"]].apply(lambda row:get_partitions(row, "hops_without_final")).reset_index().rename(columns={0:"partition"})
    diff_partitions_hops["partition"] = diff_partitions_hops["partition"].apply(str).apply(lambda p: p.replace("'", ""))


    diff_partitions_subnet_path = diff_merged.replace(name_replacements).groupby(["prb_id"])[["subnet_path_without_final", "ns_name"]].apply(lambda row:get_partitions(row, "subnet_path_without_final")).reset_index().rename(columns={0:"partition"})
    diff_partitions_subnet_path["partition"] = diff_partitions_subnet_path["partition"].apply(str).apply(lambda p: p.replace("'", ""))


    diff_partitions_as112_operator = diff_merged.replace(name_replacements).groupby(["prb_id"])[["as112_org", "ns_name"]].apply(lambda row:get_partitions(row, "as112_org")).reset_index().rename(columns={0:"partition"})
    diff_partitions_as112_operator["partition"] = diff_partitions_as112_operator["partition"].apply(str).apply(lambda p: p.replace("'", ""))


    diff_partitions_penultimate_as = diff_merged.replace(name_replacements).groupby(["prb_id"])[["as_before_112", "ns_name"]].apply(lambda row:get_partitions(row, "as_before_112")).reset_index().rename(columns={0:"partition"})
    diff_partitions_penultimate_as["partition"] = diff_partitions_penultimate_as["partition"].apply(str).apply(lambda p: p.replace("'", ""))


    diff_partition_table = diff_partitions_server_id.merge(diff_partitions_as_path, on=['prb_id'], suffixes=['_server_id', '_as_path']).merge(diff_partitions_hops, on=['prb_id']).merge(diff_partitions_subnet_path, on=['prb_id'], suffixes=['_hops', '_subnet_path']).merge(diff_partitions_as112_operator, on=['prb_id']).merge(diff_partitions_penultimate_as, on=['prb_id'], suffixes=['_as112_org', '_as_before_112'])

    return diff_partition_table
