-- ServerScriptService/LevelService (ModuleScript)
-- Level, XP, rebirth ve DataStore islemleri. Diger scriptler: require(ServerScriptService.LevelService).AddXP(player, miktar)

local DataStoreService = game:GetService("DataStoreService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local LevelConfig = require(ReplicatedStorage:WaitForChild("LevelConfig"))

local store = DataStoreService:GetDataStore("LevelData_v1")
local cache = {} -- [userId] = { level, xp, rebirths }

local LevelService = {}

function LevelService.Load(player)
	local ok, data = pcall(function()
		return store:GetAsync(tostring(player.UserId))
	end)
	if not ok then
		warn("[LevelService] Load hata:", player.Name, data)
		data = nil
	end
	cache[player.UserId] = {
		level = (data and data.level) or 1,
		xp = (data and data.xp) or 0,
		rebirths = (data and data.rebirths) or 0,
	}
	return cache[player.UserId]
end

function LevelService.Save(player)
	local d = cache[player.UserId]
	if not d then return end
	local ok, err = pcall(function()
		store:SetAsync(tostring(player.UserId), { level = d.level, xp = d.xp, rebirths = d.rebirths })
	end)
	if not ok then
		warn("[LevelService] Save hata:", player.Name, err)
	end
end

function LevelService.Unload(player)
	LevelService.Save(player)
	cache[player.UserId] = nil
end

function LevelService.Get(player)
	return cache[player.UserId]
end

function LevelService.AddXP(player, amount)
	local d = cache[player.UserId]
	if not d or amount <= 0 then return false end

	local cap = LevelConfig.GetMaxLevel(d.rebirths)
	if d.level >= cap then return false end -- cap dolu: XP birikmez, rebirth gerekir

	d.xp += amount
	while d.level < cap do
		local need = LevelConfig.GetXPToNext(d.level)
		if d.xp < need then break end
		d.xp -= need
		d.level += 1
	end
	if d.level >= cap then
		d.xp = 0
	end
	return true
end

function LevelService.Rebirth(player)
	local d = cache[player.UserId]
	if not d then return false, "NoData" end
	if d.level < LevelConfig.GetMaxLevel(d.rebirths) then return false, "NotMaxLevel" end

	d.rebirths += 1
	d.level = 1
	d.xp = 0
	LevelService.Save(player)
	return true, "OK"
end

return LevelService
