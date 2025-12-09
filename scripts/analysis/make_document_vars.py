# Elizabeth Boswell <el@0x03c0.com>
# Copyright (C) 2025 Elizabeth Boswell 
#
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions # are met:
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

import ipaddress
import hashlib
import pandas as pd
import plotting.utils.make_partition_table
import sys
from plotting.utils.geography import convex_hull_area

#load the data
#ds1 : TXT queries from RIPE Atlas for hostname.as112.arpa
ds1_v4_full = pd.read_csv("dfs/ds1_hostname_arpa_v4_full.csv", keep_default_na=False, na_values=["None", "NaN", ""], dtype={'prb_id':str})
ds1_v6_full = pd.read_csv("dfs/ds1_hostname_arpa_v6_full.csv", keep_default_na=False, na_values=["None", "NaN", ""], dtype={'prb_id':str})
##################################################

#net: TXT queries from RIPE Atlas for hostname.as112.net
net_v4_full = pd.read_csv("dfs/hostname_net_v4_full.csv", keep_default_na=False, na_values=["None", "NaN", ""], dtype={'prb_id':str})
net_v6_full = pd.read_csv("dfs/hostname_net_v6_full.csv", keep_default_na=False, na_values=["None", "NaN", ""], dtype={'prb_id':str})
##################################################

#res: open resolver scan
res_full_arpa = pd.read_csv("dfs/open_resolver_scan_anonymised_arpa_full.csv", keep_default_na=False, na_values=["None", "NaN", ""], dtype={'prb_id':str})
res_full_net = pd.read_csv("dfs/open_resolver_scan_anonymised_net_full.csv", keep_default_na=False, na_values=["None", "NaN", ""], dtype={'prb_id':str})
res_full = pd.concat([res_full_arpa, res_full_net])
censys_download = pd.read_csv("dfs/censys_download.csv", keep_default_na=False, na_values=["None", "NaN", ""], dtype={'prb_id':str})
##################################################


#as112_concat: ds1 + net + res (IPv4 and IPv6) and ripe_concat: ds1 + net
as112_concat = pd.read_csv("dfs/all_as112_concat.csv", keep_default_na=False, na_values=["None", "NaN", ""], dtype={'prb_id':str, 'nsid':object, 'ns_name':object, 'server':object})
ripe_concat=as112_concat.query("dataset=='net' or dataset=='arpa'")
net_concat = ripe_concat.query("dataset=='net'")
ds1_concat = ripe_concat.query("dataset=='arpa'")
ds1_v4 = ds1_concat.query("af==4")
ds1_v6 = ds1_concat.query("af==6")
net_v4 = net_concat.query("af==4")
net_v6 = net_concat.query("af==6")
res_arpa = as112_concat.query("dataset=='res_arpa'")
res_net = as112_concat.query("dataset=='res_net'")
res = as112_concat.query("dataset=='res_arpa' or dataset=='res_net'")

##################################################

#traceroutes to blackhole-1.iana.org
tr_concat = pd.read_csv("dfs/traceroute_blackhole_1_concat.csv", dtype={'prb_id':str})


#root hostname.bind queries
root_concat = pd.read_csv("dfs/root_hostname_bind_concat.csv", keep_default_na=False, na_values=["None", "NaN", ""], dtype={'prb_id':str})
root4 = root_concat.query("af==4")
root6 = root_concat.query("af==6")

##################################################

recursive = pd.read_csv("dfs/recursive_concat.csv", keep_default_na=False, na_values=["None", "NaN", ""], dtype={'prb_id':str, 'nsid':object}) 

as112_concat_recursive = pd.concat([as112_concat, recursive])

#closest instances
as112_closest_instance = pd.read_csv("dfs/as112_to_closest_instance.csv", keep_default_na=False, na_values=["None", "NaN", ""], dtype={'prb_id':str})
root_closest_instance = pd.read_csv("dfs/root_to_closest_instance.csv", keep_default_na=False, na_values=["None", "NaN", ""], dtype={'prb_id':str})
##################################################


#geo datasets
#which countries are neighbours?
borders = pd.read_csv("datasets/GEODATASOURCE-COUNTRY-BORDERS.CSV", keep_default_na=False, na_values=["None", "NaN", ""], dtype={'prb_id':str})
neighbours = borders.groupby("country_code")["country_border_code"].apply(list)
#UN regions - to get country and region populations
regions = pd.read_csv("datasets/country_to_region.csv", keep_default_na=False, na_values=["None", "NaN", ""], dtype={'prb_id':str})
#table with population sizes. Merge with regions because that table contains a mapping from 3 letter country codes (used in populations) to 2 letter codes (used in my DFs)
population = pd.read_csv("datasets/population_data.csv", keep_default_na=False, na_values=["None", "NaN", ""], dtype={'prb_id':str})
population = population.merge(regions[["alpha-2", "alpha-3"]].rename(columns={"alpha-2":"country_code_2", "alpha-3":"Country Code"}), on='Country Code', how='left')
code_to_subregion = regions[["alpha-2", "sub-region"]]

#country surface areas (to compare with convex hulls)
surface_area = pd.read_csv("datasets/surface_area.csv", keep_default_na=False, na_values=["None", "NaN", ""], dtype={'prb_id':str})
surface_area = surface_area.merge(regions[["alpha-2", "alpha-3"]].rename(columns={"alpha-2":"country_code_2", "alpha-3":"Country Code"}), on='Country Code', how='right')

##################################################

prb_to_asn = pd.read_csv("datasets/prb_to_asn.csv", keep_default_na=False, na_values=["None", "NaN", ""], dtype={'prb_id':str})


#data from https://as112.net/ops-listing/
site_ixps = pd.read_csv(sys.argv[1], sep='#', keep_default_na=False, na_values=["None", "NaN", ""], dtype={'prb_id':str})
site_ops = pd.read_csv(sys.argv[2], sep='#', keep_default_na=False, na_values=["None", "NaN", ""], dtype={'prb_id':str})

on_website_not_found = pd.read_csv("dfs/on_website_not_found_org.csv", sep='#')
on_website_not_found_dns_responses = pd.read_csv("datasets/on_website_not_found_dns_responses.csv", sep='#')

##################################################

as_names = pd.read_csv("datasets/as_to_name.csv", sep='¾', engine='python')

def percent_difference(a, b):
    return 100*((a-b)/a)


document_vars = {}

#basic stats on the hostname.as112.arpa dataset (called it DSOne (dataset one))
document_vars["NumPrbsDSOneFour"] = ds1_v4["prb_id"].nunique()
document_vars["NumPrbsDSOneSix"] = ds1_v6["prb_id"].nunique()
document_vars["NumResponsesDSOneFour"] = len(ds1_v4)
document_vars["NumResponsesDSOneSix"] = len(ds1_v6)

ds1_v4_full_invalid = ds1_v4_full.loc[ds1_v4_full["lat_as112"].isna()]
ds1_v6_full_invalid = ds1_v6_full.loc[ds1_v6_full["lat_as112"].isna()]
document_vars["NumResponsesDSOneFourInvalidNoAnswer"] = len(ds1_v4_full_invalid.loc[~ds1_v4_full_invalid["answer"].str.contains("in txt")])
document_vars["NumResponsesDSOneSixInvalidNoAnswer"] =  len(ds1_v6_full_invalid.loc[~ds1_v6_full_invalid["answer"].str.contains("in txt")])

ds1_v4_full_invalid_with_answer = ds1_v4_full_invalid.loc[ds1_v4_full_invalid["answer"].str.contains("in txt")]
ds1_v6_full_invalid_with_answer = ds1_v6_full_invalid.loc[ds1_v6_full_invalid["answer"].str.contains("in txt")]

#if the NSID contains "GPDNS" I only set lat_as112 to nan after the rows were already geolocated (see scripts/parsing/parse_hostname_arpa.py). So I can distinguish whether it was excluded due to vague responses or gpdns using the lng_as112 row
document_vars["NumResponsesDSOneFourInvalidUnknownLoc"] = len(ds1_v4_full_invalid_with_answer.loc[ds1_v4_full_invalid_with_answer["lng_as112"].isna()])
document_vars["NumResponsesDSOneSixInvalidUnknownLoc"] = len(ds1_v6_full_invalid_with_answer.loc[ds1_v6_full_invalid_with_answer["lng_as112"].isna()])

document_vars["NumResponsesDSOneFourInvalidGPDNS"] = len(ds1_v4_full_invalid_with_answer.loc[~ds1_v4_full_invalid_with_answer["lng_as112"].isna()])
document_vars["NumResponsesDSOneSixInvalidGPDNS"] = len(ds1_v6_full_invalid_with_answer.loc[~ds1_v6_full_invalid_with_answer["lng_as112"].isna()])

assert len(ds1_v4_full.loc[ds1_v4_full["lat_as112"].isna()]) == document_vars["NumResponsesDSOneFourInvalidNoAnswer"] + document_vars["NumResponsesDSOneFourInvalidUnknownLoc"] + document_vars["NumResponsesDSOneFourInvalidGPDNS"]
assert len(ds1_v6_full.loc[ds1_v6_full["lat_as112"].isna()]) == document_vars["NumResponsesDSOneSixInvalidNoAnswer"] + document_vars["NumResponsesDSOneSixInvalidUnknownLoc"] + document_vars["NumResponsesDSOneSixInvalidGPDNS"]

document_vars["NumServersDSOneFour"] = ds1_v4["server_id"].nunique()
document_vars["NumOperatorsDSOneFour"] = ds1_v4["as112_org"].nunique()

document_vars["NumServersDSOneSix"] = ds1_v6["server_id"].nunique()
document_vars["NumOperatorsDSOneSix"] = ds1_v6["as112_org"].nunique()
####


#basic stats on the hostname.as112.net dataset (analogous to the above)
document_vars["NumPrbsNetFour"] = net_v4["prb_id"].nunique()
document_vars["NumPrbsNetSix"] = net_v6["prb_id"].nunique()
document_vars["NumResponsesNetFour"] = len(net_v4)
document_vars["NumResponsesNetSix"] = len(net_v6)

