-- StarterPlayer/StarterPlayerScripts/HussPlaytime (LocalScript)
-- Playtime rewards: the longer you stay in THIS session, the better the gift. Best one (jackpot) at 2 hours.
-- Leaving the game resets the timer. The server (HussServer, "playtime rewards") checks every claim.
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local player = Players.LocalPlayer
local UI = require(ReplicatedStorage:WaitForChild("HussUI"))
local remotes = ReplicatedStorage:WaitForChild("HussRemotes")
local PlaytimeRemote = remotes:WaitForChild("PlaytimeReward")

local FONT = Enum.Font.FredokaOne
local INK = Color3.fromRGB(10, 6, 22)
local GOLD = Color3.fromRGB(255, 200, 40)
local GREEN = Color3.fromRGB(70, 210, 110)
local PURPLE = Color3.fromRGB(120, 70, 200)
local CARD = Color3.fromRGB(45, 32, 70)
local DONE = Color3.fromRGB(70, 70, 80)

local rewards = {} -- { t = seconds, text = string, jackpot = bool }

local function corner(o, r)
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0, r)
	c.Parent = o
end
local function stroke(o, th)
	local s = Instance.new("UIStroke")
	s.Color = INK
	s.Thickness = th or 2.5
	s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	s.Parent = o
	return s
end
local function text(parent, props)
	local t = Instance.new("TextLabel")
	t.BackgroundTransparency = 1
	t.Font = FONT
	t.TextScaled = true
	t.TextColor3 = Color3.new(1, 1, 1)
	for k, v in pairs(props) do t[k] = v end
	local s = Instance.new("UIStroke")
	s.Color = INK
	s.Thickness = 2
	s.Parent = t
	t.Parent = parent
	return t
end
local function clock(sec)
	sec = math.max(0, math.floor(sec))
	local h, m, s = math.floor(sec / 3600), math.floor(sec % 3600 / 60), sec % 60
	if h > 0 then return ("%d:%02d:%02d"):format(h, m, s) end
	return ("%d:%02d"):format(m, s)
end
local function timeLabel(sec)
	if sec >= 3600 then
		local h = sec / 3600
		return (h == math.floor(h) and ("%d HOUR%s"):format(h, h == 1 and "" or "S")) or ("%d MIN"):format(sec / 60)
	end
	return ("%d MIN"):format(sec / 60)
end
local function played()
	local join = player:GetAttribute("PlayJoin")
	return join and (workspace:GetServerTimeNow() - join) or 0
end
local function claimed(i)
	for x in string.gmatch(player:GetAttribute("PlayClaimed") or "", "[^,]+") do
		if tonumber(x) == i then return true end
	end
	return false
end

---------------------------------------------------------------- gui
local gui = Instance.new("ScreenGui")
gui.Name = "HussPlaytime"
gui.ResetOnSpawn = false
gui.DisplayOrder = 12
gui.Parent = player:WaitForChild("PlayerGui")

-- GIFTS button: same tile as DAILY / AUTO SELL, in their row (left of AUTO SELL) on desktop;
-- on touch it joins the HUD tile grid like DAILY does (the bottom-right belongs to the jump button)
local UserInputService = game:GetService("UserInputService")
local holder = Instance.new("Frame")
holder.Name = "Holder"
holder.BackgroundTransparency = 1
holder.AnchorPoint = Vector2.new(1, 0.5)
holder.Position = UDim2.new(1, -242, 0.5, 110)
holder.Size = UDim2.fromOffset(90, 90)
holder.Parent = gui
UI.autoScale(holder)
local btn, btnParts = UI.iconButton(holder, { name = "Gifts", key = "gift", label = "GIFTS", skin = "purple", size = 90 })
if UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled then
	task.spawn(function()
		local hud = player.PlayerGui:WaitForChild("HussHUD", 20)
		local left = hud and hud:WaitForChild("Left", 20)
		if not left then return end
		for _, f in ipairs(left:GetChildren()) do
			if f:FindFirstChildOfClass("UIGridLayout") then
				btn.LayoutOrder = 9
				btn.Parent = f
				holder.Visible = false
				break
			end
		end
	end)
end

-- panel
local panel = Instance.new("Frame")
panel.Name = "Panel"
panel.AnchorPoint = Vector2.new(0.5, 0.5)
panel.Position = UDim2.fromScale(0.5, 0.5)
panel.Size = UDim2.fromOffset(620, 400)
panel.BackgroundColor3 = Color3.fromRGB(28, 18, 46)
panel.Visible = false
panel.Parent = gui
corner(panel, 20)
stroke(panel, 4)
pcall(function() UI.autoScale(panel) end)
text(panel, { Text = "PLAYTIME REWARDS", Size = UDim2.new(1, -80, 0, 40), Position = UDim2.fromOffset(40, 12), TextColor3 = GOLD })
text(panel, { Text = "Stay in the game for better gifts! Best gift at 2 HOURS. Leaving resets the timer.", Size = UDim2.new(1, -60, 0, 20), Position = UDim2.fromOffset(30, 54), TextColor3 = Color3.fromRGB(220, 210, 255) })
local playedText = text(panel, { Text = "", Size = UDim2.new(1, -60, 0, 22), Position = UDim2.fromOffset(30, 78) })
local status = text(panel, { Text = "", Size = UDim2.new(1, -60, 0, 22), Position = UDim2.new(0, 30, 1, -34), TextColor3 = GREEN })

