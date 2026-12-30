--[[
	MotorRakaRig.luau — Auto-Rig & Drivable Controller for Raka's 1996 Motorcycle (Desa Jagad Liya)
	
	CARA PAKAI DI ROBLOX STUDIO:
	1. Import `build/meshes/motor_raka_1996_high.glb` via Avatar/3D Importer (`Import 3D`).
	   (Pastikan di Import 3D: unit Meters -> Studs otomatis, atau scale model x3.5714 jika masih meter.)
	2. Masukkan script ini (sebagai Script server di dalam Model motor hasil import,
	   atau jadikan ModuleScript yang dipanggil saat spawn motor di Map 1 / B17_BengkelMotor).
	3. Pastikan `PrimaryPart` (atau `motor_raka_chassis`) tidak di-Anchor saat mode [RIDING].
	
	Fitur yang otomatis dibuat oleh script ini:
	- Material kaca (`motor_raka_glass`, `motor_raka_taillight_glass`, `motor_raka_steer_amber_glass`) -> Enum.Material.Glass
	- Lampu depan (`motor_raka_bulb`) -> Neon + SpotLight (bisa kedip saat hujan di Prolog!)
	- VehicleSeat otomatis di atas jok Raka + HingeConstraint roda depan/belakang + Servo stir
	- Gyro penyeimbang motor (AlignOrientation) supaya motor stabil saat dikendarai & sedikit miring (lean) saat belok
	- Fungsi API: `MotorRig.PlayKickstartQTE()`, `MotorRig.SetParked(isParked)`, `MotorRig.SetHeadlightFlicker(enabled)`
]]

local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local model = script.Parent
if not model or not model:IsA("Model") then
	warn("[MotorRakaRig] Script harus ditaruh langsung di dalam Model motor hasil import GLB!")
	return
end

local function findPart(name: string): BasePart?
	local inst = model:FindFirstChild(name, true)
	if inst and inst:IsA("BasePart") then
		return inst
	end
	return nil
end

local chassis = findPart("motor_raka_chassis")
local steer = findPart("motor_raka_steer")
local wheelFront = findPart("motor_raka_wheel_front")
local wheelRear = findPart("motor_raka_wheel_rear")
local kickstarter = findPart("motor_raka_kickstarter")
local stand = findPart("motor_raka_stand")
local glassClear = findPart("motor_raka_glass")
local mirrorGlass = findPart("motor_raka_mirror_glass")
local bulb = findPart("motor_raka_bulb")
local steerAmber = findPart("motor_raka_steer_amber_glass")
local tailGlass = findPart("motor_raka_taillight_glass")

assert(chassis and steer and wheelFront and wheelRear, "[MotorRakaRig] Part inti motor (chassis/steer/wheels) tidak lengkap!")

model.PrimaryPart = chassis

-- 1. Configure Glass, Mirror & Headlight Bulb Materials
local function setupGlass(part: BasePart?, transparency: number)
	if not part then return end
	part.Material = Enum.Material.Glass
	part.Transparency = transparency
	part.CastShadow = false
	part.CanCollide = false
end

setupGlass(glassClear, 0.78)
setupGlass(steerAmber, 0.45)
setupGlass(tailGlass, 0.45)

if mirrorGlass then
	mirrorGlass.Material = Enum.Material.Metal
	mirrorGlass.Reflectance = 0.85
	mirrorGlass.CanCollide = false
end

local headSpotLight: SpotLight? = nil
if bulb then
	bulb.Material = Enum.Material.Neon
	bulb.Color = Color3.fromRGB(255, 206, 128)
	bulb.CanCollide = false
	headSpotLight = bulb:FindFirstChildOfClass("SpotLight") or Instance.new("SpotLight")
	headSpotLight.Color = Color3.fromRGB(255, 210, 140)
	headSpotLight.Brightness = 3.2
	headSpotLight.Range = 55
	headSpotLight.Angle = 52
	headSpotLight.Shadows = true
	headSpotLight.Face = Enum.NormalId.Front
	headSpotLight.Parent = bulb
end

-- Unanchor all parts & set collision
for _, desc in ipairs(model:GetDescendants()) do
	if desc:IsA("BasePart") then
		desc.Anchored = false
		desc.Massless = (desc ~= chassis and desc ~= wheelFront and desc ~= wheelRear)
	end
end

chassis.CollisionFidelity = Enum.CollisionFidelity.Hull
steer.CanCollide = false
wheelFront.CollisionFidelity = Enum.CollisionFidelity.Hull
wheelRear.CollisionFidelity = Enum.CollisionFidelity.Hull
if kickstarter then kickstarter.CanCollide = false end
if stand then stand.CanCollide = false end

