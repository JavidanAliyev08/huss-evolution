-- ReplicatedStorage/LevelConfig (ModuleScript)
-- Max level = BASE_MAX_LEVEL + rebirths * LEVELS_PER_REBIRTH
-- Rebirth ancak level == max level iken yapilir; rebirth sonrasi level 1'e doner, cap yukselir.

local LevelConfig = {}

LevelConfig.BASE_MAX_LEVEL = 50      -- 0 rebirth'te max level
LevelConfig.LEVELS_PER_REBIRTH = 25  -- her rebirth'te max level kapasitesi bu kadar artar
LevelConfig.XP_BASE = 100            -- level L -> L+1 icin gereken xp = XP_BASE * L ^ XP_EXPONENT
LevelConfig.XP_EXPONENT = 1.5

function LevelConfig.GetMaxLevel(rebirths)
	return LevelConfig.BASE_MAX_LEVEL + rebirths * LevelConfig.LEVELS_PER_REBIRTH
end

function LevelConfig.GetXPToNext(level)
	return math.floor(LevelConfig.XP_BASE * level ^ LevelConfig.XP_EXPONENT)
end

return LevelConfig