net_v4_full_invalid = net_v4_full.loc[net_v4_full["lat_as112"].isna()]
net_v6_full_invalid = net_v6_full.loc[net_v6_full["lat_as112"].isna()]
document_vars["NumResponsesNetFourInvalidNoAnswer"] = len(net_v4_full_invalid.loc[~net_v4_full_invalid["answer"].str.contains("in txt")])
document_vars["NumResponsesNetSixInvalidNoAnswer"] =  len(net_v6_full_invalid.loc[~net_v6_full_invalid["answer"].str.contains("in txt")])

net_v4_full_invalid_with_answer = net_v4_full_invalid.loc[net_v4_full_invalid["answer"].str.contains("in txt")]
net_v6_full_invalid_with_answer = net_v6_full_invalid.loc[net_v6_full_invalid["answer"].str.contains("in txt")]

#if the NSID contains "GPDNS" I only set lat_as112 to nan after the rows were already geolocated (see scripts/parsing/parse_hostname_arpa.py). So I can distinguish whether it was excluded due to vague responses or gpdns using the lng_as112 row
document_vars["NumResponsesNetFourInvalidUnknownLoc"] = len(net_v4_full_invalid_with_answer.loc[net_v4_full_invalid_with_answer["lng_as112"].isna()])
document_vars["NumResponsesNetSixInvalidUnknownLoc"] = len(net_v6_full_invalid_with_answer.loc[net_v6_full_invalid_with_answer["lng_as112"].isna()])

document_vars["NumResponsesNetFourInvalidGPDNS"] = len(net_v4_full_invalid_with_answer.loc[~net_v4_full_invalid_with_answer["lng_as112"].isna()])
document_vars["NumResponsesNetSixInvalidGPDNS"] = len(net_v6_full_invalid_with_answer.loc[~net_v6_full_invalid_with_answer["lng_as112"].isna()])


assert len(net_v4_full.loc[net_v4_full["lat_as112"].isna()]) == document_vars["NumResponsesNetFourInvalidNoAnswer"] + document_vars["NumResponsesNetFourInvalidUnknownLoc"] + document_vars["NumResponsesNetFourInvalidGPDNS"]
assert len(net_v6_full.loc[net_v6_full["lat_as112"].isna()]) == document_vars["NumResponsesNetSixInvalidNoAnswer"] + document_vars["NumResponsesNetSixInvalidUnknownLoc"] + document_vars["NumResponsesNetSixInvalidGPDNS"]

document_vars["NumServersNetFour"] = net_v4["server_id"].nunique()
document_vars["NumOperatorsNetFour"] = net_v4["as112_org"].nunique()
document_vars["NumServersNetSix"] = net_v6["server_id"].nunique()
document_vars["NumOperatorsNetSix"] = net_v6["as112_org"].nunique()
#####


#basic stats on hostname.as112.net and hostname.as112.arpa
document_vars["NumServersRIPEFour"] = ripe_concat.query("af==4")["server_id"].nunique()
document_vars["NumServersRIPESix"] = ripe_concat.query("af==6")["server_id"].nunique()
document_vars["NumServersRIPETotal"] = ripe_concat["server_id"].nunique()
document_vars["NumServersRIPEBoth"] = ripe_concat.query("af==4").loc[ripe_concat.query("af==4")["server_id"].isin(ripe_concat.query("af==6")["server_id"])]["server_id"].nunique() 
document_vars["NumPrbsRIPEArpa"] = ripe_concat["prb_id"].nunique()
document_vars["NumServersRIPEDNAME"] = ripe_concat.groupby("server_id")["ns_name"].apply(list).apply(lambda l:"blackhole.as112.arpa" in l).value_counts()[True]
document_vars["NumASesRIPEConcat"] = ripe_concat["prb_asn"].nunique()

assert document_vars["NumServersRIPEDNAME"] <= document_vars["NumServersRIPETotal"]


#basic stats on the RIPE Atlas hostname.bind dataset
document_vars["NumQueriesRootFour"] = len(root4)
document_vars["NumPrbsRootFour"] = root4["prb_id"].nunique()
document_vars["NumQueriesRootSix"] = len(root6)
document_vars["NumPrbsRootSix"] = root6["prb_id"].nunique()

document_vars["RootFourTotalSites"] = root4["server_id"].nunique()
document_vars["RootSixTotalSites"] = root6["server_id"].nunique()
ROOT_LETTERS = ["a", "b", "c", "d", "e", "f", "g", "h", "i", "j", "k", "l", "m"]
root4_sites = 0
root6_sites = 0
for r in ROOT_LETTERS:
    document_vars[f"RootFour{r.upper()}RootSites"] = root4.query(f"ns_name=='{r}.root-servers.net.'")["server_id"].nunique()
    root4_sites += document_vars[f"RootFour{r.upper()}RootSites"]
    document_vars[f"RootSix{r.upper()}RootSites"] = root6.query(f"ns_name=='{r}.root-servers.net.'")["server_id"].nunique()
    root6_sites += document_vars[f"RootSix{r.upper()}RootSites"]

assert root4_sites == document_vars["RootFourTotalSites"]
assert root6_sites == document_vars["RootSixTotalSites"]

document_vars["MaxRootSitesLetter"] = root_concat.groupby("ns_name")["server_id"].nunique().idxmax().split(".")[0].upper()

########



#basic stats on the open resolver dataset
document_vars["NumResolversScanTotal"] = res_full["resolver_id"].nunique()
document_vars["NumResolverPrefixes"] = censys_download["prefix"].nunique()
document_vars["NumResolverASes"] = censys_download["asn"].nunique()
document_vars["NumResolversValidResponsesArpa"] = res_arpa["prb_id"].nunique()
document_vars["NumResolversValidResponsesNet"] = res_net["prb_id"].nunique()
document_vars["NumResolversValidResponses"] = res["prb_id"].nunique()

res_full_invalid_arpa = res_full_arpa.loc[res_full_arpa["lat_as112"].isna()]
res_full_invalid_net = res_full_net.loc[res_full_net["lat_as112"].isna()]

document_vars["NumResolversInvalidNoAnswerArpa"] = len(res_full_invalid_arpa.loc[~res_full_arpa["answer"].str.contains("in txt")])
document_vars["NumResolversInvalidNoAnswerNet"] = len(res_full_invalid_net.loc[~res_full_net["answer"].str.contains("in txt")])

document_vars["NumResolversInvalidUnknownLocArpa"] = len(res_full_invalid_arpa.loc[res_full_arpa["answer"].str.contains("in txt")])
document_vars["NumResolversInvalidUnknownLocNet"] = len(res_full_invalid_net.loc[res_full_net["answer"].str.contains("in txt")])

assert len(res_full_arpa.loc[res_full_arpa["lat_as112"].isna()]) == document_vars["NumResolversInvalidNoAnswerArpa"] + document_vars["NumResolversInvalidUnknownLocArpa"]
assert len(res_full_net.loc[res_full_net["lat_as112"].isna()]) == document_vars["NumResolversInvalidNoAnswerNet"] + document_vars["NumResolversInvalidUnknownLocNet"]


document_vars["ResNumServersArpa"] = res_arpa["server_id"].nunique()
document_vars["ResNumOperatorsArpa"] = res_arpa["as112_org"].nunique()
document_vars["ResNumServersNet"] = res_net["server_id"].nunique()
document_vars["ResNumOperatorsNet"] = res_net["as112_org"].nunique()
document_vars["ResNumServers"] = res["server_id"].nunique()
document_vars["RIPEResNumSameServers"] = res.loc[res["server_id"].isin(ripe_concat["server_id"])]["server_id"].nunique()
document_vars["NumCensysResolversAnycast"] = censys_download["anycast"].value_counts()[True]
#######

#data on all *invalid* responses
total_responses_no_answer = document_vars["NumResponsesDSOneFourInvalidNoAnswer"] + document_vars["NumResponsesDSOneSixInvalidNoAnswer"] + document_vars["NumResponsesNetFourInvalidNoAnswer"] + document_vars["NumResponsesNetSixInvalidNoAnswer"] + document_vars["NumResolversInvalidNoAnswerArpa"] + document_vars["NumResolversInvalidNoAnswerNet"]
total_full_responses =  len(res_full) + len(net_v4_full) + len(net_v6_full) + len(ds1_v4_full) + len(ds1_v6_full) 
document_vars["PercentAllResponsesNoAnswer"] = f"{100*total_responses_no_answer/total_full_responses:.2f}"
total_responses_no_loc = document_vars["NumResponsesDSOneFourInvalidUnknownLoc"] + document_vars["NumResponsesDSOneSixInvalidUnknownLoc"] +  document_vars["NumResponsesNetFourInvalidUnknownLoc"] + document_vars["NumResponsesNetSixInvalidUnknownLoc"] + document_vars["NumResolversInvalidUnknownLocArpa"] + document_vars["NumResolversInvalidUnknownLocNet"] 
document_vars["PercentAllResponsesUnknownLoc"] = f"{100*total_responses_no_loc/total_full_responses:.2f}"

total_responses_gpdns_nsid = document_vars["NumResponsesDSOneFourInvalidGPDNS"] + document_vars["NumResponsesDSOneSixInvalidGPDNS"] + document_vars["NumResponsesNetFourInvalidGPDNS"] + document_vars["NumResponsesNetSixInvalidGPDNS"] 
document_vars["PercentAllResponsesGPDNSInNSID"] = f"{100*total_responses_gpdns_nsid/total_full_responses:.2f}"


#basic stats on the full AS112 dataset
document_vars["ASOneOneTwoNumSites"] = as112_concat_recursive["server_id"].nunique()
document_vars["ASOneOneTwoPercentLocationSourceNSID"] = f"{100*as112_concat_recursive['location_source'].value_counts(normalize=True)['nsid']:.2f}"
assert as112_concat_recursive.query("location_source=='nsid'")["nsid"].isna().any() == False
document_vars["ASOneOneTwoPercentLocationSourceRDNS"] = f"{100*as112_concat_recursive['location_source'].value_counts(normalize=True)['rDNS']:.2f}"


#basic stats on the recursive measurements
document_vars["NumProbesRecursiveQueries"] = recursive["prb_id"].nunique()
document_vars["NumAdditionalSitesRecursive"] = recursive.loc[~recursive["server_id"].isin(ripe_concat["server_id"])]["server_id"].nunique()


