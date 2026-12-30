ASSET      PR_Camera1996
CATEGORY   prop, hero handheld 1996 35mm SLR film camera with hot-shoe flash
VIEWS      ref/front.png: front orthographic, az 0, el 0, lens 0, subject height 0.717, ground 0.121
           ref/side.png: right-side orthographic (looking from +X toward -X, lens pointing left / -Y), az 90, el 0, lens 0, subject height 0.719, ground 0.119
           ref/back.png: back orthographic, az 180, el 0, lens 0, subject height 0.727, ground 0.162
           ref/hero_34.png: three-quarter perspective hero concept, az -32, el 18, lens 55, subject height 0.850, ground 0.074
SCALE      Real-world 35mm mechanical SLR (Nikon FM2 / Pentax K1000 class): main body width 0.142 m (411 px in ref/front.png -> 0.0003455 m/px). Total width with strap rings 0.1475 m; total height (baseplate bottom to flash top) 0.1270 m (367.5 px); total depth (lens front to eyepiece back) 0.0964 m (279 px). Scale used: 1 unit = 1 m (Roblox import converts at 1 stud = 0.28 m).
PROPORTIONS
           1. Total height / body width = 0.1270 / 0.1420 = 0.894 (front.png)
           2. Total depth / total height = 0.0964 / 0.1270 = 0.759 (side.png)
           3. Main body height (baseplate to top deck) / total height = 0.0719 / 0.1270 = 0.566 (front.png)
           4. Pentaprism top height / total height = 0.0940 / 0.1270 = 0.740 (front.png, side.png)
           5. Flash head height / total height = 0.0221 / 0.1270 = 0.174 (front.png, side.png)
           6. Flash head width / body width = 0.0456 / 0.1420 = 0.321 (front.png)
           7. Flash head depth / total depth = 0.0463 / 0.0964 = 0.480 (side.png)
           8. Body depth (without lens) / total depth = 0.0356 / 0.0964 = 0.369 (side.png)
           9. Lens outer diameter / body height = 0.0598 / 0.0719 = 0.832 (front.png, side.png)
           10. Lens protrusion / total depth = 0.0577 / 0.0964 = 0.599 (side.png)
           11. Lens & pentaprism X offset from body center = +0.0074 m (+5.2% of body width, front.png)
           12. Baseplate height / body height = 0.0062 / 0.0719 = 0.086 (front.png)
           13. Top plate height / body height = 0.0145 / 0.0719 = 0.202 (front.png)
PARTS      In construction and overlap order:
           1. PR_Camera1996_Body_LOD0 (main leatherette chassis + brushed gunmetal top plate, bottom plate, pentaprism housing, rear film door & memo frame, strap lugs/rings, front self-timer lever, lens release button, flash sync port) — separate: no (unified rigid body with material slots), rigid, attaches to root, pivot at ground center (0,0,0)
           2. PR_Camera1996_Lens_LOD0 (bayonet mount collar, stepped 50mm lens barrel, aperture ring, ribbed focus ring, recessed front filter thread) — separate: yes (or material-grouped on LOW, kept distinct in HIGH for clean baking), rigid, attaches to body front at (0.0074, -0.0178, 0.0360)
           3. PR_Camera1996_LensGlass_LOD0 (convex recessed dark coated front lens element + optical viewfinder glass) — separate: yes (independent glass shading, excluded from opaque bake sources), rigid
           4. PR_Camera1996_Controls_LOD0 (shutter speed dial, shutter release button, film advance lever, rewind knob & folding crank) — separate: yes in HIGH, merged into body or kept clean in LOW, rigid
           5. PR_Camera1996_Flash_LOD0 (hot-shoe foot, knurled locking ring, angled stalk, rectangular matte-black flash housing) — separate: yes, rigid, attaches to pentaprism top hot-shoe
           6. PR_Camera1996_FlashLens_LOD0 (clear ribbed Fresnel flash window) — separate: yes (independent translucent/emissive-ready shading for gameplay flash stun), rigid
SILHOUETTE
           1. Rectangular 35mm SLR chassis with triangular metal strap rings on left & right sides
           2. Stepped angular pentaprism peak topped by the stalk-mounted rectangular hot-shoe flash head
           3. Prominent protruding cylindrical 50mm lens barrel centered slightly right of body midline
           4. Asymmetric top-deck mechanical silhouette (rewind crank on +X, shutter dial & advance lever on -X)
MATERIALS
           - Brushed Gunmetal / Satin Silver Metal (top plate, bottom plate, pentaprism, strap lugs, mount ring): dark cool-pewter metallic (#6C6F70), Metallic 0.85, Roughness 0.36–0.46 with subtle edge wear & directional brushed grain
           - Matte Black Pebbled Leatherette (body wrap, film back door): charcoal-black (#1D1E20), Metallic 0.0, Roughness 0.78–0.88 with fine pebble bump
           - Matte Black Anodized Aluminum / Rubber (lens barrel, focus/aperture grip rings, flash housing, dials, viewfinder rubber eyecup): deep matte black (#18191B), Metallic 0.15 on anodized rings / 0.0 on rubber, Roughness 0.55–0.82
           - Multi-Coated Lens Glass (front optical element & viewfinder): deep blue-green dark glass (#0B1C1B), Metallic 0.0, Roughness 0.06, subtle specular tint
           - Ribbed Fresnel Flash Window: frosted clear glass/acrylic (#D8DDD8), Roughness 0.18, subtle vertical rib normal, ready for gameplay flash glow
           - Strictly ZERO brand logos, letters, or numbers (Roblox moderation policy).
ARTICULATION
           Static handheld prop (no skeletal deformation needed). Sockets: SOCKET_grip (right-hand hold on -X side of body), SOCKET_flash (front center of Fresnel flash window, +Y forward along -Y lens axis for gameplay flash emitter), SOCKET_lens (front center of 50mm lens for photo raycast/viewport).
INFERRED
           - Underside of baseplate (tripod thread recess, battery cap coin-slot) — not shown in any view; inferred from standard 1990s mechanical 35mm SLR (Nikon FM2 style) flat baseplate with flush recessed circles.
           - Top-down exact layout of shutter dial, film advance lever sweep angle, and rewind crank hinge — partially seen in hero_34.png and front/back views; exact top plan inferred from those three views.
           - Left-side (-X) depth profile — inferred symmetric to right-side (+X) body profile, minus the rewind crank and plus the film advance lever & shutter release.
TARGET     Roblox Studio (Desa Jagad Liya, 1996 survival horror), GLB export (1 unit = 1 m), hero handheld prop tier: LOD0 <= 3,500 tris (aim ~2,200–3,000 tris for crisp first-person held view), LOD1 <= 1,000 tris, 1024x1024 baked PBR maps (BaseColor sRGB, Normal OpenGL Non-Color, Roughness Non-Color, Metallic Non-Color, AO Non-Color). Gameplay camera: first-person held view (~256–320 px on screen) and 3rd-person/table pickup (~128 px).
