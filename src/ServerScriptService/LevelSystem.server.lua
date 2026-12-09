-- ServerScriptService/LevelSystem (Script)
-- Oyuncu yukle/kaydet, leaderstats, LevelUpdate (server->client) ve RebirthRequest (client->server) remote'lari.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerScriptService = game:GetService("ServerScriptService")

local LevelConfig = require(ReplicatedStorage:WaitForChild("LevelConfig"))
local LevelService = require(ServerScriptService:WaitForChild("LevelService"))

local function getRemote(name, class)
	local r = ReplicatedStorage:FindFirstChild(name)
	if not r then
		r = Instance.new(class)
		r.Name = name
		r.Parent = ReplicatedStorage
	end
	return r
end

local levelUpdate = getRemote("LevelUpdate", "RemoteEvent")
local rebirthRequest = getRemote("RebirthRequest", "RemoteEvent")

local REBIRTH_COOLDOWN = 1
local lastRebirthTry = {}

local function push(player)
	local d = LevelService.Get(player)
	if not d then return end

	local stats = player:FindFirstChild("leaderstats")
	if stats then
		stats.Level.Value = d.level
		stats.Rebirths.Value = d.rebirths
	end

	levelUpdate:FireClient(player, {
		level = d.level,
		xp = d.xp,
		xpToNext = LevelConfig.GetXPToNext(d.level),
		rebirths = d.rebirths,
		maxLevel = LevelConfig.GetMaxLevel(d.rebirths),
	})
end

local function setupPlayer(player)
	local stats = Instance.new("Folder")
	stats.Name = "leaderstats"

	local lvl = Instance.new("IntValue")
	lvl.Name = "Level"
	lvl.Parent = stats

	local reb = Instance.new("IntValue")
	reb.Name = "Rebirths"
	reb.Parent = stats

	stats.Parent = player

	LevelService.Load(player)
	push(player)
end

Players.PlayerAdded:Connect(setupPlayer)
for _, player in ipairs(Players:GetPlayers()) do
	task.spawn(setupPlayer, player)
end

Players.PlayerRemoving:Connect(function(player)
	lastRebirthTry[player] = nil
	LevelService.Unload(player)
end)

rebirthRequest.OnServerEvent:Connect(function(player)
	local now = os.clock()
	if now - (lastRebirthTry[player] or 0) < REBIRTH_COOLDOWN then return end
	lastRebirthTry[player] = now

	local ok = LevelService.Rebirth(player)
	if ok then
		push(player)
	end
end)

game:BindToClose(function()
	for _, player in ipairs(Players:GetPlayers()) do
		LevelService.Save(player)
	end
end)
