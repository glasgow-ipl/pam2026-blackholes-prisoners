# MEASUREMENT SCRIPTS

- `download_censys_data.py`: download data from censys.io. Requires an access token.
- `get_all_probes.py`: helper scripts to download the IDs of all available probes.
- `get_diff_arpa_net_prbs.py`: get the probes that reach different sites in queries to hostname.as112.arpa and hostname.as112.net.
- `get_multi_server_prbs.py`: get the probes that reach different sites when querying the four nameservers.
- `get_traceroute_probes.py`: get the probes that will do the traceroute to blackhole-1.iana.org.
- `query_all_probes.py`: general purpose querying script, sends query to specified target using the values in the command line arguments. Can be re-run multiple times to re-try missing probes.
- `open_resolver_scan/src/main.rs`: Rust program that sends `hostname.as112.arpa` or `hostname.as112.net` query to the resolver specified in the command line argument (target current needs to be specified in the program code itself).
- `open_resolver_scan/send_queries.sh`: Script that runs the `open_resolver_scan` on every IP address in `datasets/censys_target_ips.txt`, and captures the DNS traffic with tcpdump. Writes the tcpdump output to `data/resolver_scan/open_resolver_scan.pcap` and `data/resolver_scan/open_resolver_scan.json`. 
