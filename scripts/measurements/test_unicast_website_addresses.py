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
import dns.message, dns.query
from sys import argv


def normalize_record(records):
    responses = []
    if records == []:
        return "[]"

    for rec in records:
        response_parts = str(rec).split("\n")
        response_parts = [" ".join([str(res).split(" ")[0]] + str(res).split(" ")[2:]) for res in response_parts]
        #sort in case the response contains several records, separated by " " 
        response = " ".join(sorted(response_parts)).replace('"', ' ')
        responses.append(response)
    return " ".join(sorted(responses)).lower()



def get_content_from_msg(msg):
    response = normalize_record(msg.answer) if msg.answer != [] else dns.rcode.to_text(msg.rcode())
    authority = normalize_record(msg.authority)
    additional = normalize_record(msg.additional)
    #ttls = get_ttls(msg.answer)
    nsid = None

    opt = msg.options
    if opt != []:
        for o in opt:
            if o.otype == dns.edns.NSID:
                nsid = str(o)
                break
    return (response, authority, additional, nsid)


def send_txt_query(ip, qname):
    try:
        print(ip)
        q = dns.message.make_query(qname=qname, rdtype="TXT")
        res = dns.query.udp(q, where=ip, timeout=5)
        print(res)
        return get_content_from_msg(res)
    except Exception as e:
        print(e)
        return None



on_website_not_found = pd.read_csv(argv[1], sep='#')

on_website_not_found_exploded = on_website_not_found.set_index(['Unnamed: 0', 'Exchange', 'Operator', 'IPv4', 'IPv6', 'Speed', 'IXP_indicated', 'Location', 'Transit_AS','ripe_stat_peer_112', 'peering_db_peer_112']).apply(lambda row: row["Unicast"].split(",") if not pd.isna(row["Unicast"]) else row["Unicast"], axis=1).explode().reset_index().rename(columns={0:"Unicast"})

on_website_not_found_exploded["query_response"] = on_website_not_found_exploded.apply(lambda row:send_txt_query(row["Unicast"], "hostname.as112.arpa.") if not pd.isna(row["Unicast"]) else row["Unicast"], axis=1)

on_website_not_found_exploded.to_csv("dfs/on_website_not_found_dns_responses.csv", sep='#')