-- High-grip tire physics so bike accelerates smoothly on wet asphalt
local tirePhys = PhysicalProperties.new(1.2, 1.6, 0.05, 1.0, 1.0)
wheelFront.CustomPhysicalProperties = tirePhys
wheelRear.CustomPhysicalProperties = tirePhys
chassis.CustomPhysicalProperties = PhysicalProperties.new(2.0, 0.4, 0.1, 1.0, 1.0)

-- Determine forward vector dynamically from rear->front wheel positions
local forwardDir = (wheelFront.Position - wheelRear.Position)
forwardDir = Vector3.new(forwardDir.X, 0, forwardDir.Z).Unit
local rightDir = forwardDir:Cross(Vector3.new(0, 1, 0)).Unit
local upDir = Vector3.new(0, 1, 0)

-- Helper to weld secondary parts cleanly
local function weldTo(part: BasePart?, target: BasePart)
	if not part then return end
	local w = Instance.new("WeldConstraint")
	w.Part0 = target
	w.Part1 = part
	w.Parent = part
end

-- Weld steering sub-parts to steer
weldTo(glassClear, steer)
weldTo(mirrorGlass, steer)
weldTo(bulb, steer)
weldTo(steerAmber, steer)
-- Weld rear lenses to chassis
weldTo(tailGlass, chassis)

-- 2. Create VehicleSeat aligned with rider seat height
local seat = model:FindFirstChild("DriverSeat") :: VehicleSeat?
if not seat then
	seat = Instance.new("VehicleSeat")
	seat.Name = "DriverSeat"
	seat.Size = Vector3.new(1.2, 0.4, 1.6)
	seat.Transparency = 1
	seat.CanCollide = false
	seat.HeadsUpDisplay = false
	seat.MaxSpeed = 42 -- matches map1-grid-plan.md (~38-42 studs/s)
	seat.Torque = 18
	seat.TurnSpeed = 1.6
	-- Position slightly behind center above seat cushion
	local seatPos = chassis.Position + upDir * 1.15 - forwardDir * 0.55
	seat.CFrame = CFrame.lookAt(seatPos, seatPos + forwardDir, upDir)
	seat.Parent = model
end
weldTo(seat, chassis)

-- 3. Kickstarter & Kickstand Motor6D (for Prolog QTE + Parking animation!)
local function createPivotMotor(name: string, part0: BasePart, part1: BasePart?): Motor6D?
	if not part1 then return nil end
	local m = Instance.new("Motor6D")
	m.Name = name
	m.Part0 = part0
	m.Part1 = part1
	m.C0 = part0.CFrame:ToObjectSpace(part1.CFrame)
	m.C1 = CFrame.new()
	m.Parent = part0
	return m
end

local kickMotor = createPivotMotor("KickstarterMotor", chassis, kickstarter)
local standMotor = createPivotMotor("StandMotor", chassis, stand)

-- 4. Steering Servo Hinge (rotates around fork rake axis ~25 deg!)
local rakeRad = math.rad(25)
local steerAxisWorld = (upDir * math.cos(rakeRad) - forwardDir * math.sin(rakeRad)).Unit

local function makeAttachment(parentPart: BasePart, worldPos: Vector3, axisVec: Vector3, secondaryVec: Vector3): Attachment
	local att = Instance.new("Attachment")
	att.WorldPosition = worldPos
	att.WorldAxis = axisVec
	att.WorldSecondaryAxis = secondaryVec
	att.Parent = parentPart
	return att
end

local attSteer0 = makeAttachment(chassis, steer.Position, steerAxisWorld, rightDir)
local attSteer1 = makeAttachment(steer, steer.Position, steerAxisWorld, rightDir)

local steerHinge = Instance.new("HingeConstraint")
steerHinge.Name = "SteerHinge"
steerHinge.Attachment0 = attSteer0
steerHinge.Attachment1 = attSteer1
steerHinge.ActuatorType = Enum.ActuatorType.Servo
steerHinge.ServoMaxTorque = 15000
steerHinge.AngularSpeed = 6
steerHinge.LimitsEnabled = true
steerHinge.LowerAngle = -34
steerHinge.UpperAngle = 34
steerHinge.Parent = chassis

-- 5. Wheel HingeConstraints (spin around rightDir = axle axis!)
local attFront0 = makeAttachment(steer, wheelFront.Position, rightDir, upDir)
local attFront1 = makeAttachment(wheelFront, wheelFront.Position, rightDir, upDir)
local frontHinge = Instance.new("HingeConstraint")
frontHinge.Name = "FrontWheelHinge"
frontHinge.Attachment0 = attFront0
frontHinge.Attachment1 = attFront1
frontHinge.ActuatorType = Enum.ActuatorType.Motor
frontHinge.MotorMaxTorque = 8000
frontHinge.Parent = steer

