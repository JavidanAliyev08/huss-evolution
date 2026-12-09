-- ServerScriptService/HussNoPlayerCollide (Script)
-- Oyuncular bir-birinin icinden kecir (toqqusma yoxdur). Bununla bir treadmill-e bir nece nefer mine bilir.

local Players = game:GetService("Players")
local PhysicsService = game:GetService("PhysicsService")

local GROUP = "HussPlayers"

PhysicsService:RegisterCollisionGroup(GROUP)
PhysicsService:CollisionGroupSetCollidable(GROUP, GROUP, false)

local function setGroup(part)
	if part:IsA("BasePart") then
		part.CollisionGroup = GROUP
	end
end

local function onCharacter(char)
	for _, d in ipairs(char:GetDescendants()) do
		setGroup(d)
	end
	char.DescendantAdded:Connect(setGroup)
end

local function onPlayer(player)
	if player.Character then
		onCharacter(player.Character)
	end
	player.CharacterAdded:Connect(onCharacter)
end

Players.PlayerAdded:Connect(onPlayer)
for _, player in ipairs(Players:GetPlayers()) do
	onPlayer(player)
end