local close = Instance.new("TextButton")
close.AnchorPoint = Vector2.new(1, 0)
close.Position = UDim2.new(1, -10, 0, 10)
close.Size = UDim2.fromOffset(40, 40)
close.BackgroundColor3 = Color3.fromRGB(235, 50, 70)
close.Font = FONT
close.TextScaled = true
close.TextColor3 = Color3.new(1, 1, 1)
close.Text = "X"
close.Parent = panel
corner(close, 12)
stroke(close, 2.5)

local grid = Instance.new("Frame")
grid.BackgroundTransparency = 1
grid.Position = UDim2.fromOffset(20, 108)
grid.Size = UDim2.new(1, -40, 1, -150)
grid.Parent = panel
local layout = Instance.new("UIGridLayout")
layout.CellSize = UDim2.new(0.25, -9, 0.5, -6)
layout.CellPadding = UDim2.fromOffset(12, 12)
layout.SortOrder = Enum.SortOrder.LayoutOrder
layout.Parent = grid

local cards = {} -- [i] = { frame, time, reward, button }

local function claim(i)
	local ok, a, b = pcall(function() return PlaytimeRemote:InvokeServer("claim", i) end)
	if not ok then
		status.Text = "Connection error, try again"
		status.TextColor3 = Color3.fromRGB(255, 120, 120)
		return
	end
	status.Text = tostring(b)
	status.TextColor3 = a and GREEN or Color3.fromRGB(255, 120, 120)
	if a then pcall(function() UI.pop(cards[i].frame) end) end
end

local function buildCards()
	for _, c in ipairs(cards) do c.frame:Destroy() end
	table.clear(cards)
	for i, r in ipairs(rewards) do
		local f = Instance.new("Frame")
		f.LayoutOrder = i
		f.BackgroundColor3 = r.jackpot and Color3.fromRGB(150, 100, 20) or CARD
		f.Parent = grid
		corner(f, 14)
		local st = stroke(f, r.jackpot and 4 or 2.5)
		if r.jackpot then st.Color = GOLD end
		local tl = text(f, { Text = timeLabel(r.t), Size = UDim2.new(1, -10, 0.2, 0), Position = UDim2.fromScale(0.03, 0.04), TextColor3 = r.jackpot and GOLD or Color3.new(1, 1, 1) })
		local rl = text(f, { Text = (r.jackpot and "JACKPOT!\n" or "") .. r.text, Size = UDim2.new(1, -12, 0.44, 0), Position = UDim2.new(0, 6, 0.26, 0), TextWrapped = true })
		local b = Instance.new("TextButton")
		b.AnchorPoint = Vector2.new(0.5, 1)
		b.Position = UDim2.new(0.5, 0, 1, -6)
		b.Size = UDim2.new(1, -14, 0.24, 0)
		b.Font = FONT
		b.TextScaled = true
		b.TextColor3 = Color3.new(1, 1, 1)
		b.Parent = f
		corner(b, 10)
		stroke(b, 2)
		b.Activated:Connect(function() claim(i) end)
		cards[i] = { frame = f, time = tl, reward = rl, button = b }
	end
end

local function loadInfo()
	local ok, a, list = pcall(function() return PlaytimeRemote:InvokeServer("info") end)
	if ok and a and type(list) == "table" then
		rewards = list
		buildCards()
		return true
	end
	return false
end

local lastReady = 0
local function refresh()
	local t = played()
	local ready, nextIn = 0, nil
	for i, r in ipairs(rewards) do
		local c = cards[i]
		local done = claimed(i)
		local can = not done and t >= r.t
		if can then ready += 1 end
		if not done and not can and (not nextIn or r.t - t < nextIn) then nextIn = r.t - t end
		if c then
			if done then
				c.button.Text = "CLAIMED"
				c.button.BackgroundColor3 = DONE
				c.frame.BackgroundTransparency = 0.35
			elseif can then
				c.button.Text = "CLAIM!"
				c.button.BackgroundColor3 = GREEN
				c.frame.BackgroundTransparency = 0
			else
				c.button.Text = clock(r.t - t)
				c.button.BackgroundColor3 = Color3.fromRGB(90, 80, 120)
				c.frame.BackgroundTransparency = 0
			end
		end
	end
	playedText.Text = "Played this session: " .. clock(t)
	-- tile: red "!" when a gift is ready, otherwise the countdown to the next one
	btnParts.badge.Visible = ready > 0
	btnParts.label.Text = (ready > 0 and "CLAIM!") or (nextIn and clock(nextIn)) or "GIFTS"
	if ready > lastReady then pcall(function() UI.pop(btn) end) end
	lastReady = ready
end

btn.Activated:Connect(function()
	panel.Visible = not panel.Visible
	if panel.Visible then
		status.Text = ""
		loadInfo() -- coin amounts follow your current Huss/s
		refresh()
	end
end)
close.Activated:Connect(function() panel.Visible = false end)
player:GetAttributeChangedSignal("PlayClaimed"):Connect(refresh)

task.spawn(function()
	while not loadInfo() do task.wait(2) end
	while true do
		refresh()
		task.wait(0.5)
	end
end)
