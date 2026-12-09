-- ServerScriptService/HussIntroDancers (Script)
-- Intro cutscene party dancers: the joining player's Roblox friends + random Roblox avatars.
-- Builds R15 rigs on the server and puts them in PlayerGui.HussIntroDancers (only that player gets them).
-- StarterPlayerScripts.HussIntro clones them into the party room and swaps out its block dancers.

local Players = game:GetService("Players")

local COUNT = 16          -- same as the dancer slots in HussIntro
local MAX_FRIENDS = 8     -- the rest are random avatars
local RANDOM_POOL = 24    -- random descriptions cached for the whole server
local MAX_USER_ID = 3000000000
local CLEANUP_AFTER = 90  -- the intro is over by then (it has a 75s safety net)

local randomPool = {}
local poolFilling = false

local function descFor(userId)
	local ok, desc = pcall(function()
		return Players:GetHumanoidDescriptionFromUserId(userId)
	end)
	return ok and desc or nil
end

local function shuffle(t, rng)
	for i = #t, 2, -1 do
		local j = rng:NextInteger(1, i)
		t[i], t[j] = t[j], t[i]
	end
	return t
end

local function fillRandomPool()
	if poolFilling then return end
	poolFilling = true
	local rng = Random.new()
	local attempts = 0
	while #randomPool < RANDOM_POOL and attempts < RANDOM_POOL * 3 do
		local batch = math.min(8, RANDOM_POOL - #randomPool)
		local pending = batch
		for _ = 1, batch do
			attempts += 1
			task.spawn(function()
				local desc = descFor(rng:NextInteger(1, MAX_USER_ID))
				if desc and #randomPool < RANDOM_POOL then table.insert(randomPool, desc) end
				pending -= 1
			end)
		end
		local t0 = os.clock()
		while pending > 0 and os.clock() - t0 < 10 do task.wait(0.1) end
	end
	poolFilling = false
end

local function getFriends(player, rng)
	local list = {}
	local ok, pages = pcall(function()
		return Players:GetFriendsAsync(player.UserId)
	end)
	if not ok or not pages then return list end
	while true do
		for _, f in ipairs(pages:GetCurrentPage()) do
			table.insert(list, { id = f.Id, name = f.DisplayName or f.Username })
		end
		if pages.IsFinished or #list >= 200 then break end
		if not pcall(function() pages:AdvanceToNextPageAsync() end) then break end
	end
	shuffle(list, rng)
	while #list > MAX_FRIENDS do table.remove(list) end
	return list
end

local function buildRig(desc, holder, name, friendName)
	local ok, rig = pcall(function()
		return Players:CreateHumanoidModelFromDescription(desc, Enum.HumanoidRigType.R15)
	end)
	if not ok or not rig or not holder.Parent then
		if ok and rig then rig:Destroy() end
		return
	end
	rig.Name = name
	if friendName then rig:SetAttribute("FriendName", friendName) end
	for _, s in ipairs(rig:GetDescendants()) do
		if s:IsA("Script") or s:IsA("LocalScript") then s:Destroy() end
	end
	rig.Parent = holder
end

local function onPlayerAdded(player)
	local playerGui = player:WaitForChild("PlayerGui", 20)
	if not playerGui then return end

	local holder = Instance.new("ScreenGui")
	holder.Name = "HussIntroDancers"
	holder.ResetOnSpawn = false
	holder.Enabled = false
	holder.Parent = playerGui
	task.delay(CLEANUP_AFTER, function() holder:Destroy() end)

	local rng = Random.new()
	local friends = getFriends(player, rng)
	for i, f in ipairs(friends) do
		task.spawn(function()
			local desc = descFor(f.id)
			if desc then buildRig(desc, holder, "Friend" .. i, f.name) end
		end)
	end

	local need = COUNT - #friends
	if #randomPool < need then
		task.spawn(fillRandomPool)
		local t0 = os.clock()
		while #randomPool < need and os.clock() - t0 < 6 do task.wait(0.2) end
	end
	local picks = {}
	for i = 1, #randomPool do picks[i] = randomPool[i] end
	shuffle(picks, rng)
	for i = 1, math.min(need, #picks) do
		task.spawn(function()
			buildRig(picks[i]:Clone(), holder, "Random" .. i, nil)
		end)
	end
end

task.spawn(fillRandomPool)
Players.PlayerAdded:Connect(onPlayerAdded)
for _, p in ipairs(Players:GetPlayers()) do task.spawn(onPlayerAdded, p) end
