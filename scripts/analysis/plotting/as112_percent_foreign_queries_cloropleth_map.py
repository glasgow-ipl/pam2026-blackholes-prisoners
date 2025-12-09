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

import sys
from utils.country_cloropleth_map import country_cloropleth_map
import pandas as pd
df=pd.read_csv(sys.argv[1],keep_default_na=False,na_values=["None","NaN",""], dtype={'prb_id':str, 'nsid':object, 'ns_name':object, 'server':object})
fname = sys.argv[2]

def as112_percent_foreign_queries_cloropleth_map(df, fname):
     df["foreign_access"] = df["prb_country"] != df["as112_country"]
     outside_queries = df.groupby("prb_country")["foreign_access"].value_counts(normalize=True).unstack(fill_value=0).stack().reset_index().query("foreign_access==True").rename(columns={"prb_country":"country", 0:"score"})
     outside_queries["score"] *= 100
     country_cloropleth_map(outside_queries, fname, "% queries going outside the country", 'RdPu', min_value=0, max_value=100)


as112_percent_foreign_queries_cloropleth_map(df, fname)

