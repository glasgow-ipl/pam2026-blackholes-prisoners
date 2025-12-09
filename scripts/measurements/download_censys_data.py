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

import requests
import json

cursor_string = None

iterations = 0

MAX_ITERATIONS = 500 

#add this
API_TOKEN = ""


search_url = "https://search.censys.io/api/v2/hosts/search?q=services.service_name%3DDNS%20and%20services.dns.server_type%3DRECURSIVE_RESOLVER%20and%20services.port%3D53%20and%20%20services.dns.resolves_correctly%3A%20true&per_page=100&virtual_hosts=EXCLUDE&sort=ASCENDING"

while cursor_string != '':
    if cursor_string:
        resp = requests.get(f'{search_url}&cursor={cursor_string}', headers = {"Authorization": API_TOKEN, "accept":"application/json"})
    else:
        resp = requests.get(search_url, headers = {"Authorization": API_TOKEN, "accept":"application/json"})

    data = resp.json()
    cursor_string = data['result']['links']['next']
    print(f"iteration {iterations} cursor string {cursor_string}")
    with open(f"data/censys_download/file_{iterations}.json", 'w') as f:
        json.dump(data, f)
    iterations += 1

    #just in case
    if iterations > MAX_ITERATIONS:
        break