#AS112 operators
document_vars["ASOneOneTwoWebsiteNumOperators"] = site_ops["Operator"].nunique()
document_vars["ASOneOneTwoWebsiteNumDeployments"] = len(site_ops[["Operator", "Location"]].drop_duplicates()) 
document_vars["ASOneOneTwoWebsiteIXPandOperator"] = site_ixps.merge(site_ops, on='Operator', how='inner')["Operator"].nunique()
document_vars["ASOneOneTwoWebsiteNumIXPs"] = site_ixps["Exchange"].nunique()
document_vars["ASOneOneTwoWebsiteNumIXPOperators"] = site_ixps["Operator"].nunique()

all_website_operators = pd.concat([site_ops["Operator"], site_ixps["Operator"]]).reset_index()
document_vars["TotalWebsiteOperators"] = all_website_operators["Operator"].nunique()

assert document_vars["TotalWebsiteOperators"] == document_vars["ASOneOneTwoWebsiteNumIXPOperators"] +  document_vars["ASOneOneTwoWebsiteNumOperators"] - document_vars["ASOneOneTwoWebsiteIXPandOperator"]

document_vars["ASOneOneTwoNumOperators"] = as112_concat["as112_org"].nunique()
#if this fails then the recursive measurements discovered new orgs, and need to rewrite some of the text
assert as112_concat["as112_org"].nunique() == as112_concat_recursive["as112_org"].nunique()


document_vars["ASOneOneTwoOperatorsOnWebsite"] = as112_concat.loc[as112_concat["as112_org"].isin(all_website_operators["Operator"])]["as112_org"].nunique()
document_vars["ASOneOneTwoOperatorsNotOnWebsite"] = as112_concat.loc[~as112_concat["as112_org"].isin(all_website_operators["Operator"])]["as112_org"].nunique()
assert document_vars["ASOneOneTwoNumOperators"] == document_vars["ASOneOneTwoOperatorsOnWebsite"] + document_vars["ASOneOneTwoOperatorsNotOnWebsite"]

document_vars["OperatorsOnWebsiteNotFound"] = all_website_operators.loc[~all_website_operators["Operator"].isin(as112_concat["as112_org"])]["Operator"].nunique()
document_vars["PercentOperatorsOnWebsiteNotFound"] = f"{100*all_website_operators.loc[~all_website_operators['Operator'].isin(as112_concat['as112_org'])]['Operator'].nunique()/all_website_operators['Operator'].nunique():.2f}"

document_vars["OnWebsiteNotFoundTransitAS"] = on_website_not_found.loc[~on_website_not_found["Transit_AS"].isna()]["Operator"].nunique()

document_vars["OnWebsiteNotFoundRIPEPeer"] = on_website_not_found.loc[~on_website_not_found["Transit_AS"].isna()].query("ripe_stat_peer_112==True")["Operator"].nunique()
document_vars["OnWebsiteNotFoundTransitPeer"] = on_website_not_found.query("peering_db_peer_112==True and ripe_stat_peer_112!=True")["Operator"].nunique()
dns_responses = on_website_not_found_dns_responses.query("peering_db_peer_112!=True and ripe_stat_peer_112!=True")
document_vars["OnWebsiteNotFoundResponsiveUnicast"] = dns_responses.loc[~dns_responses["query_response"].isna() & dns_responses["query_response"].str.contains("hostname.as112.arpa")]["Operator"].nunique()
#if this fails need to re-write the text
assert document_vars["OnWebsiteNotFoundResponsiveUnicast"] == 1
document_vars["OnWebsiteNotFoundActive"] = document_vars["OnWebsiteNotFoundTransitPeer"] + document_vars["OnWebsiteNotFoundRIPEPeer"] + document_vars["OnWebsiteNotFoundResponsiveUnicast"] 


cloudflare = as112_concat.query("as112_org=='Cloudflare'")
document_vars["CloudflareNumSites"] = cloudflare["server_id"].nunique()
document_vars["CloudflareNumMultiInstanceSite"] = (cloudflare.groupby("server_id")["nsid"].nunique() > 1).value_counts()[True]

#lorenz curve and gini coeffient
#https://stackoverflow.com/questions/79041106/get-lorenz-curve-and-gini-coefficient-in-pandas
lorenz = pd.DataFrame()
lorenz["x"] = 100*pd.DataFrame([1]*as112_concat["as112_org"].nunique()).cumsum()/pd.DataFrame([1]*as112_concat["as112_org"].nunique()).sum()
lorenz["y"] = 100*(as112_concat.groupby("as112_org")["prb_id"].nunique().sort_values(ascending=True).cumsum()/as112_concat.groupby("as112_org")["prb_id"].nunique().sum()).reset_index()["prb_id"]
lorenz["as112_org"] = as112_concat.groupby("as112_org")["prb_id"].nunique().sort_values(ascending=True).reset_index()["as112_org"]
#iloc -2 because we want to get the percentage of queries that all operators "below" this one get, and then subtract it from 100
top_operator = lorenz.iloc[-2]
document_vars["TopOperatorClientShare"] = f"{100-top_operator['y']:.2f}"
document_vars["TopOperatorName"] = lorenz.iloc[-1]["as112_org"]

lorenz.index = pd.RangeIndex(start=1, stop=lorenz.index.size + 1)
document_vars["OperatorGiniCoefficient"] = f"{((2 * lorenz.index - lorenz.index.size - 1) * lorenz['y']).sum() / (lorenz.index.size**2 * lorenz['y'].mean()):.2f}"

####################################################################################################

#Geographical distribution
#per country: number of servers, number of probes, population
#need to do the two merges separately
ripe_country_as112_prbs = ripe_concat.groupby("as112_country")["server_id"].nunique().sort_values().reset_index().merge(ripe_concat.groupby("as112_country")["prb_id"].nunique().sort_values().reset_index(), on='as112_country').rename(columns={"as112_country":"country", "server_id":"num_as112", "prb_id":"num_prbs"})
ripe_as112_country_population = ripe_concat.groupby("as112_country")["server_id"].nunique().sort_values().reset_index().merge(population[['country_code_2', '2023']].rename(columns={'country_code_2':'as112_country'}), on='as112_country').rename(columns={"as112_country":"country", "server_id":"num_as112", "2023":"population"})

document_vars["CorrNumASOneOneTwoNumPrbs"] = f"{ripe_country_as112_prbs[['num_as112', 'num_prbs']].corr()['num_as112'].loc['num_prbs']:.2f}"
document_vars["CorrNumASOneOneTwoPopulation"] = f"{ripe_as112_country_population[['num_as112', 'population']].corr()['num_as112'].loc['population']:.2f}"

country_as112_resolvers = res.groupby("as112_country")["server_id"].nunique().sort_values().reset_index().merge(res.groupby("as112_country")["prb_id"].nunique().sort_values().reset_index(), on='as112_country').rename(columns={"as112_country":"country", "server_id":"num_as112", "prb_id":"num_res"})
res_as112_country_population = res.groupby("as112_country")["server_id"].nunique().sort_values().reset_index().merge(population[['country_code_2', '2023']].rename(columns={'country_code_2':'as112_country'}), on='as112_country').rename(columns={"as112_country":"country", "server_id":"num_as112", "2023":"population"})

document_vars["CorrNumASOneOneTwoNumRes"] = f"{country_as112_resolvers[['num_as112', 'num_res']].corr()['num_as112'].loc['num_res']:.2f}"
document_vars["CorrNumASOneOneTwoPopulationRes"] = f"{res_as112_country_population[['num_as112', 'population']].corr()['num_as112'].loc['population']:.2f}"


as112_to_population = as112_concat_recursive.groupby("as112_country")["server_id"].nunique().sort_values().reset_index().merge(population[['country_code_2', '2023']].rename(columns={'country_code_2':'as112_country'}), on='as112_country').rename(columns={"as112_country":"country", "server_id":"num_as112", "2023":"population"})
as112_to_population = as112_to_population.merge(code_to_subregion.rename(columns={"alpha-2":"country"}), on='country')

with open("papers/tables/subregion_as112_per_1m.tex", 'w') as f:
    #table = (as112_to_population.groupby("sub-region")["num_as112"].sum()/(as112_to_population.groupby("sub-region")["population"].sum()/1000000)).reset_index().sort_values(by=0, ascending=False).rename(columns={"sub-region":"UN Sub-Region", 0:"\\begin{tabular}[l]{@{}c@{}}AS112\\\\\sites/1M\\end{tabular}"})
    table = (as112_to_population.groupby("sub-region")["num_as112"].sum()/(as112_to_population.groupby("sub-region")["population"].sum()/1000000)).reset_index().sort_values(by=0, ascending=False).rename(columns={"sub-region":"UN Sub-Region", 0:"\sites/1M"})
    f.write(table[:8].to_latex(index=False, float_format="%.2f"))
    f.write(table[8:].to_latex(index=False, float_format="%.2f"))

corr_num_ripe_probes_pop = ripe_concat.groupby("prb_country")["prb_id"].nunique().reset_index().merge(population[["country_code_2", "2023"]].rename(columns={"country_code_2":"prb_country"}), how='left', on='prb_country')[["prb_id", "2023"]].corr().loc['prb_id']['2023']
document_vars["CorrNumRIPEProbesPop"] = f"{corr_num_ripe_probes_pop:.2f}"
corr_num_res_pop = res.groupby("prb_country")["prb_id"].nunique().reset_index().merge(population[["country_code_2", "2023"]].rename(columns={"country_code_2":"prb_country"}), how='left', on='prb_country')[["prb_id", "2023"]].corr().loc["prb_id"]["2023"]
document_vars["CorrNumResPop"] = f"{corr_num_res_pop:.2f}"

####################################################################################################

#network/AS analysis
site_ops_transit_as = site_ops.dropna(subset="Transit_AS")
website_server_id_to_as = as112_concat.merge(site_ops_transit_as.rename(columns={"Operator":"as112_org"}), on='as112_org', how='inner')[["server_id", "Transit_AS"]].rename(columns={"Transit_AS":"as_before_112"}).astype({"as_before_112":float}).drop_duplicates()
document_vars["NumSiteWebsiteHostAS"] = website_server_id_to_as["server_id"].nunique()
document_vars["NumWebsiteHostASes"] = website_server_id_to_as["as_before_112"].nunique()

