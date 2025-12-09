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

from sys import argv

html = argv[1]
outf = argv[2]

#some operators have several exchanges (e.g. DE-CIX Helsinki, DE-CIX Houston), and the Operator column should be the same for all
#this manually created CSV has these cases
exchange_to_op = pd.read_csv("datasets/exchange_to_operator_name.csv", sep='#')
_, ixps = pd.read_html(html)

#these columns are always empty
ixps = ixps.drop(["Exchange", "RS Peer"], axis=1)

ixps = ixps.rename(columns={"Exchange.1": "Exchange"})

ixps = ixps.merge(exchange_to_op, on='Exchange', how='left')

ixps["Operator"] = ixps.apply(lambda row: row["Exchange"] if pd.isna(row["Operator"]) else row["Operator"], axis=1)


ixps[["Exchange", "Operator", "IPv4", "IPv6", "Speed"]].to_csv(outf, index=False, sep='#')
