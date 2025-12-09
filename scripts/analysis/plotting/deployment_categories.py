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
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import patches as mpatches
from utils.create_basemap import map_setup
df=pd.read_csv(sys.argv[1],keep_default_na=False,na_values=["None","NaN",""], dtype={"prb_id":str, "nsid":object, 'ns_name':object, 'server':object})
fname = sys.argv[2]


def deployment_categories(df, fname):
    replace_values = {'hosting and infrastructure': 'Hosting/colo/IT',
 'individual': 'Hosted by individual',
 'academic': 'Academic institution',
 'Internet organisation': 'NIC/RIR/NREN/ICANN',
 'end user ISP': 'end-user ISP',
 'unknown': 'unclear information',
 'other ISP': 'other'
 }

    fig, ax = plt.subplots(figsize=(6.4*0.5, 3.2*0.5))

    plt.rcParams.update({'font.size': 8})

    sites_category = df.rename(columns={"server_id":"Sites in category"}).replace(replace_values).groupby("as112_category")["Sites in category"].nunique().sort_values(ascending=False).reset_index()
    operators_category = df.rename(columns={"as112_org":"Operators in category"}).replace(replace_values).groupby("as112_category")["Operators in category"].nunique().sort_values(ascending=False).reset_index()

    merged = sites_category.merge(operators_category, on='as112_category').iloc[::-1]
    sites_category.merge(operators_category, on='as112_category').iloc[::-1].plot.barh(x="as112_category", ylabel="", xlabel="Number of Sites/Operators", legend=True, color=["#785EF0", "#DC267F"], ax=ax, edgecolor='black')


    plt.savefig(fname, bbox_inches='tight', pad_inches=0)

deployment_categories(df, fname)


