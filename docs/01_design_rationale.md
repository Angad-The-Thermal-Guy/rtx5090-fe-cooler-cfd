# 1. Why the RTX 5090 Founders Edition cooler looks the way it does

I modelled this cooler from public information only: NVIDIA's launch material, teardowns and reviews (sources are listed in [assumptions_and_sources.md](assumptions_and_sources.md)). My CAD is my own interpretation. Where it differs from the real card I say so, because an engineering model is only useful if you know where it stops being true.

## The design problem in one line

Get about **575 W** out of a chip the size of a postage stamp, through a card that is only **two slots (about 40 mm) thick**, quietly.

Everything below follows from that constraint.

| Design driver | Number | Why it matters |
|---|---|---|
| Heat load | 575 W total graphics power | Roughly the heat of a small space heater on setting 1, concentrated on one die |
| Heat flux at the die | ~77 W/cm² over a ~750 mm² die (575 W / 7.5 cm²); ~44 W/cm² over my 34 x 38 mm contact pad | Too concentrated to push straight into aluminium fins: it has to be spread first |
| Card thickness | ~40 mm (dual slot) | Limits fin height and fan depth, so the fin stack must be very efficient per mm |
| Acoustic target | NVIDIA quotes roughly 30-35 dBA for the cooler | Limits fan speed, so the air path must have a low pressure drop |

## Decision 1: Double flow-through airflow

![Cutaway of my model](../renders/hero_cutaway.png)

On earlier Founders Edition cards, the board sat under one of the fans and partly blocked its airflow. For the 50 series, NVIDIA moved the GPU, memory and power stages onto **one compact main board in the middle** and put the PCIe connector and the display outputs on separate small boards. That frees both ends of the card, so **both fans blow straight through their fin stacks** and out of the other side.

**Why that is the right call, in numbers.** For a fan, what matters is the system curve: the pressure drop the cooler puts in its way. A flow-through stack has one short, straight channel per fin gap (36 mm long in my model) and nothing behind it. My hand calculation puts the whole stack's pressure drop at only **about 11 Pa at 37 CFM per fan** ([operating point](../renders/charts/operating_point_light.png)). A fan that only has to fight 11 Pa can spin slowly, and slower means quieter. A blower-style cooler that turns the air through 90 degrees and pushes it along a long shroud would need several times that.

**In my model:** the two outer stacks are open top and bottom, and the fans (modelled as fan zones) push air straight through them. I did not model the PCB. This is a cooler study, not a board study.

## Decision 2: A vapour chamber under everything

![Vapour chamber and die pedestal](../renders/closeups/vapour_chamber_pedestal.png)

The real cooler's vapour chamber plate touches the GPU, all 16 GDDR7 memory packages and the VRM power stages. A vapour chamber is a flat heat pipe: liquid boils where it is hot, the vapour spreads to cooler regions and condenses there, and a wick returns the liquid. Its effective in-plane conductivity is many times that of solid copper, which is exactly what a 77 W/cm² hot spot needs.

**In my model:** a 116 x 100 x 6 mm copper plate with a 34 x 38 x 2 mm contact pedestal. In Fluent I give it **orthotropic effective conductivity** (8,000 W/m·K in-plane, 200 W/m·K through the thickness). Both values are assumptions. The sensitivity study shows that the through-plane value is **the single most influential unknown** in the whole model: varying it by ±50 % moves the predicted die temperature from 63 °C to 87 °C ([chart](../renders/charts/sensitivity_light.png)). That tells me where calibration effort should go first.

## Decision 3: Five 8 mm heat pipes that "skewer" the fin stacks

![Heat pipes through a fin](../renders/closeups/heatpipe_in_bore_section.png)

Teardowns show five 8 mm copper heat pipes soldered to the vapour chamber and running through the fin stacks. Heat pipes are how you move heat **sideways**, from the board area in the middle out to the fin stacks under the fans. Five pipes, each carrying heat both ways, means ten pipe legs share the load: **about 58 W per leg at 575 W**.

**In my model:** five Ø8 mm pipes at 22 mm pitch, z = -11 mm, passing through every fin with an exact fit. For CFD they are solids with orthotropic effective conductivity (20,000 W/m·K along the axis, an assumption). My hand calc gives them **4.3 K** of the total temperature rise, small next to the vapour chamber and the fins.

