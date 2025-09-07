-- Unique parameter table (0..200; pick one not used elsewhere)
local PARAM_TABLE_KEY    = 100
local PARAM_TABLE_PREFIX = "SID_"
local PARAM_COUNT        = 4     -- we add 4 params below

-- Try to create the table (true on first install, false on reload)
local created = param:add_table(PARAM_TABLE_KEY, PARAM_TABLE_PREFIX, PARAM_COUNT)
if created then
  assert(param:add_param(PARAM_TABLE_KEY, 1, 'TYPE',     0),  "failed to add SID_TYPE")
  assert(param:add_param(PARAM_TABLE_KEY, 2, 'DONE',     0),  "failed to add SID_DONE")
  assert(param:add_param(PARAM_TABLE_KEY, 3, 'DE_RANGE', 10), "failed to add SID_DE_RANGE")
  assert(param:add_param(PARAM_TABLE_KEY, 4, 'DE_BOUND',  5), "failed to add SID_DE_BOUND")
else
  -- NOTE: if this table was previously created with too-small PARAM_COUNT,
  -- you cannot add more params to it. Use a different PARAM_TABLE_KEY or reset params.
end

-- Parameter handles
local SID_TYPE = Parameter()
SID_TYPE:init("SID_TYPE")

local SID_DONE = Parameter()
SID_DONE:init("SID_DONE")

local SID_DE_RANGE = Parameter()
SID_DE_RANGE:init("SID_DE_RANGE")

local SID_DE_BOUND = Parameter()
SID_DE_BOUND:init("SID_DE_BOUND")

-- Last seen values (simple table literal; be sure commas are present on each line)
local last = {
  SID_TYPE     = SID_TYPE:get(),
  SID_DONE     = SID_DONE:get(),
  SID_DE_RANGE = SID_DE_RANGE:get(),
  SID_DE_BOUND = SID_DE_BOUND:get()
}

-- Severity
local SEV_INFO = 6  -- MAV_SEVERITY_INFO

local function notify(name, oldv, newv)
  gcs:send_text(SEV_INFO, string.format("SID_%s changed: %s -> %s", name, tostring(oldv), tostring(newv)))
  -- gcs:send_named_float("SID_"..name, tonumber(newv) or 0.0) -- optional float stream
end
