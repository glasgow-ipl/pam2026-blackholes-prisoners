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

operators, _ = pd.read_html(html)

#parse the operator listing (first table)
operators.columns = operators.columns.to_flat_index()
operators = operators.drop(('Instances', 'Statistics'), axis=1)
operators = operators.drop(('Operator', 'Operator'), axis=1)
operators = operators.rename(columns={('Operator', 'Operator.1'):"Operator", ('Instances', 'Location'):"IXP_indicated", ('Instances', 'Location.1'):"Location", ('Instances', 'Unicast Addresses'):"Unicast", ('Instances', 'Transit AS'):"Transit_AS"})
#https://stackoverflow.com/questions/50731229/split-cell-into-multiple-rows-in-pandas-dataframe
#deal with cases where two Transit_ASes are given, comma separated
operators = operators.set_index(['Operator', 'IXP_indicated', 'Location', 'Unicast']).apply(lambda row:row["Transit_AS"].split(",") if not pd.isna(row["Transit_AS"]) else row["Transit_AS"], axis=1).explode().reset_index().rename(columns={0:"Transit_AS"})
operators.to_csv(outf, index=False, sep='#')
