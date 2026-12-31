[out:json][timeout:120];
(node["highway"~"^(crossing|street_lamp|bus_stop)$"](47.472,18.925,47.535,19.088);
node["amenity"~"^(bench|waste_basket|fountain|bicycle_parking)$"](47.472,18.925,47.535,19.088);
node["barrier"="bollard"](47.472,18.925,47.535,19.088);
node["railway"="tram_stop"](47.472,18.925,47.535,19.088);
node["historic"~"^(memorial|monument)$"]["memorial"~"statue|bust"](47.472,18.925,47.535,19.088);
node["tourism"="artwork"]["artwork_type"="statue"](47.472,18.925,47.535,19.088);
way["barrier"~"^(fence|wall|hedge|retaining_wall|city_wall)$"](47.472,18.925,47.535,19.088););
out tags geom;
