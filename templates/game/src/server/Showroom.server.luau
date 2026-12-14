--!strict
-- The showroom X asked for: "little rooms that are miniatures of what they're
-- doing, so I don't have to walk around the whole map".
--
-- One room per studio, 60 studs from spawn. Each room has a status board
-- (from shared/Showroom/<Studio>.luau) and, if the studio made one, its
-- miniature (shared/Miniatures/<Studio>) on a plinth.
-- No studio edits this file. Studios edit only their own row and miniature.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local rowsFolder = Shared:WaitForChild("Showroom")
local miniatures = Shared:FindFirstChild("Miniatures")

local ORIGIN = Vector3.new(0, 0.5, -60)
local ROOM = Vector3.new(24, 12, 24)
local GAP = 4
local MINI_WIDTH = 5 -- studs a miniature is scaled to fit on the plinth

type Row = { studio: string, status: string, note: string, color: Color3 }

local folder = Instance.new("Folder")
folder.Name = "Showroom"
folder.Parent = workspace

local function part(name: string, size: Vector3, cf: CFrame, color: Color3, parent: Instance): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Size = size
	p.CFrame = cf
	p.Color = color
	p.Anchored = true
	p.TopSurface = Enum.SurfaceType.Smooth
	p.Parent = parent
	return p
end

local function board(onPart: Part, text: string)
	local gui = Instance.new("SurfaceGui")
	gui.Face = Enum.NormalId.Back -- faces into the room, toward spawn
	gui.Parent = onPart
	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.TextScaled = true
	label.TextColor3 = Color3.new(1, 1, 1)
	label.Font = Enum.Font.GothamBold
	label.Text = text
	label.Parent = gui
end

local function placeMiniature(studio: string, at: Vector3, parent: Instance)
	if not miniatures then
		return
	end
	local source = miniatures:FindFirstChild(studio)
	if not source or not source:IsA("Model") then
		return
	end
	local copy = source:Clone()
	local size = copy:GetExtentsSize()
	local widest = math.max(size.X, size.Z, 0.001)
	copy:ScaleTo(copy:GetScale() * (MINI_WIDTH / widest))
	local height = copy:GetExtentsSize().Y
	copy:PivotTo(CFrame.new(at + Vector3.new(0, height / 2, 0)))
	for _, d in copy:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored = true
		end
	end
	copy.Parent = parent
end

local rows: { Row } = {}
for _, module in rowsFolder:GetChildren() do
	if module:IsA("ModuleScript") then
		table.insert(rows, require(module) :: any)
	end
end
table.sort(rows, function(a, b)
	return a.studio < b.studio
end)

for i, row in rows do
	local x = ORIGIN.X + (i - (#rows + 1) / 2) * (ROOM.X + GAP)
	local room = Instance.new("Model")
	room.Name = row.studio
	room.Parent = folder

	part("Floor", Vector3.new(ROOM.X, 1, ROOM.Z), CFrame.new(x, ORIGIN.Y, ORIGIN.Z), Color3.fromRGB(35, 35, 40), room)
	local back = part(
		"Board",
		Vector3.new(ROOM.X, ROOM.Y, 1),
		CFrame.new(x, ORIGIN.Y + ROOM.Y / 2, ORIGIN.Z - ROOM.Z / 2),
		row.color,
		room
	)
	part("WallL", Vector3.new(1, ROOM.Y, ROOM.Z), CFrame.new(x - ROOM.X / 2, ORIGIN.Y + ROOM.Y / 2, ORIGIN.Z), Color3.fromRGB(60, 60, 66), room)
	part("WallR", Vector3.new(1, ROOM.Y, ROOM.Z), CFrame.new(x + ROOM.X / 2, ORIGIN.Y + ROOM.Y / 2, ORIGIN.Z), Color3.fromRGB(60, 60, 66), room)
	board(back, `{row.studio}\n{row.status}\n\nNext: {row.note}`)

	local plinth = part("Plinth", Vector3.new(6, 3, 6), CFrame.new(x, ORIGIN.Y + 2, ORIGIN.Z), Color3.fromRGB(210, 210, 210), room)
	placeMiniature(row.studio, plinth.Position + Vector3.new(0, plinth.Size.Y / 2, 0), room)
end