## Decision 4: Thin fins at a tight pitch

![Fin pitch close-up](../renders/closeups/fin_pitch_corner.png)

The fins are where the heat finally goes into the air, so you want as much surface as possible. But every extra fin narrows the gaps, which raises the pressure drop and cuts the airflow. There is an optimum.

**My check:** Bejan & Sciubba's result for parallel plates cooled by forced flow at fixed pressure drop gives an optimal gap S_opt = 2.7 L Be^(-1/4). With L = 36 mm (fin height), Δp = 11 Pa, μ = 1.9e-5 Pa·s and α = 2.3e-5 m²/s:

    Be = Δp L² / (μ α) = 3.25e7   ->   S_opt = 2.7 x 36 mm x (3.25e7)^(-1/4) = 1.29 mm

My model's gap is **1.5 mm** (0.5 mm fins at a 2 mm pitch), within 17 % of the theoretical optimum. For a model I built from photos and published dimensions, that is a good sign the proportions are physically sensible.

**Fin efficiency.** For 0.5 mm aluminium fins with h = 73.5 W/m²K, the fin parameter is m = sqrt(2h/kt) = 36.6 m⁻¹. Above the pipe row the fins are 29 mm tall (mL = 1.06, η = 0.74); below it they are 7 mm tall (η = 0.98). The area-weighted efficiency is **0.79**. Thinner fins would lose efficiency fast, and thicker ones would eat into the gap.

**Where I simplified.** According to der8auer's teardown analysis, each real stack has **58 fins, every one bent slightly differently**, to steer the air. NVIDIA's material also mentions a mix of straight and curved fins. My fins are straight and identical (46 / 50 / 46 per stack). For a first CFD model that is the right choice: it keeps the channels sweep-meshable and makes the hand calculations valid. Curved fins are a natural Geometry V3 study.

## Decision 5: A spherical scoop in the top of each outer stack

![Fan scoop and fan zone](../renders/closeups/fan_scoop_and_zone.png)

Each outer stack has a shallow spherical dish cut into its top: 4 mm deep and 90 mm across at the top face (sphere R = 255.125 mm). **My interpretation:** it gives the fan hub and blade tips clearance, so the fan can sit lower inside a two-slot envelope without thinning the whole stack. The dish diameter also sets my **fan-zone diameter (90 mm)** in the CFD model.

## Decision 6: A centre stack on top of the vapour chamber

![Centre stack channels ending on the vapour chamber](../renders/closeups/centre_stack_blind_channels.png)

My model has a third, shorter (30 mm) stack sitting directly on the vapour chamber. Public sources disagree on the stack count: TechPowerUp describes the pipes passing through **two** fin stacks, while TweakTown's write-up of NVIDIA's teardown lists **three heatsinks**. I kept three, as in my original CAD.

**An insight from modelling it.** The centre-stack channels are **closed at the bottom** by the vapour chamber and **closed at both ends** by the 0.5 mm rims, so air can only enter and leave through the top. The hand calculation conservatively credits it with no convective cooling at all. The CFD will show how much heat it actually rejects; that is one of the questions the simulation is built to answer.

## Decision 7: Liquid metal between die and cooler

NVIDIA uses a liquid-metal thermal interface material on the 5090 FE, sealed by a gasket so it cannot escape onto the board. With an assumed bond line of 50 µm and k = 40 W/m·K over my 1,292 mm² pad, it costs only **0.6 K at 575 W**. That is why it is worth the manufacturing trouble: good thermal paste would cost several times that. I leave it out of the CFD geometry and represent it, if needed, as a thin-wall contact resistance.

## The whole heat path, predicted

![Resistance network](../renders/charts/resistance_network_light.png)

    T_die = T_in + P (R_TIM + R_VC + R_HP + R_fins->air)
          = 25 + 575 x (0.0010 + 0.0310 + 0.0075 + 0.0375)
          = 69.2 C        (open bench, 25 C inlet, all 575 W at the die)

The fins-to-air term uses an effectiveness-NTU treatment, which accounts for the air heating up as it passes through the stack: NTU = hηA/(ṁc_p) = 1.10, ε = 0.67. This 69 °C is the number my CFD will try to confirm, or explain why not.