#host ASes from traceroute
ripe_tr_concat = ripe_concat.merge(tr_concat, on=['prb_id', 'af', 'server'], how='inner')
ripe_tr_concat = ripe_tr_concat.dropna(subset=["as_path"])
ripe_tr_concat["as_before_112"] = ripe_tr_concat["as_path"].apply(lambda p:p.split(" ")).apply(lambda p: float(p[-2]) if len(p) > 2 and p[-1] == "112" and p[-2] != '*' else None)
ripe_tr_concat = ripe_tr_concat.dropna(subset=["as_before_112"])
tr_server_id_to_as = ripe_tr_concat[["server_id", "af", "as_before_112", "as112_org"]].drop_duplicates()
website_tr_merged = tr_server_id_to_as.merge(website_server_id_to_as, on='server_id', suffixes=['_web', '_tr'])
website_tr_merged["same_transit"] = website_tr_merged["as_before_112_web"] == website_tr_merged["as_before_112_tr"]
document_vars["NumsSiteTRHostASOnWebsite"] = website_tr_merged["server_id"].nunique()
document_vars["NumTRHostASDiffASOnWebsite"] = website_tr_merged.groupby('server_id')['same_transit'].any().value_counts()[False]
#only cases where the host AS hasn't been found on the website
tr_server_id_to_as = tr_server_id_to_as.loc[~tr_server_id_to_as["server_id"].isin(website_server_id_to_as["server_id"])][["server_id", "af", "as_before_112"]]
document_vars["NumSiteTRHostAS"] = tr_server_id_to_as["server_id"].nunique()
document_vars["NumTRHostASes"] = tr_server_id_to_as["as_before_112"].nunique()


#the website doesn't give an address family for the AS, so I assume it's always both (this only matters when merging with as112_concat)
temp1 = website_server_id_to_as.copy()
temp2 = website_server_id_to_as.copy()
temp1["af"] = 4
temp2["af"] = 6
server_id_to_as = pd.concat([tr_server_id_to_as, temp1, temp2])

document_vars["NumHostASes"] = server_id_to_as["as_before_112"].nunique()
document_vars["NumSitesHostAS"] = server_id_to_as["server_id"].nunique()
assert document_vars["NumSitesHostAS"] == document_vars["NumSiteWebsiteHostAS"] + document_vars["NumSiteTRHostAS"]

document_vars["NumSitesWithMultipleHostAS"] = f"{100*(server_id_to_as.groupby('server_id')['as_before_112'].nunique()!=1).value_counts(normalize=True)[True]:.2f}"
document_vars["MaxHostASesPerSite"] = server_id_to_as.groupby("server_id")["as_before_112"].nunique().max()
max_host_ases_server = server_id_to_as.groupby("server_id")["as_before_112"].nunique().idxmax()
document_vars["MaxHostASesPerSiteOperator"] = as112_concat.query(f"server_id=='{max_host_ases_server}'")["as112_org"].values[0]

top_host_as = server_id_to_as.groupby("as_before_112")["server_id"].nunique().sort_values(ascending=False).reset_index().reset_index()
top_host_as_names = top_host_as.merge(as_names.rename(columns={"ASN":"as_before_112"}), on='as_before_112', how='left').rename(columns={"as_before_112":"Host AS", "server_id":"num_sites"})

document_vars["TopHostASName"] = top_host_as_names.iloc[0]["Name"].split(" ")[0]
document_vars["TopHostASSites"] = top_host_as_names.iloc[0]["num_sites"]
document_vars["SecondHostASName"] = top_host_as_names.iloc[1]["Name"].split(" ")[0]
document_vars["SecondHostASSites"] = top_host_as_names.iloc[1]["num_sites"]

assert document_vars["TopHostASSites"] > document_vars["SecondHostASSites"]

as112_concat_server_as = as112_concat.merge(server_id_to_as, on=['server_id', 'af'], how='inner')


document_vars["NumVPsWithKnownHostAS"] = as112_concat_server_as["prb_id"].nunique()
num_vps_in_host_as = as112_concat_server_as.query("prb_asn==as_before_112")["prb_id"].nunique()
document_vars["PercentVPsInHostAS"] = f"{100*num_vps_in_host_as/document_vars['NumVPsWithKnownHostAS']:.0f}" 
#vantage point in any host AS, but maybe not the one they route traffic to
num_vps_in_any_host_as = as112_concat_server_as.loc[as112_concat_server_as["prb_asn"].isin(as112_concat_server_as["as_before_112"])]["prb_id"].nunique()
document_vars["PercentVPsInAnyHostAS"] = f"{100*num_vps_in_any_host_as/document_vars['NumVPsWithKnownHostAS']:.2f}"

document_vars["MedianClientASesOfSite"] = as112_concat_server_as.groupby("server_id")["prb_asn"].nunique().median()


#convex hull areas
as112_concat["coords"] = as112_concat.apply(lambda row: str(row["lat_prb"])+str(row["lng_prb"]), axis=1)
#can only consider servers that are contacted from at least 3 locations
convex_hull_servers =as112_concat.loc[as112_concat["server_id"].isin(as112_concat.groupby("server_id")["coords"].nunique().reset_index().query("coords>2")["server_id"])]
as112_concat = as112_concat.drop("coords", axis=1)
document_vars["PercentSitesWithConvexHull"] = f"{100*convex_hull_servers['server_id'].nunique()/as112_concat['server_id'].nunique():.2f}"
hull_areas = convex_hull_servers.groupby("server_id").apply(convex_hull_area.convex_hull_area_on_sphere).reset_index().rename(columns={0:"area"})
country_to_area = surface_area[["2022", "Country Name"]].sort_values(by="2022")
#https://stackoverflow.com/questions/30112202/how-do-i-find-the-closest-values-in-a-pandas-series-to-an-input-number
document_vars["CountrySimilarToMedianHull"] = country_to_area.iloc[(country_to_area['2022']-hull_areas["area"].median()).abs().argsort()[:1]]["Country Name"].values[0] 
document_vars["MinConvexHullArea"] = f"{hull_areas['area'].min():.2f}"
document_vars["MaxConvexHullPercentEarth"] = f"{100*hull_areas['area'].max()/5.1e+8:.2f}"
assert float(document_vars["MaxConvexHullPercentEarth"]) <= 100 

max_hull_server_id = hull_areas.iloc[hull_areas["area"].idxmax()]["server_id"]
document_vars["MaxConvexHullOperator"] = as112_concat.query(f"server_id=='{max_hull_server_id}'")["as112_org"].values[0]
document_vars["CorrHullSizeResponseTime"] = f"{ripe_concat.groupby('server_id')['response_time'].mean().reset_index().merge(hull_areas, on='server_id')[['response_time', 'area']].corr()['response_time']['area']:.2f}"
document_vars["CorrHullSizeNumClients"] = f"{hull_areas.merge(as112_concat.groupby('server_id')['prb_id'].nunique().reset_index())[['area', 'prb_id']].corr()['area']['prb_id']:.2f}"


with open("papers/tables/top_10_sites_by_client_asns_with_hull_size.tex", 'w') as f:
    top_10_clients = as112_concat.groupby("server_id")["prb_asn"].nunique().sort_values(ascending=False).iloc[:10].reset_index().merge(as112_concat[["server_id", "as112_org", "as112_country"]], on='server_id', how='left').drop_duplicates()[["server_id", "as112_org", "as112_country", "prb_asn"]]
    hull_size = hull_areas.merge(as112_concat[["server_id", "as112_org", "as112_country"]], on='server_id', how='left').drop_duplicates()[["as112_org", "as112_country", "area", "server_id"]]
    hull_size["\% Earth"] = (100*hull_size['area'])/5.1e+8
    assert (hull_size["\% Earth"].astype(float) <= 100).all()

    hull_size["area"] = hull_size["area"].apply(lambda a: f"{a/1e6:.2f}M")
    distance_groupby = as112_concat.drop_duplicates(["prb_id", "server_id"]).groupby("server_id")
    distances = distance_groupby["distance"].mean().reset_index().merge(distance_groupby["distance"].median().reset_index(), on='server_id', suffixes=['_mean', '_median']).merge(distance_groupby["distance"].quantile(q=0.9).reset_index()).rename(columns={"distance":"distance_90"})
    top_10_clients = top_10_clients.merge(hull_size, on=['server_id', 'as112_org', 'as112_country'], how='left').merge(distances, on=['server_id'], how='left').drop("server_id", axis=1)
    top_10_clients["Operator \& Country"] = top_10_clients.apply(lambda row: row["as112_org"] + ", " + row["as112_country"], axis=1)
    top_10_clients = top_10_clients[["Operator \& Country", "prb_asn", "area", "\% Earth", "distance_mean", "distance_median", "distance_90"]]
    #https://stackoverflow.com/questions/69250999/how-to-change-a-pandas-dataframe-into-a-column-multi-column
    multi_index = [["Operator \& Country", "ASes", "Hull ($km^{2}$)", "\% Earth", "Distance (km)", "Distance (km)", "Distance (km)"], ["", "", "", "", "Mean", "Median", "90\%-ile"]]
    top_10_clients.columns = multi_index
    f.write(top_10_clients.to_latex(index=False, float_format="%.2f", multicolumn_format='c'))


#client AS path lengths
def get_as_path_len(path):
    p = path.split(" ")
    new_p = [p[0]]
    last_as = p[0]
    missing = 0
    for asn in p[1:]:
        if asn != "*":
            if asn != last_as:
                new_p = new_p + ["*"]*missing
                new_p.append(asn)
                missing = 0
                last_as = asn
            else:
                missing = 0
        else:
            missing += 1
    new_p = new_p + ["*"]*missing
    return len(new_p)

ripe_tr = ripe_concat.merge(tr_concat.query("success==True"), on=['prb_id', 'af', 'server', 'prb_asn'], how='inner')
ripe_tr["as_path_len"] = ripe_tr["as_path"].apply(get_as_path_len)

assert (ripe_tr["as_path_len"] <= ripe_tr["as_path"].apply(lambda p: len(p.split(" ")))).all()

ripe_tr = ripe_tr.merge(as_names.rename(columns={"ASN":"prb_asn"}), on="prb_asn").rename(columns={"Name":"prb_asn_name"}) 
ripe_tr["prb_asn_name"] = ripe_tr["prb_asn_name"].apply(lambda s: s.split(" ")[0])
document_vars["MeanASPathLength"] = f"{ripe_tr['as_path_len'].mean():.2f}"
document_vars["MedianASPathLength"] = f"{ripe_tr['as_path_len'].median():.2f}"

