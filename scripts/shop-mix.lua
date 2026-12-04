-- wrk script: weighted mix of the shop scenarios, variables and customers drawn at random.
--
--   SHOP_QUERIES=queries/shop wrk -t2 -c16 -d20s --latency -s scripts/shop-mix.lua http://127.0.0.1:8082
--
-- Every thread has a fixed seed: all variants get the same sequence of requests per thread.

local dir = os.getenv("SHOP_QUERIES") or "queries/shop"

local materials = {"Aluminium", "Carbon", "Steel", "Wooden", "Leather", "Cotton", "Ceramic", "Glass", "Rubber", "Titanium"}
local kinds = {"case", "bracket", "cable", "panel", "frame", "handle", "cover", "adapter", "mount", "sensor"}
local sorts = {"RATING", "PRICE_ASC", "PRICE_DESC", "NEWEST"}

-- log-uniform over the 5000 products: a few of them get most of the traffic
local function product()
    return math.floor(math.exp(math.random() * math.log(5000)))
end

-- returns the variables as JSON and the signed-in customer (or nil)
local scenarios = {
    {name = "listing", weight = 30, operation = "Listing", variables = function()
        return string.format('{"category":"%d","first":24,"offset":%d,"sort":"%s"}', math.random(11, 60), 24 * math.random(0, 2), sorts[math.random(#sorts)]), nil
    end},
    {name = "product", weight = 25, operation = "ProductPage", variables = function()
        return string.format('{"id":"%d"}', product()), nil
    end},
    {name = "home", weight = 15, operation = "Home", variables = function()
        -- a third of the visitors is signed in
        if math.random(3) == 1 then
            return "{}", math.random(1, 1500)
        end
        return "{}", nil
    end},
    {name = "search", weight = 10, operation = "Search", variables = function()
        local pick = math.random(3)
        local term
        if pick == 1 then
            term = materials[math.random(#materials)]
        elseif pick == 2 then
            term = kinds[math.random(#kinds)]
        else
            term = materials[math.random(#materials)] .. " " .. kinds[math.random(#kinds)]
        end
        return string.format('{"term":"%s"}', term), nil
    end},
    {name = "account", weight = 10, operation = "Account", variables = function()
        return "{}", math.random(1, 1000)
    end},
    {name = "cart-add", weight = 5, operation = "AddToCart", variables = function()
        return string.format('{"product":"%d","quantity":%d}', product(), math.random(1, 3)), math.random(1001, 1500)
    end},
    {name = "checkout", weight = 5, operation = "Checkout", variables = function()
        local lines = {}
        for i = 1, math.random(1, 3) do
            lines[i] = string.format('{"productId":"%d","quantity":%d}', product(), math.random(1, 2))
        end
        return '{"input":{"lines":[' .. table.concat(lines, ",") .. "]}}", math.random(1501, 2000)
    end},
}

local function quote(text)
    local escaped = text:gsub('[%c"\\]', function(c)
        if c == '"' then return '\\"' end
        if c == "\\" then return "\\\\" end
        if c == "\n" then return "\\n" end
        return string.format("\\u%04x", c:byte())
    end)
    return '"' .. escaped .. '"'
end

local total = 0
for _, scenario in ipairs(scenarios) do
    local file = assert(io.open(dir .. "/" .. scenario.name .. ".graphql", "rb"))
    scenario.prefix = '{"operationName":"' .. scenario.operation .. '","query":' .. quote(file:read("*all")) .. ',"variables":'
    file:close()
    total = total + scenario.weight
end

local threads = {}
local headers = {["Content-Type"] = "application/json"}

function setup(thread)
    thread:set("id", #threads + 1)
    table.insert(threads, thread)
end

function init(args)
    math.randomseed(4711 * id)
    responses = 0
    errors = 0
end

function request()
    local pick = math.random(total)
    for _, scenario in ipairs(scenarios) do
        pick = pick - scenario.weight
        if pick <= 0 then
            local variables, customer = scenario.variables()
            headers["X-Customer-Id"] = customer and tostring(customer) or nil
            return wrk.format("POST", "/graphql/", headers, scenario.prefix .. variables .. "}")
        end
    end
end

function response(status, _, body)
    responses = responses + 1
    if status ~= 200 or body:find('"errors"', 1, true) then
        errors = errors + 1
    end
end

function done()
    local responses, errors = 0, 0
    for _, thread in ipairs(threads) do
        responses = responses + thread:get("responses")
        errors = errors + thread:get("errors")
    end
    io.write(string.format("GraphQL responses: %d, with errors: %d\n", responses, errors))
end
