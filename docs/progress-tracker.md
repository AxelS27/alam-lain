# PROGRESS TRACKER — *DESA JAGAD LIYA* (1996)

> **Dokumen Acuan:** [docs/story-master.md](story-master.md) (v2.9) · [docs/exploration-design.md](exploration-design.md)
> **Cara Pakai:** Ubah `- [ ]` menjadi `- [x]` setiap kali item **selesai dibuat & diverifikasi di Roblox Studio** (`screen_capture` / playtest). Jangan centang item yang baru setengah jadi atau belum dites.
> **Target Durasi Game Penuh:** ± 3,5 Jam (`205–230 menit`) — Solo & Co-op 1–4 Pemain (**Session-Based**, tanpa DataStore/checkpoint permanen).

---

## Ringkasan Progress Global

| Milestone / Babak | Sub-Bagian | Status | Catatan Singkat |
| :--- | :--- | :---: | :--- |
| **M0 — Core Engine & Cross-Cutting** | Engine dasar + Sistem Act 1–4 | `IN PROGRESS` | Fondasi core, `NpcBehaviorService`, `WorldBarrierService` (+3-layer outer borders), `HorrorDirectorService` (6 tipe scare) sudah live; tinggal *Close Watcher*, *Roll Film*, *Hold Breath QTE* & *Lentera Pusaka* |
| **M1 — PROLOG (Map 1)** | Prolog Full (`15–20 mnt`) | `DONE` | Playable penuh (1–4 player Motor/Car, `SQ-01`, Pak Warsito cutscene, gubuk scare, fuel minigame, Tunnel Act 6, F8 Skip/Rewind) |
| **M2 — ACT 1 (Desa Sore)** | **1A** Bangun & Drone View (`B18`) | `DONE` | Playable penuh & terverifikasi (bangun duduk di kasur + `[SPACE]`, 4/4 inspect 3D + Decal foto + jam `15.30`, ketukan deterministik Mas Darma, cutscene doorway, 5-Shot Drone pre-streamed hard-cut, kelanjutan di depan pintu kamar → `Act1_IkutiKangDarma`, menu nested `F8`) |
| **M2 — ACT 1 (Desa Sore)** | **1B** Escort `B17` & `DOC-01` | `DONE` | Playable penuh & terverifikasi (Escort Mas Darma `B18`→`B17` santai `6.6 studs/s`, cutscene `B17` [`Camera35mm` siap; Senter & HT digeser ke pasca-`SQ-04`], 14 warga ambient + `BuSari` voice `Aoede` perempuan, arah *landmark*, barrier `Act1_Sore`, `DOC-01` → `Act1_TemuiBuLastri`, `F8 → ACT 1 → 1B`) |
| **M2 — ACT 1 (Desa Sore)** | **1C** Bu Lastri (`B01`) & `SQ-04` (`B12`) | `DONE` | Playable penuh & terverifikasi (3-ketuk pintu depan `B01` + cutscene ambang pintu + escort `Door_KamarLaras`, `NOTE 02`/`FotoKeluargaLaras`/`DOC-02` #1, `SekringBengkel_1..2` tersembunyi di lemari/rak + `KunciPas` datar di meja + lampu `B12` aktif, simulasi *Unbar* `PalangKayu` & fix glitch `Door_Back`, minigame 3-tahap `Bengkel_KotakSekring_SQ04` → daya `B17` + dusk `17.25` + Senter/HT/`1 Bandage`, objektif 1-per-1 + `waypointMode`, TTS `Act1C_VoiceAtlas_A`/`B` Group `927479567`) |
| **M2 — ACT 1 (Desa Sore)** | **1D** Desa Sore (`SQ-02/03/05`, `DOC-02`, Lurah) | `TODO` | Interior `B04`/`B03`/`B07`/`B16`, nisan `L04`, `ChainTestWall` `L05`, papan `B15`, warga ambient |
| **M2 — ACT 1 (Desa Sore)** | **1E** Stealth `B16` (`DOC-03`) & Horror `B15_SDDesa` | `DONE` | Saved **`v967`**: **Canonical TTS unification** (`gemini-3.8-flash-tts` + `SpeechMetadata`, zero `flash-lite-tts`): `DJL1996_Act1E_Canonical_VoiceAtlas` **`139894406463012`** (`32/32`, `257.70s`, `Approved`) + `DJL1996_Act1M44_Canonical_VoiceAtlas` **`88997222678079`** (`25/30` Act 1B–1D `Missing44`, `203.08s`, `Approved`), 13 monolog interaksi berisik dibisukan di `Act1EStoryModule`, **0** ref `119397173858198` `Rejected` tersisa. *(Belum mulai Act 2A — tunggu sisa 5 klip Act 1 + verifikasi telinga.)* |
| **M3 — ACT 2 (Malam & Pulau)** | **2A-1** Desa Kosong & 3 Rumah (`B06`, `B19`, `B08`) | `TODO` | `DOC-04` Part 1, poltergeist 2 lantai `B06`, brankas `1978`, `NOTE 07` (`B19`), jendela Obeng `B08` |
| **M3 — ACT 2 (Malam & Pulau)** | **2A-2** Chase Penari Merah & Barat Laut (`B09`, Gubuk) | `TODO` | Model & AI Penari Merah (`L02`→`B12`), QTE ganjal pintu, `B09` minyak tanah, `SW_WoodcutterGubuk` Kapak |
| **M3 — ACT 2 (Desa Kosong)** | **2B** Dusun Selatan, Badai Sawah, Pulau & Bendungan (**Mas Darma Selamat!**) | `TODO` | Map & 5 bangunan PBR Dusun Selatan (`D01–D05` + interior + pintu + saklar) sudah selesai; tinggal clue/pickup story Act 2B, *Scarecrows* petir (`B11`/`B22`/`B23`), `L07`/`B13`, `L06`, `B24`, `B14`, `L05`, `B10`, `RiverDam_3D` + `B25` & pelarian selamat bareng Mas Darma |
| **M3 — ACT 2 (Desa Kosong)** | **2C** Batas Utara (`B03`, `B20`, `L03`, `B07`, `L04`, `L08`) Buka `MulutGoaSela` | `TODO` | *Looping Fog* vs Lentera Pusaka, puzzle panel `1951–1996` (`B07`), nisan baru `1996` (`DOC-05` #1), stealth Makam `L04` + sumur, lepas segel `L08` pembuka `MulutGoaSela` |
| **M4 — ACT 3 (`GOA SELA`)** | **Act 3** Labirin Gelap `Map3_GoaSela` & Penumbalan Laras di `Watu Sela` | `IN PROGRESS` | 3D Maze 90-sel 3 sektor + 6 aset Blender PBR + cutscene hipnotis runtuhan `MulutGoaSela` sudah live; tinggal AI *Bayangan Sela*, cutscene warga menumbalkan Laras di `Watu Sela` (`DOC-05` #2) → tersedot ke Alam Lain |
| **M5 — ACT 4 & EPILOG** | **4A** Alam Lain (*Jagad Liya*), **Cutscene Ratu Diarak Prajurit** & Selamatkan Laras | `TODO` | Preset atmosfer *Jagad Liya*, **Cutscene Sang Ratu diarak Prajurit Kraton**, jalur tikus indoor + siluet Ratna, sadarkan Laras (`FotoKeluargaLaras` + `SQ-06`) |
| **M5 — ACT 4 & EPILOG** | **4B** Kejaran Prajurit, Kabur Gagal, **Pengorbanan Mas Darma** & Epilog Polisi + Makam | `TODO` | Dikejar Prajurit Kraton → kabur gagal/terpojok → **Mas Darma berkorban** meloloskan Raka & Laras → **Epilog warga diperiksa polisi** + **pemakaman Mas Darma di `L04`** |
| **M6 — QA, Dev Tools & Release** | Skipper, Co-op QA & Polish | `TODO` | Chapter skipper Act 1–4 (khusus Studio dev), co-op 4-player test, mobile culling check, audio/moderation audit |

---

# MILESTONE 0 — FONDASI ENGINE & SISTEM LINTAS-ACT

## 0.1 Core Runtime & Survival Systems (Sudah Berjalan)
- [x] First-person camera, movement (`Walk 11 / Sprint 20 / Crouch 6`), head-look & footsteps sync (`CharacterSyncService`)
- [x] `AntiCheatService` (noclip/speed/hover protection + `AllowTeleport` & vehicle exemption)
- [x] `InventoryService` & `GameConfig.Items` (1–4 player co-op policies, `DropOnDisconnect`, `MaxCarryItems = 8`)
- [x] `HolsterService` (visible holstered gear di pinggang/punggung R15) & `InspectController` (3D inspect)
- [x] `FlashlightService` & `FlashlightController` (toggle, battery, head-shadow proxy)
- [x] `CameraService` & `CameraController` (`Camera35mm` SLR viewfinder, 12-frame counter, flash burst & stun metadata)
- [x] `HTRadioController` (VHF walkie-talkie rig, tuning & PTT)
- [x] `BandageService`, `LivesService` (`Easy/Medium/Hard/Nightmare`, `ReviveKit`) & `DeathScreenController`
- [x] `DoorService`, `LockService` & `KeyRegistry` (server-authoritative door tweening, lock/key validation)
- [x] `InteriorPropService` & `InteriorPropController` (`HingeDoor`, `Drawer`, `HingeLid`, `LiftLid`, `LightSwitch`, `FuseBox`, `TvToggle`, `RadioToggle`, `OilLamp`, `StoveFire` + `InteriorPropsShowcase_1996`)
- [x] `DialogueService`, `DialogueController` (2-line rule) & `NpcExpressionController` (Dynamic Head, lip-sync, Mbah auto-hunch)
- [x] `ObjectiveService`, `ObjectiveHudController` & `TabMenuController` (`JOURNAL` live sync + 3D paper note reader)
- [x] `WeatherService`, `WeningLightingPresets`, `RainController`, `AmbienceController`, `FlickerLampController`, `WildlifeAmbienceController`, `MobileOptimizer`

## 0.2 Sistem Lintas-Act yang Masih Harus Dibangun (Prasyarat Act 1–4)
- [x] **`NpcBehaviorService` (Server + Client Sync):**
  - [x] Mode `Escort` (`PathfindingService` + waypoint, kecepatan adaptif, minimal 1 pemain di dekat NPC untuk memicu, berhenti & menoleh memanggil jika seluruh pemain tertinggal > `22 studs`, lari cepat saat chase)
  - [x] Mode `Patrol` (rute titik-ke-titik + cone deteksi senter/penglihatan untuk Pak Slamet)
  - [x] Mode `AmbientVillage` (idle/duduk/ngobrol sore hari + bulk despawn bersih saat Act 2A)
  - [x] Mode `ContextualReaction` (reaksi kaget saat difoto flash kamera 35mm, teguran batas utara)
- [ ] **Sistem Validasi Foto Jurnalistik `DOC-01..DOC-05` (`CameraService` Extension + `PhotoTargetData`):**
  - [x] Raycast/frustum check target `PhotoTarget` saat shutter ditekan (jarak, sudut pandang, line-of-sight, flag `RequireNoFlash` untuk `DOC-05` #2)
  - [x] Simpan status foto di `JOURNAL` / Log Liputan (sinkron live ke `TabMenuController` *Liputan 35mm*)
  - [ ] Sistem *Roll Film 35mm* pickup di map (refill frame kamera) + [x] 1 frame cadangan darurat khusus foto bukti
  - [x] Hook **`Camera Flash Reveal`**: saat flash `0,16s` menyala di `FlashRevealTarget`, munculkan model siluet singkat lalu hilangkan
- [x] **AI `HorrorDirectorService` & `AmbientScareController` (*Dynamic Ambient Paranoia*):**
  - [x] Tension & Cooldown Budget (`42–150 dtk` antar kejadian dengan breather sawtooth, skala per Act `Act1_Sore → Act4_JagadLiya`, auto-pause saat cutscene/dialog/inspect/motor/Map 1)
  - [x] Tipe 1: *Distant Watcher* (model hantu Creator Store tersanitasi 0-script `ReplicatedStorage.HorrorTemplates.DistantWatcherModel` grounded flush `gap=0.00` di jarak `85–118 studs` ujung kabut, meluncur halus & lenyap jika dipandang `> 1,85 dtk` atau didekati `< 48 studs`, **client-local** untuk co-op)
  - [x] Tipe 2: *Phantom Stalker Footsteps* (`2–3` langkah material-matched `0,38 dtk` setelah player berhenti, `7–11 studs` di belakang punggung, langsung berhenti jika menoleh)
  - [x] Tipe 3: *Indoor Poltergeist Ringan* (ketukan dinding/jendela, derit kayu balok, atau langkah pelan di atas plafon)
  - [x] Tipe 4: *Outdoor Audio Traps* (suasana hutan mencekam, kentongan kayu 1x, gemerisik semak di sisi samping)
  - [x] Tipe 5: *Equipment Dread* (HT statis 1,9 dtk lembut, atau 1x redup senter WCAG-safe `0,55 dtk` + dengung bohlam)
  - [ ] Tipe 6: *20% Micro-Threat* — [x] aturan **"Jangan Noleh!"** (`-20 HP` shock terukur & server-authoritative jika menoleh `>120°` dalam `3,6 dtk`), [ ] **Close Watcher** (matikan senter/jongkok 3 dtk atau tembak Flash 35mm)
- [x] **Sistem Anti-*Sequence-Break* Alami (`WorldBarrierService` + `WorldBarrierController`):**
  - [x] Zona arus dingin Sungai Timur (`Terrain Water` `X=1915..2015`): dorong balik ke tepi barat + *cold vignette* + monolog Raka sampai `RiverDam_3D` ditutup
  - [x] Zona ***Looping Fog (Pedut)*** di `L03_OldBanyan`: kabut menebal + gamelan + rotasi/teleport halus kembali menghadap desa jika melewati batas tanpa **Lentera Pusaka** menyala
  - [x] Pintu rumah warga terkunci dengan respon ketuk kontekstual di Act 1 Sore (`StoryLocked` — collider jendela/pagar khusus per map dipasang bertahap per Act)
- [ ] **Mekanik Survival Tambahan:**
  - [ ] **Hold Breath & Cover QTE** (bersembunyi di lemari/kolong/gubuk sawah/nisan dengan QTE tahan napas box-free `RobotoMono`)
  - [ ] **Lentera Minyak Pusaka (`LenteraPusaka` Tool)** + mekanik isi minyak tanah (`KeroseneCan`) + radius anti-kabut *Pedut* & anti-*Environmental Drain*
  - [ ] **Item Templates Baru** di `ReplicatedStorage.ItemTemplates` & `WorldItemTemplates`: sudah selesai `Note02_BukuGambarLaras`, `FotoKeluargaLaras`, `KunciPas`, `SekringBengkel_1`, `SekringBengkel_2`, `NampanKopi`, `RollFilm35mm`, `KunciRuangGuru`, `KunciKelas1`, `KunciKelas3`, `KunciKamarDarma`, `KunciBelakangLurah`, `KunciGudangHutan`, `Screwdriver`, `KotakPensilLaras`, `Note05_CatatanGuru1966`, `Note06_BeritaAcara1981`, `BukuKasSesajen`; tersisa `BoltCutter`, `ValveWheel`, `Fuse30A`, `KeroseneCan`, `LenteraPusaka`, `KunciGudangTimur`, `KunciGerbangMakam`, `KunciBelakangSesepuh`, `BonekaLaras`, `Segel1_Keris`, `Segel2_KunciTembaga`, `Segel3_Lonceng`, plus `Note03`, `Note04`, `Note07`–`Note10`
  - [x] **One-Way Barred Door (`BarredDoor`)** di `DoorService` (terkunci dari sisi luar dengan pesan *"Pintunya dipalang kayu dari dalam."*, bisa dilepas permanen dari sisi dalam)
  - [ ] **Generic QTE Controller** (box-free `RobotoMono` ala `MotorHintsUI`: tap ritmis, hold-putar katup, hold-tahan pintu, kerek senyap)

> *(Catatan Arsitektur: Game ini sengaja **session-based — tanpa DataStore save/load dan tanpa checkpoint permanen**.)*

---

# MILESTONE 1 — PROLOG: *Senja di Jalan Hutan* (Map 1 | 15–20 Menit)

- [x] **Map 1 Blockout & Lingkungan:** `Workspace.Map1_Blockout` (`M1_B01_WarungMbahNingsih`, `M1_B02_PosPantau`, `M1_B03_GubukJalan`, jalan S-curve, `M1_L05_TunnelApproach`), cuaca `17.44` dusk + gerimis terkunci
- [x] **Cutscene Intro & Kendaraan:** 3-beat blackscreen teks, multi-POV cruise 20 km/h, mogok `Fuel = 0%`, dynamic Motor (1–2p) vs 4-Seat Wagon (3–4p), `MotorHintsUI`, Kick-Start QTE
- [x] **Objektif `Prolog_CariBantuanWarung` & `Prolog_BantuWarung` (`SQ-01`):** Dialog dinamis Mbah Ningsih & Pak Karno, `SapuLidi` + 2-bone arm IK, 12 tumpukan daun, kayu bakar, `UnderBenchClue` + `Note01_Kliping1978`, `1 Bandage`
- [x] **Objektif `Prolog_CariBensin`:** Gembok `GubukDoor`, baca `GubukKeyNote`, `GubukKey` di Pos Pantau, **Cutscene FP Pak Warsito** (~12.2 dtk), **Gubuk Door Bang Scare** saat kembali, `EmptyFuelCan` → `FuelFillController` drum bensin minigame → `FuelCan`
- [x] **Objektif `Prolog_KembaliKeMotor` → `Prolog_MenujuTerowongan` → Ending:** Refuel hold-`F`, Kick-Start QTE, masuk terowongan, montase udara + Title Card, **Act 6 Fake-Out FP Lorong 1978 (`TunnelCutsceneCorridor_1978`)**, fade-to-black pingsan → `MapTransitionService:TransitionToVillage`
- [x] **Co-op Sync & Dev Tool:** `TeamPrologueStage` anti-sequence-break + `F8` Skip/Rewind Objective UI

---

# MILESTONE 2 — ACT 1: *Desa yang Hidup, Namun Bungkam* (45–50 Menit)

## Act 1A — Bangun di Rumah Mas Darma (`B18`) & Drone View Desa
> **Objektif:** `Act1_CariTahuKeberadaan` → `Act1_IkutiKangDarma`
- [x] **Skrip Dasar (`Act1IntroService` + `Act1IntroController` + `Act1IntroEvent`):** Bangun duduk di kasur dengan double-blink + head lift + `[SPACE]` bangkit, `Act1_WakeUp_Monologue`, ketukan deterministik setelah subtitle inspeksi ke-4 selesai + jeda napas `1,35 dtk`, full letterbox cutscene Mas Darma, **5-Shot Village Drone Cutscene** pre-streamed (`RequestStreamAroundAsync`) dengan **hard cut** (tanpa fade hitam antar-shot), kelanjutan percakapan tetap di depan pintu kamar (`Act1_KangDarma_AfterDrone`), & akses lewat menu nested `F8` (`ACT 1 → 1A`)
- [x] **Rewire ke `B18_RumahTigaLantaiB.Interior` (1 Lantai Baru):** `Act1IntroService` di-rewire penuh ke `B18.Act1IntroNodes`, `B18.Interior`, dan `B18.Doors` (`Door_KamarTamu` swing `-95°`, `Door_Front`, verified Creator Store SFX)
- [x] **Props & 4 Inspectables Kamar Tamu (`KamarTamu` di `B18.Act1IntroNodes`):** `Inspect_TehMinyak` (gelas teh uap hangat + botol minyak kayu putih 3D `InspectOnly`), `Inspect_JamDinding` (`15.30` + detak ambient 3D `InspectOnly`), `Inspect_FotoRatna` (figura kayu 3D + custom Roblox Decal `18746593368` `InspectOnly`), & `Inspect_JendelaKamar`, plus `BedroomDustMotes` VFX
- [x] **Spawn Anchor & Trigger Pintu Kamar (`Door_KamarTamu`):** Anchor `WakeUpSpawnAnchor`, `PlayerMeetingAnchor`, `DarmaHallAnchor`, `DarmaMeetingCamAnchor`, pintu kamar terkunci selama inspeksi `0/4..3/4`, terbuka pelan otomatis saat Mas Darma datang setelah `4/4`
- [x] **Transisi ke Act 1B:** Setelah `Act1_KangDarma_AfterDrone` selesai di depan pintu kamar, objektif beralih ke `Act1_IkutiKangDarma` (`BENGKEL Mas Darma`) & kedua pintu rumah terbuka bebas
- [x] **Lighting & Cuaca Act 1 Sore:** Preset `15.30` sore hangat pasca-hujan + lampu tungsten hangat dalam rumah Mas Darma (`B18`)
- [x] **Verification Act 1A:** Uji playtest lengkap lewat menu nested `F8` (`ACT 1 → 1A`: 3D `InspectUI` wrapped title + `Q` close, timing deterministik `7,68 dtk` setelah inspect #4, `Act1_KangDarma_Intro`, Drone pre-streamed hard-cut bebas HUD, `Act1_KangDarma_AfterDrone` di pintu kamar, nol error konsol) + `screen_capture` & `save_place`

## Act 1B — Escort Mas Darma (`B18` → `B17`), Serah Terima Alat & `DOC-01`
> **Objektif:** `Act1_IkutiKangDarma` → `Act1_PotretAwalDesa` (`DOC-01`: 3 foto)
- [x] **Map, 3D Modelling & Props:**
  - [x] **Bangun/tempatkan model `B04_WarungBuSari`** (model Blender baru unik `139667751368276` — bukan duplikat Warung Mbah Ningsih: warung bata-plester-kayu hijau tua 1996 berteras L + jendela bukaan topang + etalase kaca miring + atap genteng mitered hip, 12 convex-split MeshParts, 2048px PBR) lengkap dengan `Doors.Door_Front`, `Doors.Door_Back` (`StoryLocked` siap `SQ-02`), `SitSeat_Porch_1..3` & `SitSeat_East_1..2`, 29 prop makanan/minuman detail (`prop_warung_makanan_1996_high`, `106124362532520`: gorengan daun pisang + cabai rawit, nasi telur ceplok + kerupuk, kaleng krupuk blekan, toples jajanan, termos, nampan Teko Blirik + 2 kopi tubruk `Tray_KopiGorengan_SQ02`, kecap/sambal, pisang gantung), `Warung_TungkuPawon`, `Warung_LaciKasir_NOTE03`, serta `Sw_Warung` (`InteractiveLightSwitch`, default ON)
  - [x] **Dressing `B17_BengkelMotor`:** Parkir fisik **`B17_ParkedMotorRaka`** di halaman depan bengkel (statis permanen tanpa tag `DrivableMotorcycle` / tanpa seat sepanjang Act 1–4), papan nama `"BENGKEL MAS DARMA"`, `Bengkel_MejaKerja` + `Bengkel_Toolbox` + `NOTE_04_Prop` (terkunci sampai Act 1E/Act 2), `Bengkel_KotakSekring_SQ04`, serta `Bengkel_Lampu` + `Sw_Bengkel` (`InteractiveLightSwitch`, default `IsOn = false` sampai `SQ-04`)
  - [x] **Model/Props Longsoran `L09_WestEntranceTunnel`:** `LandslideBlockade` (lereng lumpur, 17 batu vulkanik, pohon & batang tumbang, lampu portal + lentera badai, papan `"AWAS LONGSOR!"`, & `AntiClimbBarrier_Main`/`Crest` anti-loncat/anti-tembus) menutup total mulut terowongan barat (`Natural Lock #1`) + `PhotoTarget_DOC01_Longsor`
  - [x] Pasang `PhotoTarget_DOC01_Gerbang` di `GerbangWening_3D` & `PhotoTarget_DOC01_PusatDesa` di poros `B04`/`B02`/`B05`/`L02` (semua terverifikasi LOS & jarak di Playtest)
- [x] **NPC, Escort & Dialog:**
  - [x] **Escort Mas Darma (`NpcBehaviorService` + `Act1StoryService`):** Jalan kaki santai ~105 studs (`walkSpeed = 6.6 studs/s`, bebas pohon kamboja) dari depan `B18` ke `B17_BengkelMotor`, berhenti & menoleh kalau player tertinggal, memutar 2 beat dialog berjalan pas dengan jarak (tanpa freeze kamera)
  - [x] **Dialog di `B17_BengkelMotor` (`NPC_KangDarma` / `_Car`):** Full cutscene serah terima **Senter** & **HT (Saluran 3 — autentik 1996 tanpa telepon kabel)**, tease sekring lampu bengkel (`SQ-04`), reaksi tertutup soal anak Bu Lastri (tanpa spoiler `"Laras"`), lalu mengarahkan ke `DOC-01` & `B01_FamilyHouse` (+ re-talk kontekstual `DuringDOC01`/`AfterDOC01`)
  - [x] **Spawn Warga Ambient Sore:** Tempatkan `NPC_PakGito`, `NPC_MbokTini`, `NPC_MasBagus`, `NPC_PakKarno` (callback Prolog) dari `BaseplateNPCs_Ambient` di sekitar `B04_WarungBuSari` & `B02_Pendopo_3D` dengan cutscene singkat + `_Repeat` (plus fix `SeatService` nearest-seat agar `Warung_PakKarno` Map 1 tidak ketarik ke `B04`)
- [x] **Gameplay & Logic:**
  - [x] Sistem pengecekan `DOC-01` (`0/3` → `3/3` foto: Longsoran `L09`, `GerbangWening_3D`, Warga Pusat Desa) + smart progression + waypoint zona dinamis tersinkron ke `ObjectiveService` & `JOURNAL` → otomatis lanjut ke `Act1_TemuiBuLastri`
  - [x] Aktifkan barrier alami awal (`WorldBarrierService` mode `Act1_Sore`: arus dingin Sungai Timur, `Looping Fog` `L03`, pintu rumah warga terkunci kontekstual) + teguran batas utara `L03`
- [x] **Verification:** Playtest lengkap via `F8 → ACT 1 → 1B` (Escort `B18→B17`, cutscene `B17` + grant Senter/HT, foto `3/3` `DOC-01` → `Act1_TemuiBuLastri`, 0 error konsol) + `screen_capture` `B17`, `B04` + warga ambient, & `B02` + `save_place`

## Act 1C — Investigasi Bu Lastri (`B01`) & Tugas Bengkel Barat (`SQ-04` — `B12`)
> **Objektif:** `Act1_TemuiBuLastri` → `Act1_PeriksaKamarLaras` (`DOC-02` #1, `SQ-06` Part 1) → `Act1_PamitBuLastri` → `Act1_TemuiDarmaSQ04` → `Act1_BantuBengkelBarat` (`SQ-04`)
- [x] **Map, 3D Modelling & Props:**
  - [x] **Interior `B01_FamilyHouse`:** Ruang tamu (`Dalem_Kursi2` tempat duduk Bu Lastri, meja teh, lampu `Sw_Dalem`), **Kamar Tidur Laras** (`Door_KamarLaras` terkunci sampai diantar Bu Lastri, kasur anak, meja belajar, 3 sketsa krayon anak di dinding `SketsaLaras_01..03` + masking tape, `Note02_BukuGambarLaras` `111324399192768`, item `FotoKeluargaLaras` `106982712623964`, laci `InteractableProp`), dapur belakang
  - [x] **Interior `B12_RumahKayuBarat`:** Ruang utama, kamar & dapur (berisi pickup **`KunciPas`** `123452426152262` + **`SekringBengkel_1..2`** `103441615661017`), cutout pintu dapur belakang baru `b12_wall_right_back` (`78925464665647`) + `B12_BackSteps`, dan **Pintu Belakang berpalang kayu (`Doors.Door_Back`, `IsBarredFromInside = true`, `OpenAngle = 95`)** yang menghadap gang barat menuju `B09`
  - [x] **Props `B17_BengkelMotor`:** Panel sekring/kotak listrik bengkel (`Bengkel_KotakSekring_SQ04` + `Sw_Bengkel` ter-gate `LightSwitchService:SetHousePower`) terpasang dan menyalakan lampu tungsten hangat bengkel (`Brightness = 1.35`) di `SQ-04`
- [x] **NPC, Escort & Dialog:**
  - [x] Spawn **`NPC_BuLastri_House`** duduk mulus via `SeatService:NpcSit` di `Dalem_Kursi2` `B01_FamilyHouse` (`Workspace.StoryNPCs` `Persistent`, ekspresi sedih/gelisah via `NpcExpressionController`, nama pembicara `???` → `BU LASTRI` saat perkenalan)
  - [x] **Escort Bu Lastri:** Setelah dialog pembuka (`NPC_BuLastri`), Bu Lastri bangkit mulus (`SeatService:ReleaseSeat` + `hrp.Anchored = true` sampai `prepareNpcForWalk` atomik, nol jatuh/hilang) dan berjalan pelan (`useDirectWaypoints = true`, `disableJump = true`) mengantar Raka sampai depan `Door_KamarLaras` (*"Ini kamarnya, Mas... saya nggak kuat masuk lagi."*, `Act1C_BuLastri_DoorArrival`), membuka kunci pintu kamar, lalu **berjalan manual kembali ke kursi ruang tamu (`Dalem_Kursi2`)** dan duduk (`SeatService:NpcSit`)
  - [x] Dialog mulai **`SQ-06`** (Bu Lastri menitip agar barang kesayangan Laras dijaga jika ditemukan), **pamit wajib (`Act1_PamitBuLastri`)** di ruang tamu sebelum ke `B17`, & dialog **`SQ-04`** dari Mas Darma di `B17` (`Act1C_Darma_SQ04_Intro` / `_During` / `_Done`, zero spoiler `B12` & tanpa spoiler lemari/rak)
- [x] **Gameplay & Logic:**
  - [x] Foto sketsa kamar Laras (`PhotoTarget_DOC02_SketsaLaras`, `DOC-02` #1) + pickup `Note02_BukuGambarLaras` & `FotoKeluargaLaras` (`CanDrop = false` key story item, sembunyi lokal `LocalTransparencyModifier = 1` + prompt nonaktif setelah diambil agar terasa terambil tanpa merusak co-op!) → wajib `Act1_PamitBuLastri` → lanjut `Act1_TemuiDarmaSQ04`
  - [x] Alur `SQ-04`: Bicara Mas Darma (`B12Unlocked = true` → `Act1_BantuBengkelBarat`, checklist progresif per `group`: `Cari kunci inggris...` & `Cari 2 sekring keramik... (0/2)` tampil **bersamaan** di `group = 1`, lalu **`Perbaiki kotak sekring bengkel`** di `group = 2`, tanpa `buka_palang_b12` / tanpa spoiler lemari/rak) → ambil **`Kunci Inggris`** (`KunciPas`, terbaring datar di `Dapur_MejaMakan`) & 2 Sekring di `B12` → lepas palang pintu belakang `B12` sebagai *shortcut* eksplorasi opsional (`BarBrkt_L`/`R` menempel di `Door_Back.Leaf`, `PalangKayu` tidak muncul kembali setelah `WasUnbarred`) → **`Bengkel_KotakSekring_SQ04` tetap bisa di-inspect tanpa `Kunci Inggris`**, tetapi baut tidak bisa dibuka (notif amber `"HARUS PAKAI KUNCI INGGRIS..."` + `Act1C_SQ04_HoldWrench`) → perbaiki → lampu bengkel menyala + jeda tenang `8.4s` sebelum Mas Darma (`Act1C_Darma_SQ04_Done` tidak memotong Raka) + dapat `Flashlight`, `HTRadio` (Ch 3), `1 Bandage` + lanjut `Act1_KelilingPusatDesa`
- [x] **Verification:** Playtest Round 3 lengkap + NPC `TalkPrompt` gating + walk-anim & Zero-Snap TP audit (ketukan 1–3, buka pintu `B01`, `NPC_BuLastri`, escort anchored direct glide, & `DoorArrival` tercatat `LEAKS = 0` di `TalkPrompt.Enabled`, **`JUMPS = 0` tanpa TP balik ke pintu depan**, `WalkAnim 507777826@0.45 w=1.00` `walkSeen=44 / runSeen=0`; NPC ambient `DialogueService` `IsBusyInDialogue` + auto-restore terverifikasi pada `NPC_MasBagus_Village`; `Act1C_BuLastri_AfterRoom` bebas singgungan Mas Darma + `Act1C_Raka_LeaveB01` di `7.4s`, **100% Act 1C VO terpasang** via `Act1C_PatchAtlas_1996` `127694601155614`, checklist `group = 1` & `group = 2`, `Door_Back` nol bracket melayang, inspect FuseBox tanpa kunci inggris, `0` error konsol/audio) + `screen_capture` & `save_place`

## Act 1D — Keliling Desa Sore (`SQ-02`, `SQ-03`, `SQ-05`, `DOC-02` #2–#5 & Pak Lurah `B16`)
> **Objektif:** `Act1_KelilingPusatDesa` · `Act1_BersihkanMakamSore` · `Act1_RapikanMusholla` · `Act1_HadapPakLurah`
- [x] **Map, 3D Modelling & Props (16/16 aset Blender 5.3 + tekstur 1996 di-upload Group `927479567`):**
  - [x] **Interior `B04_WarungBuSari`:** Etalase gorengan, `Warung_TungkuPawon` (`StoveFire`), `Warung_RakDapur`, `Warung_LaciKasir_NOTE03` (`NOTE_03_Prop`), prop **`Tray_KopiGorengan_SQ02`** (siap interaksi `SQ-02`) + posisi `BuSari` digeser ke jendela kanan etalase (`X=1437.4`) bebas tiang tengah
  - [x] **Props `B05_PosRonda_3D`:** Radio tabung (`RadioToggle`), **`Kentongan_B05`** (`107198199296762`, `Act1D_Kentongan_Tap`), bangku jaga, meja kopi `SQ-02` + `KopiSajian_Slamet` ber-uap, serta lampu gantung tungsten **`PosRonda_LampuTeras`** (`Shadows=false`, `Brightness=1.35`)
  - [x] **Interior Teras `B07_JogloSesepuh`:** Meja tamu teras + `KopiSajian_Wiro` ber-uap, `WiroPorchSeat` & `Joglo_KursiTamu` sejajar (`dot=1.00`), pintu dalam terkunci, **`DupaTeras_B07`** tegak, & `Sw_Porch` menyala otomatis saat Act 1D dimulai
  - [x] **Props `L04_OldCemetery` (`SQ-03` & `DOC-02` #5):** 3 nisan khusus **`1951`** (`74209201896204`), **`1966`** (`101569548799311`), **`1981 R.`** (`137316132020677`) digeser bersih di depan `banyan` (`Z=-376`), **1 lubang tanah galian baru tanpa nama (`OpenGrave_LiangLahat`)**, `RumputNisan_1951/1966/1981` (`123877228602338`), 5 **`LeafPiles_SQ03`** menempel pas di permukaan `MainCobble`/terrain (`RequiresLineOfSight=false`, berbagi `SapuLidi` + `MakamBroomPrompt` non-`InspectPrompt`), serta `PhotoTarget_DOC02_Nisan`
  - [x] **Props `DOC-02` #2–#4 (Outdoor):**
    - [x] **`PapanPeringatan_L03`** (`105363084751172`, `"BATAS DESA · DILARANG MELINTAS LEWAT JAM 18.00"`) di `L03_OldBanyan` (`Act1D_Inspect_PapanBeringin` + `PhotoTarget_DOC02_PapanUtara`)
    - [x] Gerbang besi & rantai gembok `BridgeChainGate_L05` di `L05_RiverConcreteBridge` (`PhotoTarget_DOC02_RantaiL05`)
    - [x] Papan kayu dipaku silang di pintu `B15_SDDesa` + **`JejakSepatuKecil_B15`** (decal `125721182770024`, `Act1D_Inspect_JejakSepatu`) + `PhotoTarget_DOC02_PintuSD`
  - [x] **Interior `B03_Musholla` (`SQ-05`):** 3 **`Sajadah_1..3`** (`92711567976197`, lurus mulus `0.65s` `Sine.Out` ke `StraightCF` di atas karpet hijau), saklar lampu serambi `Switch_Teras`, **`GentongWudhu_SQ05`** (air naik mulus `+1.35` & reset tepat ke `3.940` saat `F8` jump)
  - [x] **Interior Depan `B16_BalaiDesa`:** Meja kerja Pak Lurah, kursi sejajar (`dot=1.00`), **`PapanPetaDesa_B16`** (`84614009575494`, menghadap lobi tengah papan pengumuman), `Door_Lurah` terbuka via `B16LurahUnlocked`, `Door_Arsip` tetap terkunci, & lampu `Switch_Teras`/`Switch_Lobi`/`Switch_RuangLurah` otomatis menyala saat `_enterAct1D_PakLurah` (`setBuildingSwitch` mendukung `LightSwitches` & `Lights`)
- [x] **NPC & Dialog:**
  - [x] Promosi tanpa duplikat **`NPC_BuSari_Village`**, **`NPC_PakSlamet_Village`**, **`NPC_Warga_MbahKarto`** (`IsElderly=true`, fix `SpeakerKey="MbahKarto"`), & spawn duduk **`NPC_MbahWiro_Joglo`** (`WiroPorchSeat`, auto-hunch), **`NPC_PakLurah_Balai`** (`Lurah_KursiLurah`) — semua ter-gate `DialogueService.IsNpcBusy`
  - [x] Dialog lengkap `SQ-02` (antar kopi `B04` → `B05` → `B07` → balik `B04` dapat **`RollFilm35mm`** [`138426701178187`, skala saku `0.58×`, `UnlimitedFilm=false`, reload `[R]` ≤ 6 frame] + unlock `B04.Doors.Door_Back` & `Leaf`)
  - [x] Dialog `SQ-03` (Mbah Wiro membuka gerbang & koridor aman *Pedut* `IsInSQ03CemeteryCorridor` dengan fade & turn-back lokal → lapor selesai → gerbang `L04` menutup hanya setelah semua pemain keluar koridor)
  - [x] Dialog `SQ-05` (Musholla sore) & wawancara Pak Lurah Suroto (defleksi formal & larangan liputan; `Act1D_DuskComplete` ditunda sampai cutscene Pak Lurah selesai meski `DOC-02` sudah `5/5`)
  - [x] Kunci & respon pintu warga (`B06`, `B08`, `B10`, `B19`, `B20` `StoryLocked=true/true`) & reaksi flash kamera kontekstual (`Act1D_Flash_*`, tidak menimpa emosi NPC saat `IsNpcBusy`)
- [x] **Progression & Lighting Shift:**
  - [x] Progresi waktu sore halus real decimal `ClockTime` **`17.42 (17.25) → 17.70 (17.42) → 17.97 (17.58) → 18.10 (18.06) → 18.25 (18.15 WIB)`** (fix `Act1IntroService` clearing `TimeLocked`/`WeatherLocked` di `Lighting` agar tidak dilawan `WeatherService`)
- [x] **Verification:** Audit `story-canon-auditor` (`169` sekuens, `0` bocor `"Ratna"`/kompas/em-dash/`...`), audit `luau-security-reviewer` (semua **27** temuan Critical/High/Medium/Low diperbaiki), verifikasi visual `screen_capture` 6 `Act1D_*` `CameraBookmarks` + `L03`, Playtest end-to-end (`SQ-02 → SQ-03 → SQ-05 → Pak Lurah → DOC-02 5/5 → RollFilm [R] → 18.15 WIB`, anti-exploit `CompleteSweep` 0-stroke ditolak, fix `DialogueController` `WalkSpeed=0` freeze, fix `EquippedItemHintsController` keycap `[F]`/`[R]`, `0` error skrip konsol) + `save_place`. *(Catatan: skrip TTS `scripts/build_act1d_voice_atlas.py` berisi `81` baris siap dijalankan menunggu reset kuota harian Gemini Free-Tier.)*

## Act 1E — Stealth Petang `B16_BalaiDesa` (`DOC-03`) & First Indoor Horror `B15_SDDesa` *(COMPLETE & VERIFIED)*
> **Objektif:** `Act1_SusupBalaiDesa` (`DOC-03`) → `Act1_KonsulDarmaArsip` → `Act1_AmbilObengB18` → `Act1_BobolSDDesa` *(Akhir Act 1 · `19.00 → 20.15 WIB`)*
- [x] **Map, 3D Modelling & Props (18/18 Blender 5.3 Assets & UV Textures Approved di Group `927479567`, tercatat di `build/asset-ids.json["act1e_1996"]`):**
  - [x] **Balai Desa `B16_BalaiDesa` — Tersebar Logis di 3 Ruangan & Fix 130 Kursi (`v923`):** Jendela samping terbuka (`b16_arsip_window_patch` `106497389153271`, `Window_Arsip_Stealth` `-34°`, `SmoothClimb` bezier + `AllowTeleport`), pintu dalam **`Door_Arsip` & `Door_Lurah` terbuka** (`B16ArsipUnlocked`/`B16LurahUnlocked` di `WorldBarrierService`, `Door_Front` tetap terkunci dari luar), kursi **`Lurah_KursiLurah`** diluruskan (`chairLookDotDesk=-1.00, seatLookDotDesk=1.00`), seluruh **`130` kursi `MapBlockout`** (termasuk `29` `B15` & `6` `B16` yg sebelumnya auto-sit!) diperbaiki **`Disabled=true, CanTouch=false, IsCustomBenchSeat=true, F/Custom`** + sweep pengaman di `SeatService:Start()`. Objektif **`"Cari barang tersembunyi di Balai Desa (0/2)"`** & **`"Foto berita acara 1981 di Balai Desa (0/1)"`**: (1) **`Ruang Arsip`**: **`BukuKasSesajen`** (*"Buku Kas Belanja Balai Desa"*, `PhotoTarget_DOC03_Kas` di samping mesin tik) & **`KunciMejaGuru`** (di `Arsip_LokerBerkas.LokerKananAtas`, seluruh 8 pintu `Arsip_LokerBerkas` & `B15.K2_LokerLaras` simetris); (2) **`Lobi / Meja Pelayanan`**: **`NOTE 06`** (`'R... binti Sumarno'`, `PhotoTarget_DOC03_Arsip` tegak menghadap lobi); (3) **`Ruang Lurah`**: **`KunciBelakangLurah`** (di laci `Lurah_MejaKerja.LaciAtas`, **`PropRider`/`FollowProp`**). Seluruh catatan masuk **inventori pribadi per-pemain** (`Catat Bukti` wajib foto dulu, toast `DisplayName`) & **hilang lokal di client pengambil** (`Act1E_HideLocalNode`/`Act1E_ResetLocalNodes`, tetap tampil di server/rekan).
  - [x] **Interior `B15_SDDesa` (`PreciseConvexDecomposition` di semua dinding/partisi berlubang + `b15_school_fixtures_patch` `134182108535431` menggeser fuse box keluar dari pintu `X=-21.0`):**
    - [x] Ventilasi kayu berbaut di dinding belakang (`b15_act1e_walls_patch` `131708399813339`, `VentilasiFrame`/`VentCoverVisual` `74806094563917`, `VentilasiLockProxy` `Boarded` 4 baut pakai `Screwdriver` *Obeng* — bisa diinspeksi tangan kosong dengan notif); **`v936`: `VentCrawlInPrompt`/`OutPrompt` & `VentStepCrate` dihapus** (tanpa tangga kayu; lompat+jongkok manual `CrouchController` `CROUCH_HIP_DROP=1.35` melewati tepi plint ke `Kelas 2`), `LockInteractController` dikunci **`isCompleting`** + delay `0.25s` agar klik `Q` saat baut ke-4 lepas tidak membatalkan buka ventilasi (dialog terhalang lemari dipicu oleh zone watcher tanpa prompt!)
    - [x] 3 ruang kelas + jalur dalam `Kelas 2 -> Door_K1_K2 -> Kelas 1 -> koridor WC -> Door_MasukRuangGuru` (terkunci `Padlock` **`KunciRuangGuru`** `det=+1.00`, dipasang di bukaan `z=-159`, dilengkapi papan **`RuangGuruSign_WC` `"RUANG GURU"`** & prompt **`"Pintu Dalam Ruang Guru"`** vs **`Door_Guru`** `"Pintu Depan Ruang Guru"` yang dipaku papan `DOC-02`), loker murid `K2_LokerLaras.LokerKiriBawah` berisi **`KotakPensilLaras`** (`84978059280283`, `SQ-06` #2), **`RakBuku_Vent`** digeser `+1.0` stud (`X[-12.45..-5.46]`) clear dari kisi louver & roboh menutupi ventilasi saat klimaks (`RakBuku_FallenCF`)
    - [x] Ruang guru (`v933` Opsi 1): panel **`FuseBox_RuangGuru`** (tag `InteractiveFuseBox` dicabut agar tunggal `FuseBoxAct1EPrompt` `F`/`Custom`), **`GuruMeja1LockProxy` dihapus** sehingga laci `Guru_Meja1.LaciAtas` terbuka normal berisi **`NOTE 05` (Catatan Guru 1966)** (`72892739236506`) & **`KunciGudangHutan`** (`73748881078470`), plus **`KunciKelasSD`** (label kertas `"KELAS 3"`, `KunciKelasSDPickup` di atas `Guru_Meja2`) untuk membuka **`Door_K2_K3`** (`Padlock`)
    - [x] Pintu keluar **`Door_Kelas1`** **tidak dipaku dari luar** — hanya memakai grendel besi karatan dari dalam (`Grendel_Kelas1` `72160570733547` + Clean Indicator QTE)
- [x] **NPC Patroli & Dialog (`Act1EStoryModule` + `Act1EClientController` + `26` sekuens `Act1E_*` / `38` baris `[text]`):**
  - [x] **Patroli Pak Slamet (`NpcBehaviorService:StartPatrol` + `SetPatrolPaused`):** Berkeliling `B05`–`B02`–`B16` bersenter aktif; menangkap pemain di sekitar `B16` saja (non-lethal, co-op aman: hanya pemain tertangkap yang ditegur & diantar balik ke `B05_PosRonda_3D`).
  - [x] **Prompt Jendela Tunggal `B16` & `KunciKamarDarma` → `B18` (`v925` → `v927`):** `ClimbOutPrompt` dihapus sehingga hanya **1 `ClimbInPrompt`** di `WindowSillPoint` yg otomatis berganti lokal per-client (`"Panjat Masuk Jendela"` / `"Panjat Keluar Jendela"`). **`KunciKamarDarma`** (onboarding 6-titik: `ItemTemplates`, `WorldItemTemplates`, `KeyRegistry`, `GameConfig`, `HolsterService`, `TabMenuController`; `v927` memperbaiki atribut kloning `KeyId="KunciMejaGuru"` -> `"KunciKamarDarma"` beserta deskripsi/nama di kedua template), **`B18.Doors.Door_KamarDarma`** dikunci sejak awal game (`Padlock`, `KeepLockVisual=true`, `v927` memasang `LockVisual` 5-part di gagang pintu dengan `Keyhole` menghadap koridor luar + `ActionText="Unlock"` + `onUnlockCheck` membaca `leaf.IsLocked` sebagai sumber otoritatif agar gembok langsung hilang & `buka_kamar_darma` tercentang saat dibuka), Mas Darma menyerahkan `KunciKamarDarma` (`Act1_AmbilObengB18`), dan **`ScrewdriverPickup_B18`** tersimpan di laci tengah `KamarDarma_MejaBelajar.meja_drawer_C_Node` (**`PropRider`/`FollowProp`**, `diff=0.0000`).
  - [x] Dialog Mas Darma di `B17` (`Act1E_Darma_Consult`, 8 baris: getar `17 Okt 1981`, motivasi Laras & riwayat teknisi ventilasi, nol bocor `"Ratna"`/`"adik"`; `v933`: baris 8 & `_Repeat` `[text]` tanpa alamat lisan `"RT 02 nomor 04"` — alamat hanya di objektif `Act1_AmbilObengB18` & `Act1_BobolSDDesa` `group=1 pergi_ke_sd`!) — menyerahkan **`KunciKamarDarma`** & membuka objektif **`Act1_AmbilObengB18`** setelah cutscene selesai.
- [x] **Horror Scripted Events & Audio (`B15_SDDesa` — First Indoor Horror!):**
  - [x] `StoryAct = "Act1_Petang"` (`PETANG_1815_PRESET` moody readable indigo `clock=18.08`, `HorrorDirectorService` level petang tipis)
  - [x] Saat `FuseBox_RuangGuru` dinyalakan: **lampu padam berurutan `Kelas 3 -> Kelas 2 -> Kelas 1 -> Ruang Guru`** + SFX listrik/kapur `ProSoundEffects` (`SFX_World`)
  - [x] ***Camera Flash Reveal #1*** (`OnFlashFired` + LOS raycast check di dalam `B15_SDDesa`; `RevealTransparency = 1` pada `HumanoidRootPart` siluet agar tak muncul kotak)
  - [x] Saat pickup `KunciGudangHutan`: **pintu `Door_K1_K2`/`Door_K2_K3` membanting + `RakBuku_Vent` roboh menutupi ventilasi + langkah kaki anak berlari + Clean Indicator `Act1EBoltQTEUI` (`200×3` `RobotoMono`, server-validated hits & `18/2s` `_boltQteLimiter`, `TouchStrikeArea` clear di atas `[Q] LEPAS`)**
    - [x] **Transisi Act 1 → Act 2A (Seamless `B18`, `v958`):** `EVENING_2010_PRESET` (`20.17` / `~20.10 WIB`), objektif 2 langkah berurutan `Act1_LaporDarmaSD` (`Masuk ke rumah Mas Darma (RT 02 · NO. 04)` `✓` → `Bicara dengan Mas Darma` di `B18.Interior.Tamu_Kursi3`, `PropSeat` `-0.18` flush, `K3-Meja` `1.21` studs) → usai `Act1E_Darma_AfterSD` (5 baris `[VO 123596724624501]`, `deadline = 120s`, disconnect-safe), **`ObjectiveService.ClearObjectiveAll()`** membersihkan HUD, Mas Darma berjalan `Heartbeat` + *smooth yaw lerp* memutari `Tamu_Kursi2` ke **`Door_KamarDarma`** (`Sw_KamarDarma` ON → masuk → tutup → `StoryLocked = true` + `CLICK_SFX_ID` + `Sw_KamarDarma` OFF), lalu *hidden swap* (tunggu rekan masuk / failsafe `12s`) memadamkan `B17/B16/B15/B04` (+ `StoveFireLight`)/`B05` (+ `PosRonda_LampuTeras`), `ClockTime -> 20.25` (`20.15 WIB`, `StoryAct = "Act2_Malam"`), dan keluar alami `Door_Front` memicu **`Act1E_EmptyVillage_2015`** (`123596724624501` `Approved`, `TimeLen = 79.23s`, tanpa `"bengkel"`, `0` error konsol).
  - [x] **Act 1 Canonical TTS Unification & Quiet Interact Pass (`v967`, Group `927479567`):** `scripts/build_act1_canonical_tts.py` (murni **`gemini-3.8-flash-tts`** + **`SpeechMetadata`**, tanpa fallback `flash-lite-tts`!) menghasilkan **`DJL1996_Act1E_Canonical_VoiceAtlas` (`139894406463012`, `32/32`, `257.70s`, `Approved`)** + **`DJL1996_Act1M44_Canonical_VoiceAtlas` (`88997222678079`, `25/30`, `203.08s`, `Approved`)**. 13 panggilan dialog interaksi berisik (`KunciRuangGuru`, `KunciBelakangLurah`, `KunciKelas1`, `KunciKelas3`, `KunciGudangHutan`, 3× `NeedKey`, `VentNeedScrewdriver`, `ClimbWindowIn`, `VentOpened`, 2× `Photo_DOC03_*`) dihapus dari `Act1EStoryModule` (diganti SFX + auto-toast `NotificationController` / zoom gembok `LockInteractController`). **5 ref `119397173858198` `Rejected` dihapus total (`0` error audio boot!).** *(Catatan: 5 klip minor Act 1 `Missing44` tersisa menunggu reset kuota harian: `Ambient_MbahKarto_Repeat[1]`, `Barrier_CemeteryClosedAfterSQ03[1]`, `Barrier_RiverDam_Gate[1]`, `NPC_BuSari[1,6]`. Catatan F0: `E_Fuse_02` & `E_FlashRev_01` sangat berbisik `voiced=0.05–0.08`, dan `E_RestAtB18_01` diset `soundVolume=1.00`.)*
  - [x] **Transisi Act 1D → 1E (`Act1_IstirahatKamarDarma`, `v916`):** Setelah wawancara Pak Lurah + `DOC-02` `5/5` (`Act1D_DuskComplete` ditahan penuh), objektif mengarahkan kembali ke kamar tamu Mas Darma (`B18_RumahTigaLantaiB`, `RT 02 · NO. 04`, `KamarTamu_Lampu` `BaseBrightness=0.95` otomatis menyala), duduk di `KamarTamu_Dipan.PropSeat`, lalu kamera `RenderPriority.Last` zoom halus ke **`JamDindingKamar`** (`LiveWallClock` — seluruh **15** jam dinding desa digerakkan `LiveClockController` 1:1 dgn `Lighting.ClockTime`, jarum detik & pendulum **Zero-Snap** terintegrasi kontinu melintasi `18.15 → 19.00 WIB` & mulus kembali berdetak `0° → 6° → ...` sesudah atribut `TimelapseActive`/`Progress`/`ClockTimeOverride` dibersihkan; `854` frame teruji, `MAX_DS = 5.15°`, `0.000°` snap!).
  - [x] **Verification:** `story-canon-auditor` (`PASS` zero `"Ratna"`, epistemic gates, polite 1996 Indonesian; semua temuan Medium/Low dibereskan), `luau-security-reviewer` (semua **15** temuan Critical/High/Medium + item Low dibereskan: `_shouldDarmaPromptBeEnabled` + `_bindDarmaB17Prompt`, `PreciseConvexDecomposition` + `AllowTeleport`, QTE limiter & server validation, `_b15Bound` guard, tag `InteractiveFuseBox` dicabut, `ZIndex` cancel button, `OnPlayerRemoving`, `playFade` lock guard, `_sessionToken`, `origTrans` di `LockInteractController`, semua 14 prompt `F`/`Custom`), Playtest + `Client` `screen_capture` (`B16` window, `B16` desk, `B15` rear vent, `B15` `IntDoors`, `B15` `RakBuku_Vent`, `Grendel_Kelas1`, Pak Slamet live catch cutscene, `Act1EBoltQTEUI`, `20.15` blackscreen card, `B18` clock zoom timelapse `rest_zoom_start`/`mid`, real `PETANG_1815_PRESET` `19.00` `bright=0.92`), `0` error skrip konsol, `_Act1EStaging` dibersihkan, `save_place` sukses (`v916`). *(Catatan TTS: `DJL1996_Missing44_VoiceAtlas` `83413005529547` **`Approved`**, namun **`DJL1996_Act1E_VoiceAtlas` `119397173858198` statusnya `Rejected` di moderasi audio Roblox** — perlu isolasi klip/re-upload sebelum rilis, plus `Act1D_RestAtB18` masih `[text]`.)*

---

# MILESTONE 3 — ACT 2: *Desa yang Ditinggal & Tragedi Pulau Kecil* (60–65 Menit)

## Act 2A-1 — Desa Kosong (`DOC-04` Part 1) & Investigasi 3 Rumah Warga (`B06`, `B19`, `B08`)
> **Objektif:** `Act2A_PeriksaDesaKosong` → `Act2A_SelidikiRumahWarga`
- [ ] **State Desa Kosong (`20.15`):**
  - [ ] `B04_WarungBuSari`: Kompor `StoveFire` masih menyala kecil, termos kopi `SQ-02` masih berasap, **`NOTE 03`** terselip di bawah gelas/laci belakang, `PhotoTarget_DOC04_DesaKosong`
  - [ ] `B05_PosRonda_3D`: Radio `RadioToggle` mendesis statis kosong, lampu pos nyala redup
  - [ ] Panggilan **HT Saluran 3** dari Mas Darma (*"Mas Raka! Tetanggaku hilang semua..."*)
  - [ ] Naikkan aktivitas **`HorrorDirector` ke `65%`** (sosok jauh, langkah belakang, dll.)
- [ ] **Interior & Event `B06_JogloLurah` (2 Lantai Terbesar):**
  - [ ] Pintu depan terkunci rapat; pintu belakang dibuka memakai **`KunciBelakangLurah`** (dari `B16`)
  - [ ] Dressing interior Lantai 1 (pendopo/ruang tamu, TV tabung `TvToggle`, dapur) & Lantai 2 (koridor, kamar terkunci, ruang kerja pribadi Pak Lurah)
  - [ ] **Poltergeist Indoor:** TV tabung menyala sendiri memutar statis + **pintu kamar Lantai 2 tiba-tiba digedor kencang dari dalam** (re-use pola door-bang `DoorController`) → saat dibuka kosong, hanya jejak kaki basah di lantai!
  - [ ] **Puzzle Brankas 4 Digit (`1978`):** UI input kode bersih box-free `RobotoMono` di meja kerja Pak Lurah → berisi dokumen bukti suap bendungan + **`1 Roll Film 35mm`** + catatan curiga soal pengirim surat kaleng
- [ ] **Interior & Event `B19_RumahKayuTengah` (Lokasi Eksklusif `NOTE 07`):**
  - [ ] Pintu depan dipalang dari dalam (`One-Way Barred Door`); jendela samping/pintu dapur bisa dibuka masuk
  - [ ] Dressing ruang tamu, dapur bertirai, meja sudut + tempat sampah (sobekan draf gagal), **`NOTE 07` (Draf Surat Kaleng)**
  - [ ] **Micro-Scare:** Radio `RadioToggle` menyala pelan sendiri + bayangan melintas cepat di balik tirai dapur; lepas palang pintu depan jadi *shortcut*
- [ ] **Interior & Event `B08_LimasanTimur` (Rumah Penjaga Jembatan):**
  - [ ] Pintu depan terhalang lemari; engsel jendela samping dicongkel memakai **`Screwdriver`**
  - [ ] Dressing kamar & meja jaga: **Buku Catatan Rantai Jembatan `L05`** (menjelaskan jembatan dikunci dari sisi timur & satu-satunya jalur darat lewat `L06` di ujung sawah memakai **Kapak**), **`1 Bandage`**, **`1 Roll Film 35mm`**
  - [ ] **Micro-Scare:** Lampu ruangan padam seketika tepat setelah membaca catatan
- [ ] **Verification:** Playtest seluruh 3 rumah indoor + cek tidak ada collision nyangkut di tangga 2 lantai `B06` + `screen_capture`

## Act 2A-2 — Mini-Arc Hantu Penari Merah (`L02` → `B12`) & Pojok Barat Laut (`B09`, Gubuk)
> **Objektif:** `Act2A_PenariMerah_Investigasi` → `Act2A_PenariMerah_Kejar` → `Act2A_PenariMerah_Kabur` → `Act2A_CariMinyakDanKapak`
- [ ] **3D Asset, Rig & AI Hantu Penari Merah (*Penari Sandekala*):**
  - [ ] Model & busana kebaya + selendang merah pucat (horor tradisional Jawa, bukan berdarah/gore agar aman moderasi Roblox)
  - [ ] Animasi: tari gemulai di bawah lampu jalan `L02_VillageSquare`/`B02_Pendopo_3D`, kepala menoleh patah saat Raka mendekat, lari mengejar lintas jalan utama, animasi menari kaku & menggaruk jendela luar `B12`
  - [ ] Audio `ProSoundEffects` / gamelan + gongseng pelan → berhenti mendadak → tawa lirih + derap langkah
- [ ] **Obstacle & Rute Chase Panjang (`L02` → `B05` → `B04` → gang `B06`/`B18` → `B12`):**
  - [ ] Pasang rintangan gerobak warung & peti kayu tumbang di jalan utama (harus disalip / dipotong lewat gang `SQ-04`)
  - [ ] **`[QTE]` Ganjal Pintu `B12_RumahKayuBarat`:** Tahan & dorong palang pintu kayu saat Penari Merah menggedor; setelah mereda, stealth keluar lewat pintu belakang `B12` (**Penari Merah kebal / tidak bisa di-stun oleh Flash Kamera 35mm**)
  - [ ] Trigger batas barat laut: Penari Merah menghilang permanen & tidak mengejar lagi + komentar HT Raka
- [ ] **Interior `B09_RumahBataUtara` & `SW_WoodcutterGubuk`:**
  - [ ] **Dressing `B09_RumahBataUtara`:** Siluet mengintip dari balik gorden jendela saat player mendekat dari luar; di dalam lampu padam + **jebakan audio *"Jangan Noleh!"*** (tangisan kamar belakang); lemari dapur berisi **`KeroseneCan` (Jerigen Minyak Tanah)** + **`1 Bandage`**
  - [ ] **Dressing `SW_WoodcutterGubuk`:** Pasang pintu/gembok `LockService` (`RequiredKey = "KunciGudangHutan"`), tumpukan kayu, pickup **`Axe` (Kapak)**
- [ ] **Verification:** Playtest full chase Penari Merah (uji kalah, uji flash kamera TIDAK men-stun Penari Merah, uji lolos lewat gang `B12`), uji pickup minyak tanah & Kapak + `screen_capture`

## Act 2B — Badai Sawah Selatan, Sungai, Pulau Kecil Timur & Rumah 2 Lantai `B10`
> **Objektif:** `Act2B_TebasJalurSawah` → `Act2B_LintasiSawahDanSungai` → `Act2B_JelajahPulauSelatanTengah` → `Act2B_AmbilSekringB10` → `Act2B_OperasiBendungan` → `Act2B_RumahPenjagaHutan`
- [ ] **Weather Escalation, Dusun Selatan (`D01–D05`) & Obstacle Kapak:**
  - [ ] Trigger **Hujan Deras + Petir Menyambar** (`WeatherService`) begitu keluar dari pojok barat laut menuju selatan; naikkan `HorrorDirector` ke `80%`
  - [ ] Pasang pagar papan paku & rumpun pisang blokade di barat daya dekat `B01_FamilyHouse` / `KandangPakan_SW` (bisa ditebas pakai **`Axe`**)
  - [x] **3D Architecture, Environment & Interior Dressing Dusun Selatan (`DusunSelatanEnv_REAL` & `D01–D05`, `X ≈ 1212..1548`):** Terrain asli, 5 rantai `DusunRoads`, kanopi tropis padat, 5 bangunan custom Blender 5.3 PBR (`D01_RumahLimasanBarat`, `D02_RumahTaniSelatan`, `D03_LumbungPadi`, `D04_RumahWargaSawah`, `D05_KandangTernak`) + `prop_lumbung_gabah_1996`, `9/9` pintu `InteractableDoor`, `5/5` `InteractiveLightSwitch`, interior penuh, & update `WorldBarrierService` (`X ≥ 1548`)
  - [ ] **Story Clues & Pickups Act 2B di Dusun Selatan:**
    - [ ] **`D03_LumbungPadi`:** Clue karung bulir padi menghitam + catatan jatah sesajen panen (*Perjanjian Sela*)
    - [ ] **`D05_KandangTernak`:** Pickup persediaan darurat (`BatteryAA` / `Bandage`)
    - [ ] **Pelataran `D01–D02–D03`:** Opsional **1 Sumur Timba Kampung** baru *(berbeda dari `OldWell_Rim` `L04`)*
- [ ] **Sawah Selatan (`B11`, `B22`, `B23`) & Penunggu Sawah:**
  - [ ] **Interior `B11_RumahBataSelatan`:** Meja tengah (**Peta Pematang Sawah** + **`1 Roll Film 35mm`**), jendela belakang menghadap sawah — **event *Scarecrows* berubah posisi menghadap rumah setiap kali kilat petir menyambar!**
  - [ ] **AI *Penunggu Sawah*:** Berbaur di antara *Scarecrows*, terlihat jelas saat petir/flash kamera, bisa di-stun 2,5 dtk oleh `Camera35mm`
  - [ ] **`B22_GubukSawah_A`:** *Cover* jerami + Hold Breath QTE + pickup **`BonekaLaras`** (`SQ-06` Part 3 + bisikan gema di HT)
  - [ ] **`B23_GubukSawah_B`:** *Cover* sembunyi + **event suara langkah berat di lumpur mengitari gubuk** saat jongkok di dalam + catatan petani soal `L06` + **`1 Bandage`**
- [ ] **Tepi Sungai (`L07`, `B13`) & Jembatan Bambu (`L06`):**
  - [ ] **`L07_RiverWashingArea` Audio Trap:** Suara orang mencuci/menimba air di tengah hujan deras → berhenti mendadak saat disenter, hanya gayung plastik mengapung
  - [ ] **Interior `B13_RumahKayuSungai`:** Pintu samping dekat sungai, laci & kotak kayu berisi **`KunciGudangTimur`** (untuk `B24`) + **`1 ReviveKit`**
  - [ ] **Blokade `L06_RiverBambooFootbridge`:** Rumpun bambu tumbang rapat (tebas pakai **`Axe`**) + 1–2 papan rapuh (`HP hazard` kecil bila lari sembarangan)
- [ ] **Pulau Kecil Selatan–Tengah (`B24`, `B14`, `L05`) & Vertikal 2 Lantai `B10`:**
  - [ ] **Interior `B24_RumahKebunTimur`:** Pintu gudang dikunci (`KunciGudangTimur`), di dalam **`ValveWheel` (Roda Katup Besi)** + catatan mandor + ketukan jendela dari arah hutan timur
  - [ ] **Area `B14_WarungKopi_3D`:** Stealth patroli bayangan di halaman, laci konter berisi **`NOTE 08`**, **`BoltCutter` (Pemotong Rantai)**, dan catatan teknisi bahwa **`Fuse30A` (Sekring Pompa 30A)** disimpan di Lantai 2 `B10_RumahTigaLantai`
  - [ ] **Unlock Shortcut `L05_RiverConcreteBridge`:** Potong rantai `ChainTestWall` memakai **`BoltCutter`** → gerbang terbuka permanen!
  - [ ] **Interior 2 Lantai `B10_RumahTigaLantai`:**
    - [ ] Dari halaman luar, muncul **siluet berdiri menatap ke bawah dari jendela Lantai 2** (lenyap saat Raka masuk)
    - [ ] Dressing Lantai 1 & Lantai 2 (`b10_int_2f_rooms`): tangga kayu berderit, jendela Lantai 2 menganga tertiup angin hujan, kotak perkakas berisi **`Fuse30A`**
    - [ ] **Indoor Scare saat turun:** Pintu tangga Lantai 2 terbanting menutup kencang + lampu mati + `[QTE]` buka grendel!
- [ ] **Bendungan (`RiverDam_3D`) & `B25_RumahPenjagaHutan` (`DOC-04` Part 2):**
  - [ ] Spawn **NPC Mas Darma** di dekat `RiverDam_3D` + dialog kerjasama
  - [ ] Pasang **`Fuse30A`** ke `FuseBox` bendungan + **`ValveWheel`** + **`Screwdriver`** → **`[QTE]` putar katup** → pintu air turun, debit Sungai Timur surut, **`EastSteppingStones`** muncul aman dilewati (barrier arus dingin sungai dimatikan!)
  - [ ] **Escort Mas Darma (`RiverDam_3D` → `B25`):** Jalan bareng ke `B25_RumahPenjagaHutan`
  - [ ] **Interior `B25_RumahPenjagaHutan`:** Tungku dupa masih berasap (`ParticleEmitter`), tumpukan obor bekas pakai, **`NOTE 09` (Peta Jalur Kabut)** (`PhotoTarget_DOC04_RitualTimur`), **`LenteraPusaka`** (kombinasikan dengan `KeroseneCan` dari `B09` agar menyala!), & **`KunciGerbangMakam`**
  - [ ] **Escort & Pelarian Pulau Kecil Bersama Mas Darma (`B25` → `L05` / `B21` — Mas Darma Selamat!):**
    - [ ] Trigger keluar pintu `B25`: kabut tebal + patroli *Abdi Kraton* muncul mengepung pulau kecil
    - [ ] **Escort Lari Bersama Mas Darma (`NpcBehaviorService`):** Lari beriringan melewati `B14_WarungKopi_3D` ke Jembatan Beton `L05` & `B21_PosRondaTimur_3D`, ganjal gerbang timur bersama — **keduanya selamat!** Mas Darma tetap hidup memantau tebing timur & memandu Raka lewat HT Saluran 3
- [ ] **Verification:** Playtest rute penuh Sawah → `L06` → `B24` → `B14` → `L05` → `B10` → `RiverDam_3D` → `B25` → lolos ke `L05` bersama Mas Darma + verifikasi `DOC-04` `2/2` + `screen_capture`

## Act 2C — Menembus Batas Utara (`B03`, `B20`, `L03`, `B07`, `L04`, `L08`) & Membuka Segel `MulutGoaSela`
> **Objektif:** `Act2C_BukaSegelUtaraGoa`
- [ ] **Weather & `HorrorDirector`:** Preset hujan berhenti → embun berat + kabut dingin rendah (*Pedut* menyebabkan *Environmental Drain* jika tanpa Lentera Pusaka menyala); naikkan `HorrorDirector` ke `90%`
- [ ] **Revisit `B03_Musholla` (`SQ-05` Payoff) & `B20_RumahLimasanUtara`:**
  - [ ] Update state `B03`: salah satu sajadah terlipat mengarah utara, muncul catatan doa penolak kabut *Pedut* & **`1 ReviveKit`** tersembunyi di serambi
  - [ ] **`B20_RumahLimasanUtara`:** Suara gamelan pelog dari dalam, tebas pintu pantangan (`Axe` / `BoltCutter`), ***Camera Flash Reveal #2*** di lorong belakang, pickup **`KunciBelakangSesepuh`**
- [ ] ***Looping Fog* `L03_OldBanyan` & Puzzle `B07_JogloSesepuh`:**
  - [ ] Masuk tanpa Lentera menyala → berputar balik ke depan `B02_Pendopo_3D`; nyalakan **Lentera Minyak Pusaka** → kabut tersibak & jalur Hutan Bambu terbuka!
  - [ ] Buka pintu belakang `B07_JogloSesepuh` (`KunciBelakangSesepuh`) → lepas sekrup (`Screwdriver`) & susun siklus `1951 – 1966 – 1981 – 1996` → **`NOTE 10` (*Serat Wewaler*)** & **`Segel1_Keris`**
- [ ] **Stealth Luas `L04_OldCemetery` (`DOC-05` #1 + Sumur) & Segel Luar `L08_ForbiddenRuins`:**
  - [ ] Buka `GerbangMakam_3D` (`KunciGerbangMakam`) → ***Revisit Payoff* `SQ-03`:** nisan kayu baru **`1996`** di lubang ke-4 (`PhotoTarget_DOC05_Nisan1996`)
  - [ ] Stealth **Penunggu Makam** → ambil **`Segel2_KunciTembaga`** di `CungkupMakam_3D` & **`Segel3_Lonceng`** via **`[QTE]` kerek senyap `OldWell_Rim`**
  - [ ] Lepas segel luar di altar `L08_ForbiddenRuins` → gemuruh tebing timur membuka **`MulutGoaSela`** (`GoaSelaUnlocked = true`) + panggilan HT Mas Darma bahwa ia sedang menyusul ke tebing timur
- [ ] **Verification:** Playtest *Looping Fog*, puzzle `B07`, stealth makam `L04`, & pembukaan `MulutGoaSela` + `screen_capture`

---

# MILESTONE 4 — ACT 3: *GOA SELA — Labirin Gelap & Penumbalan Laras* (`Map3_GoaSela` | 25–30 Menit)

> **Objektif:** `Act3_MasukMulutGoaSela` → `Act3_LabirinGoaSela` → `Act3_PenumbalanWatuSela`
- [x] **Pintu Masuk Pulau Kecil Timur (`MulutGoaSela`), Cutscene Hipnotis Masuk Goa & Atmosfer Gulita Total:**
  - [x] Tebing timur Pulau Kecil Timur (`X≈2205..2228, Z≈-108`) dengan *Terrain Basalt/Slate*, kabel 1978, papan `"BAHAYA RONGGA BATU · 1978"`, audio tetesan air (`9120505101`), `SealBoulder` anti-sequence-break (`GoaSelaUnlocked` default `false`, otomatis terbuka di Studio `/test`), pocket `WorldBarrierService` + `WorldBarrierController` (`maxX = 2238`, `Z ∈ [-118..-98]`), & **`DeepEntryTriggerZone`** (tanpa tombol interact — jalan agak dalam langsung memicu cutscene!)
  - [x] **Cutscene Hipnotis & Runtuhan Satu Arah (`GoaSelaEntryCutsceneController` + `MapTransitionService:StartGoaSelaHypnoticEntry`):** Callback bisikan asli Prolog (`"...Rakaaa..."`, `rbxassetid://81902812333083`), Raka berjalan linglung masuk ke kegelapan → blackout `#000000` → gemuruh & debu runtuhan batu kapur + balok penyangga 1978 (**`goa_sela_runtuhan_batu`**, `73818119446070`, `1.332` tris Blender PBR) menutup permanen jalan keluar di belakang **`EntryGrotto`** (memutus sinyal HT Mas Darma di luar!) + respawn `LivesService` terkunci aman di dalam `GoaSela`!
  - [x] `GoaSelaAtmosphereController` client-local co-op safe: `ClockTime = 0`, `Brightness = 0`, pure black `FogEnd = 42` (`Atmosphere` diparkir), `AmbientReverb = Cave`, `Hollow Rumble 1` + `Water Cave Trickle` + drip & langkah asing di belakang punggung; transisi terang-biru + **`SkylightMoonShaft`** saat masuk **`Rongga Lueng Hujan`**; restore exact `Dusk` saat `FromGoaSela` (khusus preview Studio)!
  - [x] Guard `HorrorLightingController`, `RainController`, & `AmbienceController` agar nol hujan/jangkrik/kabut bocor ke dalam gua
- [x] **Map 3 End-to-End Natural `Terrain` 3 Sektor — Labirin Bercabang Rekursif (`Workspace.Map3_GoaSela`, `90` sel / `40` simpang 3–4 arah, `Z=+256..-262`, `Y=150..92`, graph tersimpan di `ServerStorage.GoaSelaMazeGraph`):**
  - [x] **Sektor 1 (`30` sel, `13` simpang 3–4 arah, `4` buntu, kedalaman BFS `7`):** `EntryGrotto`, `KampSurvei1978` (`NOTE 11` + `JunctionBox_1978` 3 bohlam kerja redup), & **Puzzle 1 (`BatangTuas` di `5,4` + `RodaGigi` di `0,4` → `Gate1_Besi1978` di `2,4↔2,5`)**
  - [x] **Sektor 2 (`30` sel, `12` simpang 3–4 arah, `2` buntu, kedalaman BFS `17`):** **`Rongga Lueng Hujan`** (*skylight* terbuka `luengRoofBlocked = false` + curah hujan nyata + `SkylightMoonShaft` + `MoonBounce`), & **Puzzle 2 (`ValveLever_1..3` di `5,7`, `3,5`, `5,9` → menguras `Gate2_FloodWater` di `3,9↔3,10`)**
  - [x] **Sektor 3 (`30` sel, `15` simpang 3–4 arah, `3` buntu, kedalaman BFS `10`):** **`Ceruk Sesajen`** (`tikar pandan` Blender, *kain mori* terikat bambu+tali ke langit-langit, *tampah* kembang, asap dupa), **Puzzle 3 (`PasakBatu_1951 / 1966 / 1981` — cabut 3 pasak siklus di `0,12`, `0,14`, `2,10` untuk membuka jalur penghujung maze `Watu Sela`)**, & **Gerbang Batu `Watu Sela`** (`1951 · 1966 · 1981 · 1996`) + `8` pickup (`BatteryAA` × 6, `Bandage` × 2) + `24` titik `BayanganWaypoints`
- [x] **Swap 6 aset Blender PBR baru + 4 reuse (`InteriorPropsShowcase_1996`) ke `Map3_GoaSela` (Group `927479567`, `build/asset-ids.json`, `scripts/blender/pieces/goa_sela_kit.py`):**
  - [x] `goa_sela_gate1_kit` (`106255099503625`, `4.756` tris — frame, terali geser, winch box, `batang_tuas_1978`, `roda_gigi_1978`), `goa_sela_valve_stand` (`119032065769728`, `1.312` tris), `goa_sela_pasak_batu` (`80342289098104`, `960` tris), `goa_sela_watu_sela_gate` (`112500358867246`, `2.768` tris), `goa_sela_sesajen_kit` (`98002547077437`, `3.432` tris), & `goa_sela_lentera_minyak` (`102884500665128`, `1.890` tris) — seluruhnya tervalidasi `nm=0, inv=0` + `SurfaceAppearance` PBR matte
  - [x] Reuse `prop_meja_kerja_1996_high`, `prop_peti_koper_1996_high`, `wall_kotak_sekring_Node`, & `floor_tikar_pandan_Node` (`JunctionBox_1978` duplikat `PropPrompt` dibersihkan)
- [ ] **Lanjutan Act 3 (AI *Bayangan Sela* & Klimaks Ritual Penumbalan Laras di Penghujung Maze `Watu Sela`):**
  - [ ] **AI Roaming *Bayangan Sela*:** Spawn & patroli lintas `24` `BayanganWaypoints`, deteksi senter/suara puzzle, *stealth* ceruk batu + **Hold Breath QTE**, & *Camera Flash Reveal* (`2,5 dtk` stun)
  - [ ] **Klimaks Penghujung Maze (`Gerbang Watu Sela`):** Staging lingkaran obor warga desa (Pak Lurah Suroto, Mbah Wiro, warga, & Bu Lastri yang ditahan menangis) saat menumbalkan Laras di depan altar `Watu Sela`
  - [ ] **`PhotoTarget_DOC05_RitualGoa` (`DOC-05` #2):** Foto bukti tertangkap tangan warga menumbalkan Laras di dalam goa (**wajib `Flash = OFF`**)
  - [ ] **Cutscene Jiwa Laras Berpindah & Raka Tersedot ke Alam Lain:** Laras sudah ditumbalkan sehingga jiwanya berpindah menembus `Watu Sela`; saat Raka menerobos ke altar untuk meraih Laras, pusaran kabut `Watu Sela` menyeret Raka masuk ke **Act 4A: *Jagad Liya***
  - [ ] Uji playtest penuh S1 → Gate 1 → S2 → Gate 2 → S3 → Ritual `Watu Sela` → transisi Act 4A + `screen_capture`

---

# MILESTONE 5 — ACT 4 & EPILOG: *Jagad Liya, Pengorbanan Mas Darma & Keadilan Polisi* (30–35 Menit)

## Act 4A — Alam Lain (*Jagad Liya*), Cutscene Kirab Sang Ratu & Penyelamatan Laras
> **Objektif:** `Act4_KirabRatuDanJalurTikus` → `Act4_SadarkanLaras`
- [ ] **Transformasi Visual Map Desa → Alam Lain (*Jagad Liya*):**
  - [ ] Preset lighting/atmosphere khusus *Jagad Liya*: mist tebal jarak pandang pendek, langit gelap kelabu-kehijauan, partikel gerimis abu halus, kilat tanpa suara, lampu jalan padam/berkedip dingin pucat, gamelan pelog berat
  - [ ] **Cutscene Ikonik Kirab Sang Ratu & Prajuritnya:** Saat Raka mendekati poros alun-alun (`L02_VillageSquare`), putar cutscene sinematik **Sang Ratu (*Sang Ratu Pedut Kidul*) sedang diarak di atas tandu keraton ghaib dikawal barisan panjang Prajurit-Prajurit Kraton**, membawa jiwa Laras menuju aula pusat
  - [ ] **Blokade Jalan Utama & Patroli Prajurit Kraton:** Spawn akar ghaib raksasa + patroli **Prajurit Kraton**, memaksa player memanfaatkan jalur tikus dalam bangunan (`B08`, `B10`, `B15`, `B01`, gang `B12`/`B18`, `B17`)
  - [ ] **Petunjuk Siluet Ratna (`B17_BengkelMotor`):** Kemunculan **siluet `NPC_Ratna` (seragam SD 1980-an)** yang diam-diam menunjuk jalan pintas aman menuju aula `B02_Pendopo_3D`
- [ ] **Menyadarkan Laras (`SQ-06` Payoff):**
  - [ ] Menyusup ke aula berkabut tempat **`NPC_Laras`** tertahan → gunakan **Foto Keluarga Laras** + koleksi barang kenangan `SQ-06` (Buku Gambar, Kotak Pensil, Boneka Kain) untuk menyadarkan Laras
- [ ] **Verification:** Playtest cutscene Kirab Ratu, navigasi jalur tikus menghindari Prajurit Kraton, & penyelamatan Laras + `screen_capture`

## Act 4B — Kejaran Prajurit Kraton, Pelarian Gagal, Pengorbanan Mas Darma & Epilog
> **Objektif:** `Act4_KejaranPrajuritDanPengorbananDarma` → `Epilog_PolisiDanMakamDarma`
- [ ] **Kejaran Prajurit Kraton & Usaha Kabur yang Gagal (`B02` → `B04` → `B17` → `GerbangWening_3D` / `L09`):**
  - [ ] **Escort Laras (`NpcBehaviorService`):** Laras ikut berlari bersama Raka menembus kabut saat **barisan Prajurit Kraton mengejar habis-habisan** dari segala arah (+ `2–3` QTE menghindar & tebas akar ghaib memakai **`Axe`**)
  - [ ] **Pelarian Gagal / Terpojok:** Menjelang celah keluar ke alam normal, akar ghaib menjerat langkah & puluhan Prajurit Kraton mengepung rapat menutup jalan keluar Raka dan Laras
  - [ ] **Cutscene Penyelamatan & Pengorbanan Mas Darma:** **Mas Darma muncul menerobos dari sisi celah batas** (setelah menyusul menembus jalur goa demi tidak mengulang tragedi Ratna `1981`), menghantam mundur prajurit terdepan, menahan paksa gerbang batas yang hampir menutup, dan **mendorong Raka serta Laras keluar selamat ke alam normal** sambil mengorbankan dirinya menahan kepungan Prajurit Kraton di dalam
- [ ] **Epilog — *Pemeriksaan Polisi & Penghormatan Terakhir di Makam Mas Darma*:**
  - [ ] **Bagian 1 — Warga Desa Diperiksa Polisi:** Reset map ke pagi cerah teduh; Laras kembali ke pelukan Bu Lastri, jalur longsor dibuka, dan bukti foto 35mm Raka (`DOC-01..05`) diserahkan ke polisi → **cutscene mobil/aparat kepolisian memasang garis polisi & memeriksa/menggiring Pak Lurah Suroto, Mbah Wiro, serta seluruh warga desa yang terlibat**
  - [ ] **Bagian 2 — Pemakaman Mas Darma (`L04_OldCemetery`):** Cutscene penutup yang hening dan haru di makam desa (`L04_OldCemetery`) — Raka berdiri bersama Bu Lastri dan Laras di depan pusara tanah merah baru **Mas Darma** (berdampingan dengan nisan adiknya, Ratna `1981`) untuk mengantarkan Mas Darma untuk terakhir kalinya
  - [ ] *Black Screen + Teks Penutup* (`TAMAT / END`) + Credits & tombol kembali ke Lobby / Replay
- [ ] **Verification:** Playtest penuh Chase Prajurit → Pengorbanan Mas Darma → Epilog Polisi & Makam (`0` error konsol) + `screen_capture`

---

# MILESTONE 6 — DEV TOOLS, CO-OP QA & RELEASE POLISH

- [ ] **Studio Dev Skipper (`F8` / `F9` Unified — Khusus Studio Testing):** Perluas panel debug Studio agar bisa lompat langsung ke sub-bagian mana saja (`Prolog`, `Act 1A..1E`, `Act 2A..2C`, `Act 3 Goa Sela`, `Act 4A..4B`, `Epilog`) dengan pemberian item & state cuaca otomatis
- [ ] **Co-op 1–4 Player Full Audit:**
  - [ ] Uji semua item kunci (`DropOnDisconnect` tidak bikin softlock jika 1 pemain keluar)
  - [ ] Uji semua *gather/cutscene* (Pak Warsito, Drone View, Ritual `Watu Sela`, Kirab Sang Ratu, Pengorbanan Mas Darma Act 4, Epilog Polisi & Makam) tidak meninggalkan pemain di luar zona
  - [ ] Uji halusinasi *client-local* `HorrorDirector` (1 pemain melihat sosok jauh, pemain lain tidak)
- [ ] **Performance & Mobile Fairness Audit:**
  - [ ] Cek `MobileOptimizer` tidak menyembunyikan `GameplayCover = true`, `PhotoTarget`, atau petunjuk puzzle
  - [ ] Cek triangle budget & FPS di area padat (`B06`, `L04_OldCemetery`, badai Act 2B, kabut Act 4)
- [ ] **Roblox Moderation & Audio Audit:**
  - [ ] Pastikan 100% SFX memakai aset Creator Store terverifikasi (`ProSoundEffects`), nol audio sintetik tak diminta
  - [ ] Cek seluruh tekstur, catatan 3D, dan model entitas bebas teks tak disengaja / gore / pemicu filter moderasi
- [ ] **End-to-End Playtest (± 3 Jam):** Uji main penuh dalam satu sesi dari Prolog sampai Credits untuk memverifikasi durasi, pacing horor, dan 0 *softlock*