document_vars["NumASesLenEight"] = ripe_tr.query("as_path_len>5")["prb_asn"].nunique()
document_vars["NumClientASes"] = ripe_tr["prb_asn"].nunique()

with open("papers/tables/ases_with_long_paths.tex", 'w') as f:
    ripe_tr = ripe_tr.groupby("prb_asn_name")["as_path_len"].mean().reset_index().merge(ripe_tr, on='prb_asn_name', suffixes=['_mean', ''])
    f.write(ripe_tr.groupby(["as_path_len_mean", "prb_country", "as112_country", "as112_org"])["prb_asn_name"].apply(lambda s: ", ".join(set(s))).reset_index().sort_values(by="as_path_len_mean", ascending=False)[["prb_asn_name", "as_path_len_mean", "prb_country", "as112_country", "as112_org"]].iloc[:10].rename(columns={"prb_asn_name":"Probe AS", "prb_country":"Probe Country", "as_path_len_mean":"AS Path Length", "as112_country":"AS112 Country", "as112_org":"AS112 operator"}).replace({"Individual Network Berlin e.V.":"IN-Berlin", "Truenetwork LLC":"Truenetwork"}).to_latex(index=False, float_format="%.2f", column_format="p{0.48\linewidth}|p{0.1\linewidth}|p{0.1\linewidth}|p{0.1\linewidth}|p{0.22\linewidth}"))



####################################################################################################

#distance statistics
#still dropping duplicates here (unlike the response time). This isn't sensitive to the order that the DF is in, since the distance between a given prb and site is always the same. 
document_vars["RootMedianDistance"] = f"{root_concat.drop_duplicates(['prb_id', 'server_id'])['distance'].median()}"
document_vars["ASOneOneTwoMedianDistance"] = f"{as112_concat.drop_duplicates(['prb_id', 'server_id'])['distance'].median()}"
as112_median_distance_no_cloudflare = as112_concat.query("as112_org!='Cloudflare'").drop_duplicates(['prb_id', 'server_id'])['distance'].median()
document_vars["ASOneOneTwoMedianDistanceNoCloudflare"] = f"{as112_median_distance_no_cloudflare:.2f}"

document_vars["PercentDiffDistanceRootASOneOneTwo"] = f"{percent_difference(root_concat.drop_duplicates(['prb_id', 'server_id'])['distance'].median(), as112_concat.drop_duplicates(['prb_id', 'server_id'])['distance'].median()):.2f}"

#response times
#some probes query the same site several times in the same address family, average over those response times first (to not give arbitrarily more weight to random probes)
ripe_response_times = ripe_concat.groupby(["prb_id", "server_id"])["response_time"].mean().reset_index()
document_vars["RIPEMedianRT"] = f"{ripe_response_times['response_time'].median():.2f}"
ripe_response_times_no_cloudflare = ripe_concat.query("as112_org!='Cloudflare'").groupby(["prb_id", "server_id"])["response_time"].mean().reset_index()
document_vars["RIPEMedianRTNoCloudflare"] = f"{ripe_response_times_no_cloudflare['response_time'].median():.2f}"

document_vars["RootMedianRT"] = f"{root_concat['response_time'].median():.2f}"
rt_by_root_letter = root_concat.groupby("ns_name")["response_time"].median()
document_vars["RootLowestRTByLetter"] = f"{rt_by_root_letter.min():.2f}"
document_vars["RootSecondLowestRTByLetter"] = f"{rt_by_root_letter.sort_values()[1]:.2f}"

document_vars["RootLowestRTLetter"] = rt_by_root_letter.idxmin().split(".")[0].upper()
document_vars["RootSecondLowestRTLetter"] = rt_by_root_letter.sort_values().index[1].split(".")[0].upper()

median_distance_of_lowest_rt_letter = root_concat.query(f"ns_name=='{rt_by_root_letter.idxmin()}'")["distance"].median()
median_distance_of_second_lowest_rt_letter = root_concat.query(f"ns_name=='{rt_by_root_letter.sort_values().index[1]}'")["distance"].median()
document_vars["MedianDistanceLowestRTLetter"] = f"{median_distance_of_lowest_rt_letter:.2f}"
document_vars["MedianDistanceSecondLowestRTLetter"] = f"{median_distance_of_second_lowest_rt_letter:.2f}"

document_vars["PercentDiffRTRootASOneOneTwo"] = f"{percent_difference(root_concat['response_time'].median(), ripe_response_times['response_time'].median()):.2f}"


document_vars["RootCorrDistanceRT"] = f"{root_concat[['distance', 'response_time']].corr()['distance']['response_time']:.2f}"
document_vars["ASOneOneTwoCorrDistanceRT"] = f"{ripe_concat[['distance', 'response_time']].corr()['distance']['response_time']:.2f}"

root_concat_speed = root_concat.copy()
root_concat_speed["query_speed"] = root_concat_speed["distance"]*2/root_concat_speed["response_time"]
ripe_concat_speed = ripe_concat.copy()
ripe_concat_speed["query_speed"] = ripe_concat_speed["distance"]*2/ripe_concat_speed["response_time"]
res_speed = res.copy()
res_speed["query_speed"] = res["distance"]*2/res["response_time"]
document_vars["PercentRootQueriesTooFast"] = f"{100*(root_concat_speed['query_speed']>200).value_counts(normalize=True)[True]:.2f}"
document_vars["PercentRIPEASOneOneTwoQueriesTooFast"] = f"{100*(ripe_concat_speed['query_speed']>200).value_counts(normalize=True)[True]:.2f}"
document_vars["PercentResolverASOneOneTwoQueriesTooFast"] = f"{100*(res_speed['query_speed']>200).value_counts(normalize=True)[True]:.2f}"


#country boundaries
document_vars["RootForeignQueries"] = f"{(root_concat['prb_country'] != root_concat['root_country']).value_counts(normalize=True)[True]*100:.2f}"
document_vars["ASOneOneTwoForeignQueries"] = f"{(as112_concat['prb_country'] != as112_concat['as112_country']).value_counts(normalize=True)[True]*100:.2f}"

max_root = root_concat.query(f"ns_name=='{root_concat.groupby('ns_name')['server_id'].nunique().idxmax()}'")
document_vars["MaxRootForeignQueries"] = f"{(max_root['prb_country'] != max_root['root_country']).value_counts(normalize=True)[True]*100:.2f}"

#some Resolvers have country code XK (Kosovo). They do have valid coordinates so I don't want to exclude them entirely, but I can't use them here, because there is no data on Kosovo's neighbours in the dataset I use, and I don't want to edit it and get into territorial disputes. 
#might exclude them from the above numbers as well, not sure.
as112_foreign = as112_concat.query("prb_country != as112_country and prb_country != 'XK'")

document_vars["ASOneOneTwoForeignQueriesNeighbouringCountryPercent"] = f"{as112_foreign.apply(lambda row: row['as112_country'] in neighbours[row['prb_country']], axis=1).value_counts(normalize=True)[True]*100:.2f}"
as112_foreign = as112_foreign.merge(code_to_subregion.rename(columns={'alpha-2':'prb_country', 'sub-region':'prb_sub_region'}), on='prb_country')
as112_foreign = as112_foreign.merge(code_to_subregion.rename(columns={'alpha-2':'as112_country', 'sub-region':'as112_sub_region'}), on='as112_country')
document_vars["ASOneOneTwoForeignQueriesSameSubRegionPercent"] = f"{(as112_foreign['prb_sub_region'] == as112_foreign['as112_sub_region']).value_counts(normalize=True)[True]*100:.2f}"
##################


#per-probe distance analysis with Normalised Distance Score (comparing root and AS112)
document_vars["PercentPrbsOneServerRIPEConcat"] = f"{(ripe_concat.groupby('prb_id')['server_id'].nunique() == 1).value_counts(normalize=True)[True]*100:.2f}"

root_min = root_concat.groupby("prb_id")["distance"].apply(min).reset_index()
root_max = root_concat.groupby("prb_id")["distance"].apply(max).reset_index()
as112_dist = ripe_concat.groupby("prb_id")["distance"].apply(max).reset_index()

as112_root_min_max = as112_dist.merge(root_min, on=['prb_id'], suffixes=['_as112', '_root_min'], how='inner').merge(root_max, on=['prb_id'], how='inner').rename(columns={"distance":"distance_root_max"})
#if this assertion fails need to note it in the text
assert (as112_root_min_max["distance_root_min"] == as112_root_min_max["distance_root_max"]).any() == False
as112_root_min_max["normalised_score"] = as112_root_min_max.apply(lambda row: (row["distance_as112"] - row["distance_root_min"])/(row["distance_root_max"] - row["distance_root_min"]), axis=1)


as112_root_min_max = as112_root_min_max.merge(as112_closest_instance[["prb_id", "closest_distance"]], on='prb_id')

as112_root_min_max["optimal_nds"] = as112_root_min_max.apply(lambda row: (row["closest_distance"] - row["distance_root_min"])/(row["distance_root_max"] - row["distance_root_min"]), axis=1)

assert (as112_root_min_max["normalised_score"] >= as112_root_min_max["optimal_nds"]).all()

document_vars["PercentPrbsNDSLTEQZero"] = f"{(as112_root_min_max['normalised_score'] <= 0).value_counts(normalize=True)[True]*100:.2f}"
document_vars["PercentPrbsNDSGTZeroLTEQOne"] = f"{(((as112_root_min_max['normalised_score'] > 0) & (as112_root_min_max['normalised_score'] <= 1))).value_counts(normalize=True)[True]*100:.2f}"

document_vars["NDSGTOneMeanOptimalNDS"] = f"{as112_root_min_max.loc[as112_root_min_max['normalised_score']>1]['optimal_nds'].mean():.2f}"


############
#distance inflation
#I think this also depends on the order of as112_closest_instance (if several sites are equally close) but since I'm just looking at distances (and not sites) it shouldn't really matter
as112_closest = as112_concat.merge(as112_closest_instance, on=['prb_id'], how='inner').drop_duplicates(subset=['prb_id', 'server_id'])
root_closest = root_concat.merge(root_closest_instance, on=['prb_id', 'ns_name'], how='inner').drop_duplicates(subset=['prb_id', 'server_id'])
as112_closest["geo_inflation"] = as112_closest["distance"] - as112_closest["closest_distance"]
root_closest["geo_inflation"] = root_closest["distance"] - root_closest["closest_distance"]

