#!/bin/bash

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


tcpdump -s 65535 -w data/resolver_scan/open_resolver_scan_arpa.pcap port 53 &
tcpdumpPID=$!
while read p; do
	if [ ! -e "scan_results/$p" ]; then 
		if scripts/measurements/open_resolver_scan/target/release/open_resolver_scan "$p"; then
			echo "$p" >> ok.txt
			echo "scanned $p"
			touch scan_results/$p
		else
			echo "$p" >> not_ok.txt
		fi
	sleep 1
	fi
done < datasets/censys_target_ips.txt
sleep 2 
kill -HUP $tcpdumpPID
tshark -T json -r data/resolver_scan/open_resolver_scan_arpa.pcap > data/resolver_scan/open_resolver_scan_arpa.json
