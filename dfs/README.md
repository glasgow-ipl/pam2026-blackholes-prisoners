# PANDAS DATAFRAMES

Created from the `data` -- see Makefile for more information on how they were generated.
This list just contains a brief description of the meaning/usage of the files.

- `all_as112_concat.csv`: resolver and RIPE Atlas AS112 detection measurement. This is used for most of the analysis.
- `as112_to_closest_instance.csv`: table of VPs and their closest AS112 site, with distances in km.
- `censys_download.csv`: data from the Censys download.
- `diff4_traceroutes.csv`, `diff6_traceroutes.csv`: traceroutes to all AS112 nameservers, for the probes that query several sites (see Appendix C). 
- `ds1_hostname_arpa_concat.csv`: RIPE Atlas hostname.as112.arpa measurements to all 4 nameservers (non-recursive), in IPv4 and IPv6
- `ds1_hostname_arpa_v4.csv`: RIPE Atlas hostname.as112.arpa to all 4 nameservers (non-recursive), in IPv4
- `ds1_hostname_arpa_v4_full.csv`: like `ds1_hostname_arpa_v4.csv`, but including bogus/empty/excluded responses
- `ds1_hostname_arpa_v6.csv`: RIPE Atlas hostname.as112.arpa to all 4 nameservers (non-recursive), in IPv6
- `ds1_hostname_arpa_v6_full.csv`: like `ds1_hostname_arpa_v6.csv`, but including bogus/empty/excluded responses
- `hostname_arpa_compare_v4_2.csv`, `hostname_arpa_compare_v4_2_full.csv`, `hostname_arpa_compare_v4.csv`, `hostname_arpa_compare_v4_full.csv`, `hostname_net_compare_v4_2.csv`, `hostname_net_compare_v4_2_full.csv`, `hostname_net_compare_v4.csv`, `hostname_net_compare_v4_full.csv`: repeated queries to hostname.as112.arpa/hostname.as112.net, for probes that get differing responses (see Appendix B)
- `hostname_arpa_v4_recursive.csv`, `hostname_arpa_v6_recursive.csv`: RIPE Atlas hostname.as112.arpa RECURSIVE measurements
- `hostname_arpa_v4_recursive_full.csv`, `hostname_arpa_v6_recursive_full.csv`: like `hostname_arpa_v4_recursive.csv`/`hostname_arpa_v6_recursive.csv`, but including bogus/empty/excluded responses
- `hostname_arpa_v4_repeat.csv`, `hostname_arpa_v4_repeat_full.csv`, `hostname_arpa_v6_repeat.csv`, `hostname_arpa_v6_repeat_full.csv`: repeat RIPE Atlas hostname.as112.arpa measurements for probes that query several sites (see Appendix C).
- `hostname_net_concat.csv`:  RIPE Atlas hostname.as112.net measurements to all 4 nameservers (non-recursive), in IPv4 and IPv6
- `hostname_net_v4.csv`: RIPE Atlas hostname.as112.net to all 4 nameservers (non-recursive), in IPv4
- `hostname_net_v6.csv`: RIPE Atlas hostname.as112.net to all 4 nameservers (non-recursive), in IPv6
- `hostname_net_v4_full.csv`: like `hostname_net_v4.csv`, but including bogus/empty/excluded responses
- `hostname_net_v6_full.csv`: like `hostname_net_v6.csv`, but including bogus/empty/excluded responses
- `hostname_net_v4_recursive.csv`, `hostname_net_v6_recursive.csv`: RIPE Atlas hostname.as112.net RECURSIVE measurements
- `hostname_net_v4_recursive_full.csv`, `hostname_net_v6_recursive_full.csv`: like `hostname_net_v4_recursive.csv`, `hostname_net_v6_recursive.csv`, but including bogus/empty/excluded responses
- `on_website_not_found_org.csv`: operators/sites on as112.net that were not detected
- `open_resolver_scan_anonymised_arpa.csv`: open resolver scan to hostname.as112.arpa, but with addresses replaced with hashes
- `open_resolver_scan_anonymised_arpa_full.csv`: like `open_resolver_anonymised_arpa.csv`, but includes bogus/empty/excluded responses
- `open_resolver_scan_anonymised_net.csv`:  open resolver scan to hostname.as112.net, but with addresses replaced with hashes
- `open_resolver_scan_anonymised_net_full.csv`: like `open_resolver_anonymised_net.csv`, but includes bogus/empty/excluded responses
- `open_resolver_scan_full_anonymised.csv`: concatenation of the two open resolver "full" DFs
- `recursive_concat.csv`: concatenation of `hostname_{arpa,net}_{v4,v6}.csv` 
- `ripe_as112_concat.csv`: concatenation of `ds1_hostname_arpa_{v4,v6}.csv` and `hostname_net_{v4,v6}.csv`
- `root_hostname_bind_concat.csv`: concatenation of `root_hostname_bind_{v4,v6}.csv`.
- `root_hostname_bind_v4.csv`: built in IPv4 CHAOS TXT hostname.bind queries to all root servers
- `root_hostname_bind_v4_full.csv`: like `root_hostname_bind_v4.csv`, but including bogus/empty/excluded responses
- `root_hostname_bind_v6.csv`: built in IPv6 CHAOS TXT hostname.bind queries to all root servers
- `root_hostname_bind_v6_full.csv`: like `root_hostname_bind_v6.csv`, but including bogus/empty/excluded responses
- `root_to_closest_instance.csv`: table of VPs and their closest root site of each letter, with distances in km
- `traceroute_blackhole_1_concat.csv`: concat of `traceroutes_blackhole_1_v4.csv` and `traceroutes_blackhole_1_v6.csv`
- `traceroute_blackhole_1_v4.csv`: IPv4 traceroutes to blackhole-1.iana.org
- `traceroute_blackhole_1_v6.csv`: IPv6 traceroutes to blackhole-1.iana.org