assert (as112_closest["distance"] >= as112_closest["closest_distance"]).all()
assert (root_closest["distance"] >= root_closest["closest_distance"]).all()


document_vars["ASOneOneTwoMedianDistInflation"] = f"{as112_closest['geo_inflation'].median():.0f}" 
document_vars["RootLetterGreatestInflation"] = root_closest.groupby("ns_name")["geo_inflation"].median().reset_index().sort_values(by='geo_inflation').iloc[-1]["ns_name"].split(".")[0].upper() 
document_vars["RootLetterGreatestInflationMedian"] = f"{root_closest.groupby('ns_name')['geo_inflation'].median().reset_index().sort_values(by='geo_inflation').iloc[-1]['geo_inflation']:.0f}"

#stupid hack to get the list of letters with no inflation directly into the text
letters_zero_inflation = list([l.split(".")[0].upper() for l in root_closest.groupby("ns_name")["geo_inflation"].median().reset_index().query("geo_inflation==0")["ns_name"]])
document_vars["LettersZeroInflation"] = ", ".join(letters_zero_inflation[:-1])+", and "+letters_zero_inflation[-1]

document_vars["ASOneOneTwoIdealMedianDist"] = f"{as112_closest['closest_distance'].median():.2f}"
document_vars["RootIdealMedianDist"] = f"{root_closest['closest_distance'].median():.2f}"

document_vars["PercentASOneOneTwoAccessingClosest"] = f"{100*as112_closest.query('server_id==closest_server_id')['prb_id'].nunique()/as112_closest['prb_id'].nunique():.2f}"
#need to break it up by root letter for a fair comparison
percent_accessing_closest_by_letter = (100*root_closest.query("server_id==closest_server_id").groupby("ns_name")["prb_id"].nunique()/root_closest.groupby("ns_name")["prb_id"].nunique())
document_vars["MinPercentRootAccessingClosest"] = f"{percent_accessing_closest_by_letter.min():.2f}"
document_vars["MinPercentRootAccessingClosestLetter"] = percent_accessing_closest_by_letter.idxmin().split('.')[0].upper()
document_vars["MaxPercentRootAccessingClosest"] = f"{percent_accessing_closest_by_letter.max():.2f}"
document_vars["MaxPercentRootAccessingClosestLetter"] = percent_accessing_closest_by_letter.idxmax().split('.')[0].upper()

root_as112_prb_to_closest = root_closest.groupby("prb_id")["closest_distance"].min().reset_index().merge(as112_closest.groupby("prb_id")["closest_distance"].min().reset_index(), suffixes=['_root', '_as112'], on=['prb_id'])

document_vars["PercentPrbsCloserToASOneOneTwo"] = f"{(root_as112_prb_to_closest['closest_distance_root'] > root_as112_prb_to_closest['closest_distance_as112']).value_counts(normalize=True)[True]*100:.2f}"

document_vars["PercentOperatorsNoInflation"] = f"{(as112_closest.groupby('as112_org')['geo_inflation'].mean()==0).value_counts(normalize=True)[True]*100:.2f}"
document_vars["PercentOperatorsInflationGTThousand"] = f"{(as112_closest.groupby('as112_org')['geo_inflation'].mean()>1000).value_counts(normalize=True)[True]*100:.2f}"

################



####################################################################################################################################
#appendix code

#comparison of hostname.as112.arpa and hostname.as112.net

document_vars["NumPrbsArpaNet"] = ds1_concat.loc[ds1_concat["prb_id"].isin(net_concat["prb_id"])]["prb_id"].nunique()
num_prbs_arpa_net_v4 = ds1_v4.loc[ds1_v4["prb_id"].isin(net_v4["prb_id"])]["prb_id"].nunique()
num_prbs_arpa_net_v6 = ds1_v6.loc[ds1_v6["prb_id"].isin(net_v6["prb_id"])]["prb_id"].nunique()

arpa_net_merged_v4 = ds1_v4.merge(net_v4, on=['prb_id', 'server'], suffixes=['_arpa', '_net'])
arpa_net_merged_v6 = ds1_v6.merge(net_v6, on=['prb_id', 'server'], suffixes=['_arpa', '_net'])
res_merged = res_arpa.merge(res_net, on=['prb_id'], suffixes=['_arpa', '_net'])

document_vars["NumPrbsArpaNetDiffServerFour"] = arpa_net_merged_v4.query("server_id_arpa!=server_id_net")["prb_id"].nunique()
document_vars["PercentPrbsArpaNetDiffServerFour"] = f"{100*document_vars['NumPrbsArpaNetDiffServerFour']/num_prbs_arpa_net_v4:.2f}" 
diff_server_resolvers = res_merged.query("server_id_arpa!=server_id_net")
document_vars["PercentResolversArpaNetDiffServer"] = f"{100*diff_server_resolvers['prb_id'].nunique()/res_merged['prb_id'].nunique():.2f}"

document_vars["NumPrbsArpaNetDiffServerSix"] = arpa_net_merged_v6.query("server_id_arpa!=server_id_net")["prb_id"].nunique()
document_vars["PercentPrbsArpaNetDiffServerSix"] = f"{100*document_vars['NumPrbsArpaNetDiffServerSix']/num_prbs_arpa_net_v6:.2f}" 


arpa_net_diff4 = arpa_net_merged_v4.query("server_id_arpa != server_id_net")
arpa_net_diff6 = arpa_net_merged_v6.query("server_id_arpa != server_id_net")
document_vars["NumQueriesArpaNetDiffServerFour"] = len(arpa_net_diff4)
document_vars["NumQueriesArpaNetDiffServerSix"] = len(arpa_net_diff6)


same_org_same_loc4 = arpa_net_merged_v4.query("server_id_arpa!= server_id_net and as112_org_arpa == as112_org_net and lat_as112_arpa == lat_as112_net and lng_as112_arpa == lng_as112_net")
same_org_same_loc6 = arpa_net_merged_v6.query("server_id_arpa!= server_id_net and as112_org_arpa == as112_org_net and lat_as112_arpa == lat_as112_net and lng_as112_arpa == lng_as112_net")
document_vars["NumQueriesArpaNetDiffServerFourSameOrgLocation"] = len(same_org_same_loc4)
document_vars["NumQueriesArpaNetDiffServerSixSameOrgLocation"] =  len(same_org_same_loc6)

same_org_diff_loc4 = arpa_net_merged_v4.query("server_id_arpa!= server_id_net and as112_org_arpa == as112_org_net and (lat_as112_arpa != lat_as112_net or lng_as112_arpa != lng_as112_net)")
same_org_diff_loc6 = arpa_net_merged_v6.query("server_id_arpa!= server_id_net and as112_org_arpa == as112_org_net and (lat_as112_arpa != lat_as112_net or lng_as112_arpa != lng_as112_net)")


arpa_net_nix_cz_sk4 = arpa_net_merged_v4.query("as112_org_arpa=='NIX.SK' and as112_org_net=='NIX.CZ'")
arpa_net_nix_cz_sk6 = arpa_net_merged_v6.query("as112_org_arpa=='NIX.SK' and as112_org_net=='NIX.CZ'")


#same org, different location, + NIX.CZ/NIX.SK
document_vars["NumQueriesArpaNetDiffServerFourRelatedOrg"] = len(same_org_diff_loc4) + len(arpa_net_nix_cz_sk4)
document_vars["NumQueriesArpaNetDiffServerSixRelatedOrg"] = len(same_org_diff_loc6) + len(arpa_net_nix_cz_sk6)

explained4 = pd.concat([arpa_net_nix_cz_sk4, same_org_diff_loc4, same_org_same_loc4])
explained6 = pd.concat([arpa_net_nix_cz_sk6, same_org_diff_loc6, same_org_same_loc6])


#https://stackoverflow.com/questions/28901683/pandas-get-rows-which-are-not-in-other-dataframe
diff_arpa_net_unexplained4 = arpa_net_diff4.query("server_id_arpa != server_id_net and as112_org_arpa != as112_org_net and not (as112_org_arpa == 'NIX.SK' and as112_org_net == 'NIX.CZ')")
diff_arpa_net_unexplained6 = arpa_net_diff6.query("server_id_arpa != server_id_net and as112_org_arpa != as112_org_net and not (as112_org_arpa == 'NIX.SK' and as112_org_net == 'NIX.CZ')")
document_vars["NumQueriesArpaNetDiffServerFourUnexplained"] = len(diff_arpa_net_unexplained4)
document_vars["NumQueriesArpaNetDiffServerSixUnexplained"] = len(diff_arpa_net_unexplained6)

document_vars["NumPrbsArpaNetDiffServerFourUnexplained"] = diff_arpa_net_unexplained4["prb_id"].nunique()


arpa_comp_1 = pd.read_csv("dfs/hostname_arpa_compare_v4.csv", dtype={'prb_id':str}, keep_default_na=False, na_values=["None", "NaN", ""])
arpa_comp_2 = pd.read_csv("dfs/hostname_arpa_compare_v4_2.csv", dtype={'prb_id':str}, keep_default_na=False, na_values=["None", "NaN", ""])
net_comp_1 = pd.read_csv("dfs/hostname_net_compare_v4.csv", dtype={'prb_id':str}, keep_default_na=False, na_values=["None", "NaN", ""])
net_comp_2 = pd.read_csv("dfs/hostname_net_compare_v4_2.csv", dtype={'prb_id':str}, keep_default_na=False, na_values=["None", "NaN", ""])
arpa_net_comp_merged = arpa_comp_1.merge(arpa_comp_2, on=['prb_id', 'server'], suffixes=['_round1', '_round2']).merge(net_comp_1.merge(net_comp_2, on=['prb_id', 'server'], suffixes=['_round1', '_round2']), on=['prb_id', 'server'], suffixes=['_arpa', '_net'])

#only consider rows with probe in diff_arpa_net_unexplained4, that query the same server that gave inconsistent results for this probe before
arpa_net_comp_merged = arpa_net_comp_merged.merge(diff_arpa_net_unexplained4[["prb_id", "server"]], on=['prb_id', 'server'])
#for some reason there are duplicate rows in this df, not sure why...
arpa_net_comp_merged = arpa_net_comp_merged.drop_duplicates()

