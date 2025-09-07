-- Define a unique parameter table
local PARAM_TABLE_KEY = 100               -- pick a free key between 0–200
assert(param:add_table(PARAM_TABLE_KEY, "SID_", 2), "failed to add parameter table")

--[[
SID_TYPE: integer used for parameter set up for tests
- 1 Frequency sweep with roll
- 2 Double with roll
- 3 FS with pitch
- 4 Double with pitch
- 5 Frequency sweep with yaw
- 6 Double with yaw

SID_DONE:
- 0 Not done
- 1 In progress
- 2 Done 
--]]
assert(param:add_param(PARAM_TABLE_KEY, 1, 'TYPE', 0), "failed to add SID_TYPE")
assert(param:add_param(PARAM_TABLE_KEY, 2, 'DONE', 0), "failed to add SID_DONE")
-- This is stupid but adding the source parameter range as well in here
assert(param:add_param(PARAM_TABLE_KEY, 3, 'DE_RANGE', 10), "failed to add SID_DE_RANGE")
assert(param:add_param(PARAM_TABLE_KEY, 4, 'DE_BOUND', 5), "failed to add SID_DE_BOUND")
-- ---- Parameter handles ----
local SID_TYPE = Parameter()
SID_TYPE:init("SID_TYPE")

local SID_DONE = Parameter()
SID_DONE:init("SID_DONE")

local SID_DE_RANGE = Parameter()
SID_DE_RANGE:init("SID_DE_RANGE")

local SID_DE_BOUND = Parameter()
SID_DE_BOUND:init("SID_DE_BOUND")

-- ---- State (last seen values) ----
local last = {
  SID_TYPE = SID_TYPE:get(),
  SID_DONE = SID_DONE:get()
  SID_DE_RANGE = SID_DE_RANGE:get(),
  SID_DE_BOUND = SID_DE_BOUND:get()
}

-- severity: 6 = MAV_SEVERITY_INFO
local SEV_INFO = 6

local function notify(name, oldv, newv)
  gcs:send_text(SEV_INFO, string.format("SID_%s changed: %s -> %s", name, tostring(oldv), tostring(newv)))
  -- gcs:send_named_float("SID_"..name, tonumber(newv) or 0.0)
end

-- Polling period (milliseconds)
local PERIOD_MS = 250  -- 4 Hz; adjust as needed

local function update()
  -- Read current values
  local cur_type = SID_TYPE:get()
  local cur_done = SID_DONE:get()
  local cur_de_range = SID_DE_RANGE:get()
  local cur_de_bound = SID_DE_BOUND:get()

  -- Compare and notify if changed
  if cur_type ~= last.SID_TYPE then
    notify("TYPE", last.SID_TYPE, cur_type)
    last.SID_TYPE = cur_type
  end

  if cur_done ~= last.SID_DONE then
    notify("DONE", last.SID_DONE, cur_done)
    last.SID_DONE = cur_done
  end

  return update, PERIOD_MS
end

-- Initial banner (optional)
gcs:send_text(SEV_INFO, "SID_ param watchdog started")

return update()

