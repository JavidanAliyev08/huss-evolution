-- ServerScriptService/BallBounceFX (Script)
-- Top sektirme: her top karaktere deyende karakterden "Huss Huss" effekti + sekme sesi cixir.
-- Topun Part-ina Tag Editor ile "JuggleBall" tag-i ver (CanCollide = true olmalidir).

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Debris = game:GetService("Debris")

local TAG = "JuggleBall"
local HUSS_SOUND_ID = "rbxasset://sounds/uuhhh.mp3" -- Roblox daxili ses, test edilib
local HUSS_VOLUME = 1
local HUSS_COUNT = 3
local HUSS_GAP = 0.18
local HUSS_SPEEDS = { 1.6, 1.9, 1.4 }
local DEBOUNCE = 1.2 -- cooldown: iki huss ardicilligi arasinda fasile (ardicillik ~0.54s)
local EFFECT_LIFETIME = 1.2

local lastBounce = setmetatable({}, { __mode = "k" })

local function playHuss(ball)
	task.spawn(function()
		for i = 1, HUSS_COUNT do
			local snd = Instance.new("Sound")
			snd.SoundId = HUSS_SOUND_ID
			snd.Volume = HUSS_VOLUME
			snd.PlaybackSpeed = HUSS_SPEEDS[(i - 1) % #HUSS_SPEEDS + 1]
			snd.RollOffMaxDistance = 80
			snd.Parent = ball
			snd:Play()
			Debris:AddItem(snd, 2)
			task.wait(HUSS_GAP)
		end
	end)
end

local function spawnHuss(root)
	local template = ReplicatedStorage:FindFirstChild("HussEffect")
	if template then
		local fx = template:Clone()
		if fx:IsA("Model") then
			fx:PivotTo(root.CFrame)
		elseif fx:IsA("BasePart") then
			fx.CFrame = root.CFrame
		end
		fx.Parent = root
		Debris:AddItem(fx, EFFECT_LIFETIME)
		return
	end

	-- Fallback: HussEffect yoxdursa karakterden particle partlama
	local att = Instance.new("Attachment")
	att.Name = "HussFX"
	att.Parent = root

	local emitter = Instance.new("ParticleEmitter")
	emitter.Texture = "rbxasset://textures/particles/sparkles_main.dds"
	emitter.Lifetime = NumberRange.new(0.5, 0.9)
	emitter.Rate = 0
	emitter.Speed = NumberRange.new(8, 14)
	emitter.SpreadAngle = Vector2.new(180, 180)
	emitter.Size = NumberSequence.new(0.6, 0)
	emitter.Color = ColorSequence.new(Color3.fromRGB(255, 200, 60))
	emitter.LightEmission = 1
	emitter.Parent = att
	emitter:Emit(25)

	Debris:AddItem(att, EFFECT_LIFETIME)
end

local function onBallTouched(ball, hit)
	local char = hit:FindFirstAncestorOfClass("Model")
	if not char then return end
	local hum = char:FindFirstChildOfClass("Humanoid")
	local root = char:FindFirstChild("HumanoidRootPart")
	if not hum or not root or hum.Health <= 0 then return end

	local now = os.clock()
	if now - (lastBounce[ball] or 0) < DEBOUNCE then return end
	lastBounce[ball] = now

	playHuss(ball)
	spawnHuss(root)
end

local function hookBall(ball)
	if not ball:IsA("BasePart") then return end
	ball.CanTouch = true
	ball.Touched:Connect(function(hit)
		onBallTouched(ball, hit)
	end)
end

for _, ball in ipairs(CollectionService:GetTagged(TAG)) do
	hookBall(ball)
end
CollectionService:GetInstanceAddedSignal(TAG):Connect(hookBall)