document_vars["NumPrbsArpaNetCompMerged"] = arpa_net_comp_merged["prb_id"].nunique()

#rows where the probe queries the same site for arpa and net both times, but different sites for different tlds
consistent = arpa_net_comp_merged.query("server_id_round1_arpa == server_id_round2_arpa and server_id_round1_net == server_id_round2_net and server_id_round1_net != server_id_round1_arpa and server_id_round2_net != server_id_round2_arpa")
#rows where the probe queries different sites for the two arpa measurements, or the same site for arpa and net
inconsistent = arpa_net_comp_merged.query("server_id_round1_arpa != server_id_round2_arpa or server_id_round1_net != server_id_round2_net  or server_id_round1_net == server_id_round1_arpa or  server_id_round2_net == server_id_round2_arpa")
#note that probes can be in the 'consistent' and 'inconsistent'  dataframes, since they query multiple nameservers!
consistent.loc[~consistent["prb_id"].isin(inconsistent["prb_id"])]["prb_id"].nunique()


#always inconsistent
document_vars["NumPrbsArpaNetCompDiffAlwaysInconsistent"] = inconsistent.loc[~inconsistent["prb_id"].isin(consistent["prb_id"])]["prb_id"].nunique()
document_vars["NumPrbsArpaNetCompDiffSometimesInconsistent"] = inconsistent.loc[inconsistent["prb_id"].isin(consistent["prb_id"])]["prb_id"].nunique()
#always consistent (so unexplained, no anycast flaps)
document_vars["NumPrbsArpaNetCompDiffUnexplained"]  = consistent.loc[~consistent["prb_id"].isin(inconsistent["prb_id"])]["prb_id"].nunique()


#########################


#probes accessing multiple AS112 instances
#basic stats
#just consider probes that queried all four nameservers in one address family
ds1_v4 = ds1_v4.loc[ds1_v4["prb_id"].isin(ds1_v4.groupby("prb_id")["ns_name"].nunique().reset_index().query("ns_name==4")["prb_id"])]
ds1_v6 = ds1_v6.loc[ds1_v6["prb_id"].isin(ds1_v6.groupby("prb_id")["ns_name"].nunique().reset_index().query("ns_name==4")["prb_id"])]
ds1_concat = pd.concat([ds1_v4, ds1_v6])
ds1 = ds1_v4.loc[ds1_v4["prb_id"].isin(ds1_v6["prb_id"])]

document_vars["PercentPrbsOneServerDSOneFour"] = f"{(ds1_v4.groupby('prb_id')['server_id'].nunique() == 1).value_counts(normalize=True)[True]*100:.2f}"
document_vars["PercentPrbsOneServerDSOneSix"] = f"{(ds1_v6.groupby('prb_id')['server_id'].nunique() == 1).value_counts(normalize=True)[True]*100:.2f}"
#!!concat or not??


diff4_prbs = (ds1_v4.groupby(["prb_id"])["server_id"].nunique() != 1).reset_index().query("server_id == True")["prb_id"]
net_diff4_prbs = (net_v4.groupby(["prb_id"])["server_id"].nunique() != 1).reset_index().query("server_id == True")["prb_id"]
diff4 = ds1_v4.loc[ds1_v4["prb_id"].isin(diff4_prbs)]
diff6_prbs = (ds1_v6.groupby(["prb_id"])["server_id"].nunique() != 1).reset_index().query("server_id == True")["prb_id"]
net_diff6_prbs = (net_v6.groupby(["prb_id"])["server_id"].nunique() != 1).reset_index().query("server_id == True")["prb_id"]
diff6 = ds1_v6.loc[ds1_v6["prb_id"].isin(diff6_prbs)]

same4_prbs = (ds1_v4.groupby(["prb_id"])["server_id"].nunique() == 1).reset_index().query("server_id == True")["prb_id"]
same4 = ds1_v4.loc[ds1_v4["prb_id"].isin(same4_prbs)]
same6_prbs = (ds1_v6.groupby(["prb_id"])["server_id"].nunique() == 1).reset_index().query("server_id == True")["prb_id"]
same6 = ds1_v6.loc[ds1_v6["prb_id"].isin(same6_prbs)]

document_vars["NumOriginalDiffFourPrbs"] = pd.concat([diff4_prbs, net_diff4_prbs]).nunique()
document_vars["NumOriginalDiffSixPrbs"] = pd.concat([diff6_prbs, net_diff6_prbs]).nunique() 

diff4_unique_server_and_org = diff4.groupby("prb_id")[["server_id", "as112_org"]].nunique().reset_index()
document_vars["NumPrbsDiffFourDistinctOrgs"] = f"{100*(diff4_unique_server_and_org['server_id'] == diff4_unique_server_and_org['as112_org']).value_counts(normalize=True)[True]:.2f}"
diff6_unique_server_and_org = diff6.groupby("prb_id")[["server_id", "as112_org"]].nunique().reset_index()
document_vars["NumPrbsDiffSixDistinctOrgs"] = f"{100*(diff6_unique_server_and_org['server_id'] == diff6_unique_server_and_org['as112_org']).value_counts(normalize=True)[True]:.2f}"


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


no_dname_server_ids = pd.concat([ds1_concat, net_concat]).groupby("server_id")["ns_name"].apply(list).apply(lambda l: "blackhole.as112.arpa" in l).reset_index().query("ns_name==False")["server_id"] 

diff4_partition_table = diff4.replace(name_replacements).groupby(["prb_id"])[["server_id", "ns_name"]].apply(lambda row:get_partitions(row, "server_id")).reset_index().rename(columns={0:"partition"})
diff4_partition_table["partition"] = diff4_partition_table["partition"].apply(str).apply(lambda p: p.replace("'", ""))
diff4_partitions = diff4_partition_table["partition"].value_counts().reset_index().rename(columns={0:"partition"}).rename(columns={0:"partition"})
diff4_partitions_normalized = diff4_partition_table["partition"].value_counts(normalize=True).reset_index().rename(columns={0:"partition"})

diff6_partition_table = diff6.replace(name_replacements).groupby(["prb_id"])[["server_id", "ns_name"]].apply(lambda row:get_partitions(row, "server_id")).reset_index().rename(columns={0:"partition"})
diff6_partition_table["partition"] = diff6_partition_table["partition"].apply(str).apply(lambda p: p.replace("'", ""))
diff6_partitions = diff6_partition_table["partition"].value_counts().reset_index().rename(columns={0:"partition"}).rename(columns={0:"partition"})
diff6_partitions_normalized = diff6_partition_table["partition"].value_counts(normalize=True).reset_index().rename(columns={0:"partition"})

blackhole_arpa_is_different = "[[b-1, b-2, prisoner], [b-as112]]"

v4_blackhole_server_id_probes = diff4_partition_table.query(f"partition=='{blackhole_arpa_is_different}'")["prb_id"]
v6_blackhole_server_id_probes = diff6_partition_table.query(f"partition=='{blackhole_arpa_is_different}'")["prb_id"]

#get the server IDs queried by the probes in v4_blackhole_server_id_probes (diff4["server_id"].isin(diff4.loc[diff4["prb_id"].isin(v4_blackhole_server_id_probes))
#of the resulting diff4, only select rows without blackhole.as112.arpa and get the server IDs
v4_blackhole_server_id_probes_server_1 = diff4.loc[diff4["server_id"].isin(diff4.loc[diff4["prb_id"].isin(v4_blackhole_server_id_probes)].query("ns_name!='blackhole.as112.arpa'")["server_id"])]["server_id"].reset_index()
#check in the data from *all* hostname.as112.arpa and hostname.as112.net queries to see if these server IDs ever responded to a query sent to blackhole.as112.arpa. Get the server IDs that NEVER responded to such a query -- they likely don't implement DNAME
v4_blackhole_server_id_probes_server_1_no_dname = v4_blackhole_server_id_probes_server_1.loc[v4_blackhole_server_id_probes_server_1["server_id"].isin(no_dname_server_ids)]["server_id"]
#of the probes that queried server 1 for blackhole-1, blackhole2 and prisoner and another server for blackhole.as112.arpa, get those that queried servers in v4_blackhole_server_id_probes_server_1_no_dname (i.e. servers that don't implement DNAME) for blackhole-1, blackhole-2 and prisoner 
#those are the probes that likely queried multiple servers because of a lack of DNAME
no_dname_probes_same_dd_servers_v4 = diff4.loc[diff4["prb_id"].isin(v4_blackhole_server_id_probes) & (diff4["ns_name"] != "blackhole.as112.arpa") & diff4["server_id"].isin(v4_blackhole_server_id_probes_server_1_no_dname)]["prb_id"]
document_vars["NumPrbsvFourBlackholeServerIDPartitionNoDNAME"] = no_dname_probes_same_dd_servers_v4.nunique()

#same as above, for IPv6
v6_blackhole_server_id_probes_server_1 = diff6.loc[diff6["server_id"].isin(diff6.loc[diff6["prb_id"].isin(v6_blackhole_server_id_probes)].query("ns_name!='blackhole.as112.arpa'")["server_id"])]["server_id"].reset_index()
v6_blackhole_server_id_probes_server_1_no_dname = v6_blackhole_server_id_probes_server_1.loc[v6_blackhole_server_id_probes_server_1["server_id"].isin(no_dname_server_ids)]["server_id"]
no_dname_probes_same_dd_servers_v6 = diff6.loc[diff6["prb_id"].isin(v6_blackhole_server_id_probes) & (diff6["ns_name"] != "blackhole.as112.arpa") & diff6["server_id"].isin(v6_blackhole_server_id_probes_server_1_no_dname)]["prb_id"]
document_vars["NumPrbsvSixBlackholeServerIDPartitionNoDNAME"] = no_dname_probes_same_dd_servers_v6.nunique()


