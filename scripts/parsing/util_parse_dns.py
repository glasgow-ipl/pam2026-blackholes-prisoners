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
import dns.message
import base64
import ipaddress


def normalize_record(records):
    responses = []
    if records == []:
        return "[]"

    for rec in records:
        response_parts = str(rec).split("\n")
        #remove res[1] because this is the TTL
        response_parts = [" ".join([str(res).split(" ")[0]] + str(res).split(" ")[2:]) for res in response_parts]
        #sort in case the response contains several records, separated by " " 
        response = " ".join(sorted(response_parts)).replace('"', ' ')
        responses.append(response)
    return " ".join(sorted(responses)).lower()



def get_ttls(records):
    if records == []:
        return "{}" 
    ttls = []
    for rec in records:
        response_parts = str(rec).split("\n")
        ttls += [str(res).split(" ")[1] for res in response_parts]
        #sort in case the response contains several records, separated by " " 
    return str(set(ttls))


def get_content_from_abuf(abuf):
    return get_content_from_msg(dns.message.from_wire(base64.b64decode(abuf), continue_on_error=True))

def get_content_from_bytes(buf):
    return get_content_from_msg(dns.message.from_wire(bytes.fromhex(buf.replace(":","")), continue_on_error=True))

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
    


def parse_dns(data):
    datarows = []

    for result in data:
        timestamp = result['timestamp']
        prb_id = result['prb_id']
        #seems like all probes for this experiment use fw > 4570. The format is different for lower versions. In that case, this will print out the result - then the code would need to be updated
        if result['fw'] > 4570:
            if 'resultset' in result:
                for res in result['resultset']:
                    resolver = None
                    if 'dst_addr' in res:
                        resolver = res['dst_addr']
                    response = "[]" 
                    additional = "[]"
                    authority = "[]"
                    nsid = None
                    if 'result' in res:
                        response, authority, additional, nsid = get_content_from_abuf(res['result']['abuf'])
                        if 'rt' in res['result']:
                            rt = res['result']['rt']
                        datarows.append([prb_id, resolver, response, authority, additional, nsid, timestamp, rt])

                    #uncomment to include errors as well (will exclude them because it's hard to tell if they are due to resolver behaviour or something else)
                    #elif 'error' in res:
                    #   response = str(res['error'])
                    #   datarows.append([prb_id, resolver, response, authority, additional, nsid])
            #format is different if resolver is provided explicitely in msm spec
            elif 'result' in result:
                resolver = result['dst_addr'] if 'dst_addr' in result else None
                response, authority, additional, nsid = get_content_from_abuf(result['result']['abuf'])
                if 'rt' in result['result']:
                    rt = result['result']['rt']
                else:
                    print(result)
                    rt = None
                datarows.append([prb_id, resolver, response, authority, additional, nsid, timestamp, rt])
        else: 
            print("probe fw version lower than 4570 - check scripts/parsing/util_parse_dns.py!")
            print(result['fw'])

    df = pd.DataFrame(datarows, columns=['prb_id', 'server', 'answer', 'authority', 'additional', 'nsid', 'timestamp', 'response_time'])
    return df


def parse_dns_and_errors(data):
    datarows = []

    for result in data:
        timestamp = result['timestamp']
        prb_id = result['prb_id']
        #I still don't know if I'm handling this correctly, the documentation is not very helpful
        #seems like all probes for this experiment use fw > 4570 anyway
        if result['fw'] > 4570:
            if 'resultset' in result:
                for res in result['resultset']:
                    resolver = None
                    if 'dst_addr' in res:
                        resolver = res['dst_addr']
                    response = "[]" 
                    additional = "[]"
                    authority = "[]"
                    if 'result' in res:
                        response, authority, additional, nsid = get_content_from_abuf(res['result']['abuf'])
                        if 'rt' in res['result']:
                            rt = res['result']['rt']
                        datarows.append([prb_id, resolver, response, authority, additional, nsid, timestamp, rt])

                    #uncomment to include errors as well (will exclude them because it's hard to tell if they are due to resolver behaviour or something else)
                    elif 'error' in res:
                       response = str(res['error'])
                       datarows.append([prb_id, resolver, response, authority, additional, None, timestamp, None])
            #format is different if resolver is provided explicitely in msm spec
            elif 'result' in result:
                resolver = result['dst_addr'] if 'dst_addr' in result else None
                response, authority, additional, nsid = get_content_from_abuf(result['result']['abuf'])
                if 'rt' in result['result']:
                    rt = result['result']['rt']
                else:
                    print(result)
                    rt = None
                datarows.append([prb_id, resolver, response, authority, additional, nsid, timestamp, rt])
            elif 'error' in result:
               resolver = result['dst_addr'] if 'dst_addr' in result else None
               response = str(result['error'])
               datarows.append([prb_id, resolver, response, "[]", "[]", None, timestamp, None])

        else: 
            print(result['fw'])

    df = pd.DataFrame(datarows, columns=['prb_id', 'server', 'answer', 'authority', 'additional', 'nsid', 'timestamp', 'response_time'])
    return df


