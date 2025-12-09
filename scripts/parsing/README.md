# PARSE JSON FILES INTO DATAFRAMES (PLUS HELPER SCRIPTS)

- `concat_dfs.py`: concatenates two dataframes, given as cmd line args. Exists so that the Makefile can do this.
- `extract_hostname_arpa_loc.py`: geolocates AS112 and root servers, based on the answers. Uses `datasets/hostname_arpa_locations.csv`, `datasets/hostname_net_locations.csv`, `datasets/iata-icao.csv`, `datasets/prb_to_coords.csv`, `datasets/prb_to_asn.csv`, `datasets/root_server_locations`.
- `find_closest_instance.py`: For each probe, get the geographically closest server in each deployment (AS112 and eaach root letter). Creates `dfs/prb_to_closest_instance.csv`. This is a separate dataframe because this computation takes a long time.
- `get_ixps_from_website.py`: parse the IXP table on as112.net
- `get_operators_from_website.py`: parse the operators table on as112.net
- `make_all_as112_concat.py`: create `dfs/all_as112_concat.py` (similar to `concat_dfs.py`, but does some additional things).
- `org_on_website_not_found.py`: determine which operators listed on the website were not found.
- `parse_censys_download.py`: parse the download from cenys.io into a dataframe.
- `parse_hostname_arpa.py`: parse the RIPE Atlas hostname.as112.arpa/hostname.as112.net measurements.
- `parse_resolver_scan.py`: like `parse_hostname_arpa.py`, but for the open resolver measurements.
- `parse_root_measurements.py`: parse the root CHAOS TXT hostname.bind measurements.
- `parse_traceroutes.py`: parse traceroutes. 
- `util_parse_dns.py`: utility functions to do most of the DNS parsing.