#how many probes query at least one DNAME-enabled instance in one of their direct delegation queries?
diff4_dd = diff4.query("ns_name=='prisoner.iana.org' or ns_name=='blackhole-1.iana.org' or ns_name=='blackhole-2.iana.org'")
probes_v4_dd_query_to_dname_enabled = diff4_dd.loc[~diff4_dd["server_id"].isin(no_dname_server_ids)]["prb_id"]
document_vars["NumPrbsvFourDirectDelegationDNAMEEnabled"] = probes_v4_dd_query_to_dname_enabled.nunique()
diff6_dd = diff6.query("ns_name=='prisoner.iana.org' or ns_name=='blackhole-1.iana.org' or ns_name=='blackhole-2.iana.org'")
probes_v6_dd_query_to_dname_enabled = diff6_dd.loc[~diff6_dd["server_id"].isin(no_dname_server_ids)]["prb_id"]
document_vars["NumPrbsvSixDirectDelegationDNAMEEnabled"] = probes_v6_dd_query_to_dname_enabled.nunique()


#anycast flaps
diff4_repeat = pd.read_csv("dfs/hostname_arpa_v4_repeat.csv", keep_default_na=False, na_values=["None", "NaN", ""], dtype={"prb_id":str})
diff6_repeat = pd.read_csv("dfs/hostname_arpa_v6_repeat.csv", keep_default_na=False, na_values=["None", "NaN", ""], dtype={"prb_id":str})

#just pretend that we didn't do the repeat dns measurements for the probes where the difference is because of DNAME
diff4_repeat = diff4_repeat.loc[diff4_repeat["prb_id"].isin(probes_v4_dd_query_to_dname_enabled)]
diff6_repeat = diff6_repeat.loc[diff6_repeat["prb_id"].isin(probes_v6_dd_query_to_dname_enabled)]

document_vars["NumPrbsDiffFourRepeat"] = diff4_repeat["prb_id"].nunique()
document_vars["NumPrbsDiffSixRepeat"] = diff6_repeat["prb_id"].nunique()

document_vars["NumPrbsDiffFourRepeatMultServer"] = (diff4_repeat.groupby(["prb_id"])["server_id"].nunique() != 1).reset_index().query("server_id==True")["prb_id"].nunique()
document_vars["NumPrbsDiffSixRepeatMultServer"] = (diff6_repeat.groupby(["prb_id"])["server_id"].nunique() != 1).reset_index().query("server_id==True")["prb_id"].nunique()

document_vars["NumPrbsDiffFourRepeatNoMultServer"] = (diff4_repeat.groupby(["prb_id"])["server_id"].nunique() == 1).reset_index().query("server_id==True")["prb_id"].nunique()
assert document_vars["NumPrbsDiffFourRepeatNoMultServer"] == document_vars["NumPrbsDiffFourRepeat"] - document_vars["NumPrbsDiffFourRepeatMultServer"]
document_vars["NumPrbsDiffSixRepeatNoMultServer"] = (diff6_repeat.groupby(["prb_id"])["server_id"].nunique() == 1).reset_index().query("server_id==True")["prb_id"].nunique()
assert document_vars["NumPrbsDiffSixRepeatNoMultServer"] == document_vars["NumPrbsDiffSixRepeat"] - document_vars["NumPrbsDiffSixRepeatMultServer"]

diff4_repeat_mult_server_probes = (diff4_repeat.groupby(["prb_id"])["server_id"].nunique() != 1).reset_index().query("server_id == True")["prb_id"]
diff4_repeat_mult_server = diff4_repeat.loc[diff4_repeat["prb_id"].isin(diff4_repeat_mult_server_probes)]

diff6_repeat_mult_server_probes = (diff6_repeat.groupby(["prb_id"])["server_id"].nunique() != 1).reset_index().query("server_id == True")["prb_id"]
diff6_repeat_mult_server = diff6_repeat.loc[diff6_repeat["prb_id"].isin(diff6_repeat_mult_server_probes)]

document_vars["NumPrbsDiffFourRepeatMultServerDifferent"] = diff4.merge(diff4_repeat_mult_server, on=['prb_id', 'ns_name'], suffixes=['_old', '_new']).query("server_id_old != server_id_new")["prb_id"].nunique()
document_vars["NumPrbsDiffSixRepeatMultServerDifferent"] = diff6.merge(diff6_repeat_mult_server, on=['prb_id', 'ns_name'], suffixes=['_old', '_new']).query("server_id_old != server_id_new")["prb_id"].nunique()

document_vars["NumPrbsDiffFourAnycastFlaps"] = document_vars["NumPrbsDiffFourRepeatNoMultServer"] +  document_vars["NumPrbsDiffFourRepeatMultServerDifferent"]
document_vars["NumPrbsDiffSixAnycastFlaps"] = document_vars["NumPrbsDiffSixRepeatNoMultServer"] +  document_vars["NumPrbsDiffSixRepeatMultServerDifferent"]


diff4_repeat_consistent_probes = diff4_repeat.loc[diff4_repeat["prb_id"].isin(diff4.merge(diff4_repeat_mult_server, on=['prb_id', 'ns_name'], suffixes=['_old', '_new']).query("server_id_old == server_id_new").groupby("prb_id")["ns_name"].nunique().reset_index().query("ns_name==4")["prb_id"])]["prb_id"]

diff4_repeat_mult_server_consistent = diff4_repeat.loc[diff4_repeat["prb_id"].isin(diff4_repeat_consistent_probes)] 

diff6_repeat_consistent_probes = diff6_repeat.loc[diff6_repeat["prb_id"].isin(diff6.merge(diff6_repeat_mult_server, on=['prb_id', 'ns_name'], suffixes=['_old', '_new']).query("server_id_old == server_id_new").groupby("prb_id")["ns_name"].nunique().reset_index().query("ns_name==4")["prb_id"])]["prb_id"]

diff6_repeat_mult_server_consistent = diff6_repeat.loc[diff6_repeat["prb_id"].isin(diff6_repeat_consistent_probes)] 


#Routing issues
diff4_tr = pd.read_csv("dfs/diff4_traceroutes.csv", dtype={"prb_id":str})
diff6_tr = pd.read_csv("dfs/diff6_traceroutes.csv", dtype={"prb_id":str})

diff4_merged = diff4_tr.merge(diff4_repeat_mult_server_consistent, on=['prb_id', 'server', 'ns_name'], how='inner')
diff6_merged = diff6_tr.merge(diff6_repeat_mult_server_consistent, on=['prb_id', 'server', 'ns_name'], how='inner')


diff_tr_4_missing_probes = diff4_repeat_mult_server_consistent.loc[~diff4_repeat_mult_server_consistent["prb_id"].isin(diff4_merged["prb_id"])]["prb_id"].nunique()
diff_tr_6_missing_probes = diff6_repeat_mult_server_consistent.loc[~diff6_repeat_mult_server_consistent["prb_id"].isin(diff6_merged["prb_id"])]["prb_id"].nunique()

#set up traceroute columns - maybe move this to parse_traceroutes
#these are stored as space separated string in the csv, turn them into a list here
diff4_merged["asns_list"] = diff4_merged["asns"].apply(lambda p:p.split(" "))
diff4_merged["as_path_list"] = diff4_merged["as_path"].apply(lambda p:p.split(" "))
diff4_merged["hops_list"] = diff4_merged["hops"].apply(lambda p:p.split(" "))
diff6_merged["asns_list"] = diff6_merged["asns"].apply(lambda p:p.split(" "))
diff6_merged["as_path_list"] = diff6_merged["as_path"].apply(lambda p:p.split(" "))
diff6_merged["hops_list"] = diff6_merged["hops"].apply(lambda p:p.split(" "))
#when comparing the paths, need to obviously leave out the final hop. converting it back to a string because pandas can compare those for equality
diff4_merged["hops_without_final"] = diff4_merged["hops_list"].apply(lambda l:l[:-1]).apply(lambda l:" ".join(l))
diff6_merged["hops_without_final"] = diff6_merged["hops_list"].apply(lambda l:l[:-1]).apply(lambda l:" ".join(l))
diff4_merged["subnet_path"] = diff4_merged["hops_list"].apply(lambda hops: [str(ipaddress.ip_network(f"{h}/24", strict=False)) if h != "***" else h for h in hops])
diff6_merged["subnet_path"] = diff6_merged["hops_list"].apply(lambda hops: [str(ipaddress.ip_network(f"{h}/48", strict=False)) if h != "***" else h for h in hops])
diff4_merged["subnet_path_without_final"] = diff4_merged["subnet_path"].apply(lambda l:l[:-1]).apply(lambda l:" ".join(l))
diff6_merged["subnet_path_without_final"] = diff6_merged["subnet_path"].apply(lambda l:l[:-1]).apply(lambda l:" ".join(l))
def get_as_before_112(as_path):
    for asn in as_path[::-1]:
        if asn != "*" and asn != "112":
            return asn
    return None
diff4_merged["as_before_112"] = diff4_merged["as_path_list"].apply(get_as_before_112)
diff6_merged["as_before_112"] = diff6_merged["as_path_list"].apply(get_as_before_112)
#end traceroute stuff

diff4_merged_partition_table = plotting.utils.make_partition_table.make_partition_table(diff4_merged) 
diff6_merged_partition_table = plotting.utils.make_partition_table.make_partition_table(diff6_merged) 

diff4_merged_consistent_blackhole_partition_probes = diff4_merged_partition_table.query(f"partition_server_id=='{blackhole_arpa_is_different}'")["prb_id"]
diff6_merged_consistent_blackhole_partition_probes = diff6_merged_partition_table.query(f"partition_server_id=='{blackhole_arpa_is_different}'")["prb_id"]
document_vars["DiffFourConsistentBlackholePartitionNoDNAMEExplanation"] = diff4_merged_consistent_blackhole_partition_probes.nunique()
document_vars["DiffSixConsistentBlackholePartitionNoDNAMEExplanation"] = diff6_merged_consistent_blackhole_partition_probes.nunique()


document_vars["NumPrbsRepeatFourBlackholePartitionASOrigin"] = diff4_merged_partition_table.query(f"partition_server_id=='{blackhole_arpa_is_different}' and partition_as_before_112=='{blackhole_arpa_is_different}'")["prb_id"].nunique()
document_vars["NumPrbsRepeatSixBlackholePartitionASOrigin"] = diff6_merged_partition_table.query(f"partition_server_id=='{blackhole_arpa_is_different}' and partition_as_before_112=='{blackhole_arpa_is_different}'")["prb_id"].nunique()



#####################


with open("papers/document_vars.tex", 'w') as f:
    for varname, val in document_vars.items():
        #avoid having to escape {
        to_write = "\\newcommand{\\"+varname+"}{"+str(val)+"}\n"
        f.write(to_write)
