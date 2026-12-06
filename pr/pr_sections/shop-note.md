What this shows: waiting for the backends is a quarter to two thirds of the wall time of these requests,
the rest is PHP, and there the gain stays visible. CPU per request -6 to -10 %, wall time -4 to -9 %, peak
heap -29 to -41 %; with the document cache CPU -20 to -27 %. The mix runs 8 % faster, 21 % with the document
cache. With OPcache alone the picture is the same (CPU -8 to -11 %, mix +8 % / +15 %). The variables change
with every request: the document cache is keyed by the document, not by the request.