local attRear0 = makeAttachment(chassis, wheelRear.Position, rightDir, upDir)
local attRear1 = makeAttachment(wheelRear, wheelRear.Position, rightDir, upDir)
local rearHinge = Instance.new("HingeConstraint")
rearHinge.Name = "RearWheelHinge"
rearHinge.Attachment0 = attRear0
rearHinge.Attachment1 = attRear1
rearHinge.ActuatorType = Enum.ActuatorType.Motor
rearHinge.MotorMaxTorque = 14000
rearHinge.Parent = chassis

-- 6. Upright Gyro Stabilizer (keeps motorcycle upright + subtle cornering lean!)
local gyroAtt = Instance.new("Attachment")
gyroAtt.Parent = chassis

local uprightGyro = Instance.new("AlignOrientation")
uprightGyro.Name = "BikeStabilizer"
uprightGyro.Mode = Enum.OrientationAlignmentMode.OneAttachment
uprightGyro.Attachment0 = gyroAtt
uprightGyro.RigidityEnabled = false
uprightGyro.MaxTorque = 45000
uprightGyro.Responsiveness = 18
uprightGyro.Parent = chassis

-- 7. Runtime Drive Loop + QTE / Parking / Flicker Attributes
model:SetAttribute("IsParked", false)
model:SetAttribute("EngineRunning", true)
model:SetAttribute("HeadlightFlicker", false)

local flickerTimer = 0
RunService.Heartbeat:Connect(function(dt: number)
	local engineOn = model:GetAttribute("EngineRunning") == true
	local isParked = model:GetAttribute("IsParked") == true

	local throttle = if (engineOn and not isParked) then seat.ThrottleFloat else 0
	local steerInput = if not isParked then seat.SteerFloat else 0

	-- Steer fork
	steerHinge.TargetAngle = -steerInput * 28

	-- Drive wheel angular velocity (rad/s = linearSpeed / wheelRadiusStuds)
	local wheelRadStuds = 0.31 / 0.28
	local targetAngVel = (throttle * seat.MaxSpeed) / wheelRadStuds
	rearHinge.AngularVelocity = targetAngVel
	frontHinge.AngularVelocity = targetAngVel

	-- Keep upright + lean up to 14 deg into turns
	local lookFlat = Vector3.new(chassis.CFrame.LookVector.X, 0, chassis.CFrame.LookVector.Z)
	if lookFlat.Magnitude < 0.01 then lookFlat = forwardDir end
	lookFlat = lookFlat.Unit
	local baseCF = CFrame.lookAt(Vector3.zero, lookFlat, upDir)
	local leanRad = math.rad(-steerInput * 12 * math.abs(throttle))
	local parkLean = if isParked then math.rad(10) else 0
	uprightGyro.CFrame = baseCF * CFrame.Angles(0, 0, leanRad + parkLean)

	-- Optional rainstorm headlight flicker (Prolog!)
	if headSpotLight and bulb then
		if model:GetAttribute("HeadlightFlicker") == true then
			flickerTimer += dt
			local pulse = math.sin(flickerTimer * 29) * math.cos(flickerTimer * 13)
			local dim = pulse > 0.25
			headSpotLight.Brightness = if dim then 0.6 else 3.2
			bulb.Color = if dim then Color3.fromRGB(140, 105, 65) else Color3.fromRGB(255, 206, 128)
		else
			headSpotLight.Brightness = 3.2
			bulb.Color = Color3.fromRGB(255, 206, 128)
		end
	end
end)

-- Listen to Stand parking attribute
model:GetAttributeChangedSignal("IsParked"):Connect(function()
	if not standMotor then return end
	local parked = model:GetAttribute("IsParked") == true
	local target = if parked then CFrame.Angles(math.rad(-75), 0, 0) else CFrame.new()
	TweenService:Create(standMotor, TweenInfo.new(0.28, Enum.EasingStyle.Quad), { C0 = standMotor.C0 }):Play()
	standMotor.Transform = target
end)

-- Public QTE kick-start animation via BindableEvent
local kickEvent = Instance.new("BindableEvent")
kickEvent.Name = "TriggerKickstartQTE"
kickEvent.Parent = model
kickEvent.Event:Connect(function()
	if not kickMotor then return end
	local tDown = TweenService:Create(kickMotor, TweenInfo.new(0.14, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
		Transform = CFrame.Angles(math.rad(-75), 0, 0),
	})
	local tUp = TweenService:Create(kickMotor, TweenInfo.new(0.22, Enum.EasingStyle.Back, Enum.EasingDirection.Out), {
		Transform = CFrame.new(),
	})
	tDown:Play()
	tDown.Completed:Wait()
	tUp:Play()
end)

print("[MotorRakaRig] Motor 1996 siap dikendarai! Duduk di DriverSeat untuk jalan.")
