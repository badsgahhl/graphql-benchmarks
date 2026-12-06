What this shows: waiting for the backends is a quarter to two thirds of the wall time of these requests,
the rest is PHP, and there the gain stays visible. CPU per request -8 to -10 %, wall time -5 to -8 %, peak
heap -29 to -40 %; with the document cache CPU -20 to -27 %. The mix runs 10 % faster, 20 % with the document
cache. With OPcache alone the picture is the same (CPU -7 to -10 %, mix +10 % / +23 %). The variables change
with every request: the document cache is keyed by the document, not by the request.
