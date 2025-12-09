# DATASETS 

Datasets are auxiliary files for the analysis. These are the files that are included in the repo. Other datasets need to be named manually in the Makefile, and some need to be created manually (see Makefile and main README).


- `as_to_name.csv`: AS number to name mapping, based on https://bgp.potaroo.net/cidr/autnums.html
- `coord_cache.csv`: maps coordinates to distances to speed up calcuations. Currently empty.
- `country_to_region.csv`: mapping countries to UN sub-regions, source: https://unstats.un.org/unsd/methodology/m49/overview (can't download using curl)
- `exchange_to_operator_name.csv`: IXPs where the operator name and the name on the website are different (manually generated)
- `iata-icao.csv`: IATA airport code, their location, region and country. **Manually edited** at the end, to add metro codes and other locations. Source: https://github.com/ip2location/ip2location-iata-icao/blob/master/iata-icao.csv
- `surface_area.csv`: country surface area from World Bank (see Makefile)
