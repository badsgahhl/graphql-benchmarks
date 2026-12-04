-- wrk script: POST a JSON GraphQL body (path of the body file in BENCH_BODY)
local f = assert(io.open(os.getenv("BENCH_BODY"), "rb"))
wrk.body = f:read("*all")
f:close()
wrk.method = "POST"
wrk.headers["Content-Type"] = "application/json"
