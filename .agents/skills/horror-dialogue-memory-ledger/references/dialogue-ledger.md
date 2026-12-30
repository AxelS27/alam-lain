# DIALOGUE MEMORY LEDGER — *DESA JAGAD LIYA* (1996)

> **Last Synced:** 2026-12-29 (Studio Place `113292621701485`, **`v967`** — **Canonical Act 1 TTS Unification (`gemini-3.8-flash-tts` + `SpeechMetadata`, ZERO `flash-lite-tts`!)**: **`DJL1996_Act1E_Canonical_VoiceAtlas` `139894406463012`** (`Approved`, `32/32` klip Act 1D-end + Act 1E, `257.70s`) + **`DJL1996_Act1M44_Canonical_VoiceAtlas` `88997222678079`** (`Approved`, `25/30` klip Act 1B–1D `Missing44`, `203.08s`)! **13 panggilan dialog interaksi berisik dibisukan di `Act1EStoryModule`** (pickup kunci, `NeedKey`, `VentNeedScrewdriver`, `ClimbWindowIn`, `VentOpened`, `Photo_DOC03_*`). **5 ref *dormant* `119397173858198` (`Rejected`) dibersihkan (`0` tersisa)!** Total `DialogueData`: `221` seq / `448` baris — `32` `Act1ECanonical`, `25` `Act1M44Canonical`, `15` *dormant* `P1–P3` (14 Act 1E dibisukan + `Act2_Darma_RadioDesaKosong[3]`), `3` `Act1EEnd` (`Act2_Darma_RadioDesaKosong[1..2]` + `AfterSD_Repeat` *dormant*), `19` `oldM44` (`5` Act 1 tersisa + `5` `GoaSela` + `5` `Prolog` + `3` `Moto` + `1` `PakWarsito_Repeat`), `0` `Rejected`, `23` tanpa `soundId` (`18` lama + `5` *dormant* dibersihkan).)
> **Story Master Canon:** [docs/story-master.md](../../../../docs/story-master.md) (`v2.9` — Mas Darma Selamat di Act 2, Act 3 Maze & Penumbalan Laras di `Goa Sela`, Act 4 Kirab Ratu + Pengorbanan Mas Darma, Epilog Polisi + Pemakaman Mas Darma)
> **Live `DialogueData` Sequences:** `221` total (`448` lines: **`425` `[VO]` aktif / `5` `[VO]` *dormant* `Rejected` / `18` `[text]` placeholder** — `Prolog_MbahNingsih_Intro`/`_Car` [12], `Act3_Whisper_Beringin` [1], `NPC_Laras` [3], `NPC_Ratna` [2].)
> **Rule:** Every time ANY dialogue changes in Studio or `story-master.md`, update this ledger in the same turn.

---

## 1. Character Meeting & Identity Matrix (Live In-Game State)

Tracks **exactly** who has met Raka, who has introduced themselves, and whether Raka gave his own name/profession by the end of each live beat.

| Character (`SpeakerKey`) | First Met (Live Beat) | NPC Introduced Self? | Raka Gave Name `"Raka"`? | Raka Gave Profession `"Wartawan"`? | Current Relationship / Continuity Notes |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Mbah Ningsih** (`MbahNingsih`) | Prolog (`M1_B01`) | **YES** (`"Panggil saja Mbah Ningsih, Nak."`) | No (called `"Nak"`) | No | Warm but guarded; gave `1 Bandage` after `SQ-01`; warned about Beringin Utara & warga menghilang. |
| **Pak Karno** (`PakKarno`) | Prolog (`M1_B01`) | **YES** (`"Kenalkan, saya Karno, warga dusun seberang..."`) | No (called `"Mas"`) | No | Friendly coffee regular at Mbah Ningsih's warung; pointed Raka to Gubuk bensin; warned warga lembah tertutup sama orang kota. |
| **Pak Warsito** (`PakWarsito`) | Prolog (`M1_B02`) | **YES** (`"Saya Warsito, penjaga pos jalur hutan sini."`) | **YES** (`"Saya Raka..."`) | **YES** (`"Saya wartawan..."`) | Road foreman at Pos Pantau; allowed fuel pickup; warned lights fail in tunnel + gamelan sound + never stop inside tunnel. |
| **Mas Darma** (`KangDarma`) | Act 1A (`B18`) | **YES** (`"Kenalkan, saya Darma, tukang bengkel deket gerbang sana."`) | **YES (Act 1B Walk)** (`"Siap, Mas Darma. Panggil Raka aja."`) | **YES (Act 1A)** (`"sebenarnya saya wartawan dari kota..."`) | Saved Raka at tunnel exit; walked Raka `B18→B17`; teased broken workshop fuse (`SQ-04`); receives Raka back at `B17` after `DOC-01` (`5/5`) and gives Bu Lastri's exact address **`RT 02 · NO. 05`** (*lurus dari jalan depan bengkel sampai ujung*). Hands over **Flashlight & HT (Ch 3)** + `+1 Bandage` **after `SQ-04` fusebox repair** as dusk begins (`17.25`). |
| **Pak Gito** (`PakGito`) | Act 1B (Ambient) | **YES** (`"Iya, saya Gito, baru balik dari petak selatan."`) | **YES** (`"Saya Raka, baru mampir dari kota."`) | No | Unhurried greeting; notes paddy never fails unlike neighboring villages, chats casually about rain helping irrigation for new seedlings (no repetitive curfew warning). |
| **Mbok Tini** (`MbokTini`) | Act 1B (Ambient) | **YES** (`"Saya Mbok Tini dari RT sebelah, Mas."`) | **YES** (`"Iya, Bu, saya Raka."`) | No | Unhurried afternoon greeting at `B04`; hurrying to shop before lock-up; subtly mentions village mood is heavy and pities Bu Lastri (hushed, does not loudly blab in street). |
| **Mas Bagus** (`MasBagus`) | Act 1B (Ambient) | **YES** (`"Bukan, saya Bagus, sopir narik kayu dari kecamatan."`) | **YES** (`"Iya, Mas, saya Raka, baru masuk kemarin sore."`) | No | Natural stranger greeting (NOT sok kenal) → mutually discovers both are stuck by `L09` landslide; uneasy locals looked away when asked about boarded-up `B15` school. |
| **Bu Lastri** (`BuLastri`) | Act 1C (`B01`) | **YES** (`"Saya Lastri. Anak saya... namanya Laras, kelas dua SD."`) | **YES (Act 1C)** (`"Saya Raka, bukan dari balai desa."`) | **YES (Act 1C)** (`"Saya wartawan dari kota."`) | Grieving mother (`Kore` voice); answers `B01` **front door on 3rd knock** (`"...Iya, sebentar..."`) and speaks face-to-face at the doorway; **UNLOCKS missing child's name `"Laras"`** + rejects `"hanyut di bendungan"` cover story (Laras fears water) + asks Raka to keep Laras's favorite items safe (`SQ-06` Part 1). Escorts Raka inside to `Door_KamarLaras`. |
| **Bu Sari** (`BuSari`) | Act 1D (`B04`, optional pre-talk Act 1B) | **YES** (`"Saya Bu Sari, yang jaga warung sini."`) | **YES (Act 1D)** (`"Saya Raka..."` on both default & `Known` paths) | No | Warm warung owner (`Aoede`; 6 food-removed lines reverted `[text]` pending quota); quid-pro-quo trade (`NampanKopi`, `SQ-02` — NO gorengan/makan offers) → reveals village officials bulk-bought kerosene & kemenyan **sore saat Laras hilang** (turning toward old cemetery path), rewards `RollFilm35mm`, opens `B04.Doors.Door_Back`, redirects to Mbah Wiro (`RT 03 · NO. 03`). |
| **Pak Slamet** (`PenjagaRonda`) | Act 1D (`B05`, optional pre-talk Act 1B) | **YES** (`"Saya Slamet, Mas, yang jaga pos ronda sini."`) | **YES** | No | Watchful ronda guard (`Daro` voice); `KnownSpeaker_PenjagaRonda` branch avoids re-intro; Raka asks why `L05` bridge is chained → Slamet reveals village hall orders several days ago (`L05` bridge chain + boarded `B15` SD + 18.00 curfew). |
| **Pak Lurah Suroto** (`PakLurah`) | Act 1D (`B16`) | **YES** (`"Saya Suroto, Lurah desa ini."`) | **YES** (already heard village rumor) | **YES** (`"Saya wartawan lokal..."`) | Composed formal village chief (`Arlo` voice); deflects Laras as `"terpeleset di dekat bendungan"`, orders Raka to stop questioning villagers & stay indoors after dark (`Door_Arsip` locked -> Act 1E). |
| **Mbah Wiro** (`MbahWiro`) | Act 1D (`B07`) | **YES** (`"Orang-orang sini memanggilku Mbah Wiro."`) | **YES** | No | Stern complicit elder (`Bodi` voice, auto-hunch); **curt coffee receipt during `SQ-02` with ZERO invite to return.** On `SQ-03` return, reluctantly trades access before `18.00` for sweeping leaves & clearing weeds off 3 neglected graves (`KunciMakamSore` hidden in `B07.Interior.Kamar_Nakas` + `SapuLidi` beside front door inside) → unlock hinged `GerbangMakam_3D` → return broom/key → **coldly gaslights/deflects** (eroded carvings + `"galian resapan air hujan"`), redirecting to Mbah Karto (`B03`); Raka clocks the lie (`Act1D_SQ03_AfterWiroLie`). |
| **Mbah Karto** (`MbahKarto`) | Act 1D (`B03`, optional pre-talk Act 1B) | **YES** (`"Panggil saja Mbah Karto."`) | **YES (Act 1D)** (`"Saya Raka..."` on both default & `Known` paths) | No | Fearful elderly musholla keeper (`Bodi`, auto-hunch; 3 SQ-05 task lines `[text]` pending quota); consistent `"Nak"` register; trades 18.00 curfew warning (*kunci pintu & jangan menengok suara di kabut*) for straightening 3 sajadah & flipping all 3 musholla lights (`Switch_Teras`, `Switch_RuangSholat`, `Switch_RuangToa`; gentong wudhu task retired) (`SQ-05`) → directs official questions to Pak Lurah at Balai Desa (no whistleblower archive tip). |
| **Ratna** (`Ratna`) | *Foreshadowed in Act 1A* | **LOCKED** | — | — | Only seen as an old yellowed 1980s photo in `B18` with initial **`'R.'`** (`Act1_Inspect_FotoRatna`). Name/identity LOCKED until Act 4 & Epilog cemetery farewell. |
| **Laras** (`Laras`) | *Act 4* | **UNLOCKED (name in Act 1C)** | — | — | Name **`"Laras"`** (grade 2 SD, fears water) **unlocked in Act 1C** by Bu Lastri (`B01`). `"Laras"`'s actual whereabouts/ritual truth (`Pinilih`, *Jagad Liya*) remain **LOCKED**. |

---

## 2. Chronological Live Dialogue & Narration Ledger

### MILESTONE 1 — PROLOG (*Senja di Jalan Hutan* · Jumat, 18 Okt 1996 · 17.44–18.05) `[LIVE]`

#### P0. Intro Blackscreen (`PrologueCutsceneController` L4219–4260)
- Beat 1: `"Namaku Raka Pratama, umur 26 tahun. Aku bekerja sebagai wartawan di sebuah koran lokal."`
- Beat 2: `"Beberapa hari lalu, seorang anak kecil hilang begitu saja di Desa Jagad Liya. Tanpa jejak, tanpa kabar... seolah ditelan malam."`
- Beat 3: `"Sore ini hujan turun makin deras di sepanjang jalan hutan menuju desa itu. Entah kenapa perasaanku tidak enak... tapi aku harus melihat sendiri apa yang sebenarnya terjadi di sana."`

#### P1. Driving Cruise & Fuel Stall (`PrologueCutsceneController` + `DialogueData`)
- Cruise lines (`PrologueCutsceneController`):
  - `"Hujan sore-sore gini... dingin banget rasanya."` *(Car: `"...kaca depan makin buram, dingin banget udaranya."`)*
  - `"Hutannya terasa agak serem ya... sepi banget, kabutnya juga makin turun."`
  - `"Firasatku kurang enak... semoga kita sebentar lagi sampai di Desa Jagad Liya."`
  - `"Lho... kenapa brebet-brebet?"` / `"Aduh, bensinnya habis... untung di depan ada warung."` *(plus `_Car` variants)*
- Vehicle helper thoughts (`DialogueData`): `Prolog_MotorKedip` (`_Car`), `Moto_DriveNoEngine` (`_Car`), `Moto_StarterNoFuel` (`_Car`), `Moto_HeadlightAtNight`, `Moto_RideInRain`, `Moto_RideInStorm`.

#### P2. Warung Mbah Ningsih & `SQ-01` (`DialogueData` — All `[VO]`)
- **`NPC_MbahNingsih`** (`_Car`) & **`NPC_MbahNingsih_KnownKarno`** (`_Car`) & **`Ambient_PakKarno`** (`_Car`):
  - Pak Karno introduces himself (`"Kenalkan, saya Karno, warga dusun seberang yang mampir ngopi."`), confirms Desa Jagad Liya is right past the west tunnel, warns `"jangan keluyuran setelah maghrib ya. Warga di lembah sana agak tertutup sama orang kota."`
  - Mbah Ningsih introduces herself (`"Panggil saja Mbah Ningsih, Nak."`), asks Raka to sweep wet leaves on the porch (`SapuLidi`) and tidy firewood (`SQ-01`).
- During-task / Re-talk: `NPC_MbahNingsih_DuringTask`, `Ambient_PakKarno_DuringTask` (`_Car`), `Ambient_PakKarno_Known`.
- **`NPC_MbahNingsih_AfterTask`** (`_Car`):
  - Raka reports finishing chores AND finding **kliping koran lama tahun 1978 tentang bendungan Desa Jagad Liya** (`Note01_Kliping1978`) under the bench.
  - Mbah Ningsih warns: `"Kalau sudah lewat terowongan barat dan malam turun, jangan sekali-kali ke arah beringin utara."` & `"Kalau warga di sana mendadak hilang dari jalanan, cepat kunci pintu dan tunggu sampai pagi."` Gives **`1 Bandage`**.
  - Pak Karno points Raka to the old roadside hut (`M1_B03_GubukJalan`) where the road foreman keeps spare fuel.
  - Raka thought: `"Dua orang itu sama-sama mewanti-wanti soal desa di balik terowongan... ada apa sebenarnya di Desa Jagad Liya?"`
- Repeat: `NPC_MbahNingsih_Repeat` (`_Car`).

#### P3. Gubuk Note & Pos Pantau Pak Warsito (`DialogueData` — `[VO]` + `PrologueCutsceneController`)
- **`Prolog_ReadGubukNote`**: `"Catatan dari Penjaga Pos Warsito... kunci gubuk ditaruh di Pos Pantau ujung barat. Aku cek ke sana dulu."`
- Pos Pantau scare (`PrologueCutsceneController` L870–886): `"Eh... apaan itu?"` → `"Lah, kok lampunya mati...?"`
- **`Prolog_MandorWarsito_Intro`** (`_Car`) `(cutscene, lock)`:
  - Pak Warsito startled back (was relieving himself in the bushes; old pos lamp wiring flickers).
  - Raka introduces himself: **`"Saya Raka, motor saya mogok kehabisan bensin di depan warung Mbah Ningsih."`** & **`"Saya mau ke Desa Jagad Liya, Pak. Saya wartawan, mau cari tahu soal kabar anak kecil yang hilang di sana."`**
  - Pak Warsito introduces himself (`"Saya Warsito, penjaga pos jalur hutan sini."`), grants key/fuel, warns: atmosphere strange for last 3 days, villager sped out 2 days ago refusing to stop, west tunnel lights die on their own, shift workers refuse night watch, faint gamelan heard from tunnel mouth last night, **`"jangan sekali-kali berhenti di tengah."`**
  - Raka thought: `"Mbah Ningsih, Pak Karno, sekarang Pak Warsito... semuanya memperingatkan hal yang sama tentang Desa Jagad Liya."`
- Repeat: `NPC_PakWarsito_Repeat`.

#### P4. Engine Start & Act 6 Tunnel Fake-Out (`DialogueData` + `PrologueCutsceneController`)
- **`Prolog_EngineStarted`** (`_Car`): `"Akhirnya nyala juga... cepat masuk ke terowongan sebelum kabutnya makin tebal."`
- Act 6 Corridor (`PrologueCutsceneController` L3705–3753):
  - Whisper: `"…Rakaaa…"`
  - Raka: `"Siapa itu…?"` → `"AAAAHHH!! Apa itu?!"` → `"Jangan mogok dulu! Ayo jalan!"` → `"A-ayo nyala… jangan mati sekarang, kumohon!!"`
- **End-of-Prolog Knowledge Snapshot:**
  - **KNOWN:** Raka (26, journalist) is heading to Desa Jagad Liya for an unnamed missing child; read 1978 dam newspaper clipping (`Note01`); warned by Mbah Ningsih, Pak Karno, & Pak Warsito about Beringin Utara, disappearing villagers at night, failing tunnel lights, and faint gamelan; experienced terrifying silhouette/voice calling `"Rakaaa"` in the 1978 tunnel before blacking out.
  - **LOCKED:** Everything inside the village, Mas Darma, Bu Lastri, `"Laras"`, `"Ratna"`, `"1981"`, ritual lore.

---

### MILESTONE 2 — ACT 1A (*Bangun di `B18` & Drone View* · Sabtu, 19 Okt 1996 · 15.30–15.45) `[LIVE]`

#### 1A-1. Wake-Up & 4 Room Inspectables (`DialogueData` — All `[VO]`)
- **`Act1_WakeUp_Monologue`** `(lock)`:
  1. `"Ugh... kepalaku berat banget... Aku... di mana ini?"`
  2. `"Bukannya tadi aku masih di dalem terowongan ya? Kayak ada sesuatu yang ngejar di belakang..."`
  3. `"Bentar... rasanya asing sekali. Coba aku lihat sekeliling dulu."`
- **`Act1_DoorLocked_BeforeInspect`**: `"Pintunya nggak bisa dibuka... coba aku periksa dulu sekeliling kamar ini."`
- **`Act1_Inspect_TehMinyak`**: `"Ada segelas teh masih hangat sama botol minyak kayu putih... berarti ada yang bawa dan merawatku ke sini."`
- **`Act1_Inspect_JamDinding`**: `"Jam setengah empat sore...? Tunggu, kemarin waktu masuk terowongan sudah hampir maghrib. Berarti aku nggak sadar dari kemarin sore sampai sore ini..."`
- **`Act1_Inspect_FotoRatna`**: `"Foto lama yang sudah menguning... kelihatannya potret tahun 80-an. Di pojoknya cuma ada inisial 'R.'"`
- **`Act1_Inspect_JendelaKamar`**: `"Di luar udah terang, tanahnya basah bekas hujan... aku udah keluar dari terowongan. Tapi ini rumah siapa?"`

#### 1A-2. Doorway Meeting with Mas Darma (`Act1_KangDarma_Intro` — `cutscene, lock`, All `[VO]` via `ACT1ABC_REV2_VOICE_ATLAS`)
1. *(KangDarma)* `"Eh... udah bangun toh, Mas?"`
2. *(KangDarma)* `"Syukurlah. Dari semalam sampai siang tadi badan Mas panas dingin."`
3. *(Raka)* `"Maaf, Mas... saya di mana ini? Bukannya terakhir saya masih di dalem terowongan ya?"`
4. *(KangDarma [REVEALS:KangDarma])* `"Tenang dulu, Mas. Kenalkan, saya Darma, tukang bengkel deket gerbang sana."`
5. *(KangDarma)* `"Kemarin menjelang maghrib saya menemukan Mas pingsan di mulut terowongan, jadi langsung saya bawa ke sini. Hampir seharian Mas tidak sadar."`
6. *(Raka)* `"Seharian penuh...? Tunggu, Mas, kendaraan saya gimana?! Terus di dalem terowongan kemarin lampunya mati semua, kayak ada sosok di belakang..."`
7. *(KangDarma)* `"Terowongan buatan 1978 itu emang pengap, Mas. Kalau kabut udah turun, orang baru sering linglung sendiri."`
8. *(KangDarma)* `"Kendaraan Mas aman, udah saya dorong ke bengkel depan. Cuma semalam kehujanan berat jadi businya kemasukan air, ditambah tebing terowongan longsor ketutup total."`
9. *(KangDarma)* `"Sudah, tidak usah dipikirkan berat dulu. Biar saya ceritakan sekilas tentang Desa Jagad Liya ini sebelum kita keluar ke bengkel."`

#### 1A-3. 5-Shot Village Aerial Drone Narration (`Act1IntroController` L818–860 — Speaker: `MAS DARMA`, `[VO]`)
1. `"Desa Jagad Liya ini tersembunyi di dasar lembah. Satu-satunya jalan keluar masuk cuma lewat terowongan barat yang semalam tertutup longsor."`
2. `"Di tengah desa ada warung Bu Sari, pos ronda Pak Slamet, pendopo, sampai Balai Desa Pak Lurah Suroto. Kalau sore desa masih ramai dan tenang."`
3. `"Di selatan terhampar sawah yang nggak pernah gagal panen. Tapi di sisi timur, jembatan beton menuju seberang sungai selalu dirantai menjelang malam."`
4. `"Satu pesan saya, Mas... jangan melewati Beringin Utara atau keluyuran lewat jam enam sore. Kalau dengar ada yang memanggil dari kabut, jangan menoleh."`
5. `"Sementara Mas tenangin pikiran dulu selagi terang. Abis ini kita keluar cek kendaraan Mas di bengkel depan."`

#### 1A-4. Bedroom Doorway Continuation (`Act1_KangDarma_AfterDrone` — `cutscene, lock`, All `[VO]`)
1. *(KangDarma)* `"Nah, kurang lebih begitu keadaan desa kami, Mas. Tenang kalau sore begini..."`
2. *(Raka)* `"Makasih banyak udah nolongin saya, Mas Darma. Saya mau cek kendaraan saya dulu, sekaligus sebenarnya saya wartawan dari kota yang mau cari tahu soal kabar anak kecil yang hilang di desa ini."`
3. *(KangDarma)* `"...Anak kecil yang hilang? Maksud Mas, anaknya Bu Lastri? Ssst, jangan disebut keras-keras di luar nanti, Mas."`
4. *(KangDarma)* `"Ayo keluar ikut saya ke bengkel depan sekarang, biar Mas lihat sendiri kendaraannya sebelum ketemu Bu Lastri."` *(premature Flashlight/HT mention removed; now handed over after `SQ-04` at dusk!)*

#### End-of-Act-1A Knowledge Snapshot *(CRITICAL GATE FOR ACT 1B!)*
- **ALREADY ESTABLISHED (NEVER REPEAT AS NEW INFO IN ACT 1B):**
  - Mas Darma already introduced himself (`"saya Darma, tukang bengkel deket gerbang sana"`) and Raka already addresses him as `"Mas Darma"`.
  - Raka already told Mas Darma he is a journalist from the city investigating the missing child.
  - Mas Darma already told Raka: found unconscious near tunnel exit yesterday before maghrib, fever overnight, now next afternoon (`15.30`), vehicle pushed to `B17_BengkelMotor`, spark plug got waterlogged in heavy rain, west tunnel (`L09`) completely blocked by landslide.
  - Mas Darma already explained village layout (Warung Bu Sari, Pos Ronda Pak Slamet, Pendopo, Balai Desa Pak Lurah Suroto, Sawah Selatan never fails harvest, East Concrete Bridge chained before night, Beringin Utara taboo, 18.00 curfew, don't look back if called from fog).
  - Mas Darma already warned not to talk loudly outside about Bu Lastri's missing child. *(Flashlight & HT Saluran 3 are handed over later, **after `SQ-04`** at dusk `17.25 WIB` in Act 1C.)*
  - Raka already saw the yellowed 1980s photo in `B18` with initial `'R.'` (does NOT know who `'R.'` is).
- **STILL LOCKED (STRICTLY FORBIDDEN IN ACT 1B):**
  - Missing child's name **`"Laras"`** (unlocked ONLY when meeting Bu Lastri in **Act 1C**!).
  - **`"Ratna"`**, **`"1981"`**, Darma's dead sister backstory (foreshadowed silently through hesitation only; unlocked in **Act 1E / Act 2C / Act 4**).
  - **`"Perjanjian Sela"`**, **`"Ritual Sedekah Batas"`**, **`"Pinilih"`**, **`"1951 / 1966"`** cycle, **`"Jagad Liya"`** as a spirit realm, **`"Penari Merah"`**, **`"Abdi Kraton"`**, **`"Ratu Pedut Kidul"`**.
- **SUBTLE DETAIL:** Raka has not yet spoken his own first name `"Raka"` to Mas Darma in Act 1A — resolved naturally during `Act1B_Escort_Walk_1` (`"Siap, Mas Darma. Panggil Raka aja."`).

---

### MILESTONE 2 — ACT 1B (*Escort `B18` → `B17`, Serah Terima Alat, Warga Ambient & `DOC-01`* · Sabtu, 19 Okt 1996 · 15.45–16.10) `[LIVE · VO via ACT1B_VOICE_ATLAS 105225148785186 + ACT1B_VILLAGE_VOICE_ATLAS 90882682623924 + ACT1ABC_REV2_VOICE_ATLAS 87054271618436 + EXTRA_MISSING_VOICE_ATLAS 82016519777720; 7 lines KangYanto/MbahKarto pending daily quota]`

#### 1B-1. Escort Walk (`B18` → `B17_BengkelMotor`, ~105 studs @ `6.6 studs/s` = ~16.5s)
- **`Act1B_Escort_Walk_1`** *(non-blocking, `progress = 0.08`)*:
  1. *(KangDarma)* `"Pelan-pelan keluarnya, Mas, halaman depan masih becek habis hujan."`
  2. *(Raka)* `"Siap, Mas Darma. Panggil Raka aja."`
- **`Act1B_Escort_Walk_2`** *(non-blocking, `progress = 0.52`)*:
  1. *(Raka)* `"Selain terowongan barat, apa tidak ada jalan keluar lain?"`
  2. *(KangDarma)* `"Nggak ada, Mas Raka. Di ujung musholla sungai deras, di belakang sekolah hutannya rapat."`
- Wait callout: **`Act1_Escort_WaitPlayer`** → *(KangDarma)* `"Sini, Mas... jangan ketinggalan. Bengkelnya nggak jauh di depan."`

#### 1B-2. Workshop Handoff Cutscene at `B17_BengkelMotor` (`NPC_KangDarma` / `_Car` — `cutscene, lock`)
1. *(KangDarma)* `"Tuh, Mas Raka, aman di depan bengkel. Businya udah saya lepas tadi pagi biar kering, tinggal karburatornya belum kebongkar."`
2. *(KangDarma)* `"Besok pagi baru sempat saya beresin tuntas. Sekring lampu bengkel juga lagi putus, jadi sore ini dalemnya agak remang."` *(tease `SQ-04`)*
3. *(Raka)* `"Nggak masalah, Mas Darma. Saya udah kebantu banget kendaraan saya diamanin ke sini."` *(Car: `"kendaraan kami"`)*
4. *(Flashlight & HT Saluran 3 moved to **post-`SQ-04` at dusk `17.25 WIB`** in Act 1C — no longer handed over here!)*
5. *(In Act 1B `B17`, Raka confirms his `Camera35mm` is ready for `DOC-01` before visiting Bu Lastri.)*
6. *(Raka)* `"Makasih banyak, Mas. Tadi di rumah Mas sempet wanti-wanti jangan sebut soal anaknya Bu Lastri keras-keras... memangnya kenapa?"`
7. *(KangDarma · Worried · pause 1.1s)* `"Di kampung sini, urusan orang hilang selalu ditutup rapat, Mas. Nggak ada yang mau bahas."`
8. *(KangDarma · Serious · Warn · pause 0.85s)* `"Kalau nanti Mas ketemu Pak Lurah atau warga lain, jangan langsung kelihatan kayak lagi ngorek berita."`
9. *(Raka)* `"Paham, Mas. Kebetulan kamera film saya masih aman di tas. Sebelum ke rumah Bu Lastri, saya keliling ambil beberapa foto desa dulu aja."`
10. *(Raka)* `"Longsoran terowongan, gerbang depan, sama suasana sore di tengah kampung... biar kelihatan kayak liputan desa biasa."`
11. *(KangDarma)* `"Nah, itu lebih aman, Mas Raka. Habis ambil foto-fotonya, balik ke bengkel sini sebentar ya, nanti saya tunjukkan arah rumah Bu Lastri."`
- Re-talk & return handoff (`[VO]`): **`Act1B_Darma_DuringDOC01`**, **`Act1B_Darma_AfterDOC01`** (3 lines — gives straight direction from front of bengkel + **`RT 02 nomor 05`** (`[2]` & `Repeat[1]` rewritten `[text]` pending TTS regen; `'tadi'` in `[1]` queued too)), & **`Act1B_Darma_GoBuLastri_Repeat`** (sequence #185).

#### 1B-3. `DOC-01` Photo Thoughts & Completion (`DialogueData` — non-blocking, `5/5` targets)
- **`Act1B_Photo_Longsor`** (`[VO]`): `"Masuk. Tebing terowongan barat benar-benar ketutup total, nggak mungkin keluar lewat sini sebelum dibersihkan."`
- **`Act1B_Photo_Gerbang`** (`[VO]`): `"Gerbang Desa Jagad Liya... kalau dilihat sore begini, tenang sekali. Beda jauh sama peringatan orang-orang di jalan kemarin."`
- **`Act1B_Photo_PusatDesa`**: `"Warganya kelihatan santai ngobrol sore begini, padahal baru saja ada anak kampung yang hilang... aneh juga."`
- **`Act1B_Photo_Pendopo`** *(added in living village pass)*: Captures playing kids & `B02_Pendopo_3D` square (`ACT1B_VILLAGE_VOICE_ATLAS`).
- **`Act1B_Photo_BalaiDesa`** *(added in living village pass)*: Captures `B16_BalaiDesa` & afternoon villagers (`ACT1B_VILLAGE_VOICE_ATLAS`).
- **`Act1B_DOC01_Complete`** (`[VO]`): `"Foto pembukanya sudah cukup. Aku balik ke bengkel Mas Darma dulu untuk tanya alamat rumah Bu Lastri."`

#### 1B-4. 4 Afternoon Ambient Villagers (`cutscene, lock` + `_Repeat`, Unhurried Natural Introductions) & North Warning
- **`Act1B_Ambient_PakKarno`** (+ `_Repeat`): Warm reunion back-and-forth with Raka from Warung Mbah Ningsih yesterday; explains he crossed before heavy rain & got stuck by landslide too; reiterates warning against approaching Beringin Utara.
- **`Ambient_PakGito`** (+ `_Repeat`): Polite afternoon greeting → Raka introduces himself (`"Raka"`) → Gito introduces himself returning from south ricefields, full harvest despite pests next village over, casual talk about rain helping irrigation for new seedlings (`[VO]` stripped on rewritten line 4 & `_Repeat` to avoid audio mismatch).
- **`Ambient_MbokTini`** (+ `_Repeat`): Polite post-rain greeting → Raka introduces himself (`"Raka"`) → Mbok Tini hurrying to shop before lock-up → understated, hushed sympathy for Bu Lastri at the south end without blabbing secrets in public.
- **`Ambient_MasBagus`** (+ `_Repeat`): Polite stranger greeting (`"orang baru di sini ya?"`) → Raka introduces himself (`"Raka"`) → Bagus introduces himself as outsider timber driver stuck by `L09` landslide → Raka confirms he's stuck too → Bagus shares unease about villagers looking away over the boarded-up `B15` school.
- **`Act1B_NorthBorder_Warning`** *(Thought)*: Recalls Mas Darma & Mbah Ningsih's warning against crossing Beringin Utara.
- **Additional Afternoon Ambient Villagers & Playing Kids (14 total spawned from server start until Act 2A `20.15`, ALL unique `ModelStreamingMode.Atomic` models, zero forced bio dumps, zero spoilers):**
  - **`Act1B_Pre_BuSari`** (+ `_Repeat`, `B04` behind counter, prompt `"Pemilik Warung"`): Warmly welcomes Raka to `"Warung Bu Sari"` offering kopi/teh hangat (NO gorengan/makan/lapar offers) → **Raka politely declines** because he's still hurrying to look around before dark.
  - **`Act1B_Pre_PakSlamet`** (+ `_Repeat`, seated inside `B05_PosRonda_3D`, prompt `"Penjaga Pos Ronda"`, distinct hansip/ronda model NOT Pak Warsito): Politely checks newcomer & introduces self as `"Slamet"` → Raka gives name → warns about slippery road & pre-18.00 fog (only ambient guard keeping curfew warning; `_Repeat` softened to casual greeting, `[VO]` stripped on rewritten `_Repeat`).
  - **`Ambient_PakHendra`** (+ `_Repeat`, `B16`, prompt `"Pak Hendra"`): Asks if Raka needs Balai Desa/Pak Lurah → casually drops `"Hendra"` at end (`revealSpeaker`).
  - **`Ambient_BuNarti`** (+ `_Repeat`, chatting with Hendra at `B16`, prompt `"Bu Narti"`, `displayName = "BU NARTI"`, `secretUntilRevealed = true`): Natural Javanese ibu-ibu curiosity (`"baru kelihatan ya? Lagi mampir ke tempat saudara?"`), introduces self as `"Narti"` (`revealSpeaker = "BuNarti"`), remarks on cool air, kids chasing endlessly in front of pendopo, & Bu Sari's pisang goreng (`[VO]` stripped on rewritten line 3 & `_Repeat`).
  - **`Ambient_MbahKarto`** (+ `_Repeat`, `B03` Musholla, prompt `"Mbah Karto"`, `displayName = "MBAH KARTO"`, `secretUntilRevealed = true`, auto-hunch): Quiet elder greeting (`"Datang dari kota ya?"`), introduces self as `"Mbah Karto"` (`revealSpeaker = "MbahKarto"`), calm small talk about cool rain-washed musholla courtyard (`[VO]` stripped on rewritten line 3 & `_Repeat`).
  - **`Ambient_KangYanto`** (+ `_Repeat`, strolling south–center lane, prompt `"Kang Yanto"`, `displayName = "KANG YANTO"`, `secretUntilRevealed = true`, natural 5-beat intro): Greeting stranger (`"main ke tempat saudara?"`) → Raka gives name `"Raka"` & asks what he's doing → introduces self as `"Yanto"` (`revealSpeaker = "KangYanto"`) checking drains after rain → Raka asks about south sawah → warns slippery closed gate (`[VO]` stripped on rewritten sequence to avoid mismatch).
  - **`Ambient_BuWati`** (+ `_Repeat`, strolling north–warung lane, prompt `"Bu Wati"`, `displayName = "BU WATI"`, `secretUntilRevealed = true`, natural intro): Hurried passing remark rushing home to bring in laundry before dusk wind → introduces self as `"Wati"` (`revealSpeaker = "BuWati"`) (`_Repeat` softened to laundry small talk, `[VO]` stripped on added/rewritten lines).
  - **Playing Village Kids (`B02_Pendopo_3D` open square, label `"ANAK DESA"`, distinct child rigs NOT Laras/Ratna — NO robotic `"Namaku..."` intros!):** **`Ambient_Anak_Dimas`** (+ `_Repeat`: shy/cheeky `"Eh...? Mas siapa? Bukan orang kampung sini ya?"` + tag banter), **`Ambient_Anak_Bima`** (+ `_Repeat`: breathless curiosity about Raka's camera + sandal jepit banter blaming Dimas for cheating; `[VO]` stripped on rewritten line 3), **`Ambient_Anak_Siti`** (+ `_Repeat`: shy girl resting near pendopo joking the loser buys iced drinks at the warung; `[VO]` stripped on rewritten line 3 & `_Repeat`). Zero mention of Laras, 1981, or Ratna.

#### End-of-Act-1B Knowledge Snapshot *(CRITICAL GATE FOR ACT 1C!)*
- **NEWLY ESTABLISHED IN ACT 1B:** Mas Darma now knows Raka's name (`"Mas Raka"`); Raka has **`Camera35mm`** (Flashlight & HT moved to **after `SQ-04`** as dusk sets in!); Raka knows workshop fuse is blown (`SQ-04` tease), saw boarded-up SD mentioned by Mas Bagus (`B15` tease), photographed `L09` landslide + `GerbangWening_3D` + lively afternoon village (`DOC-01` 5/5), and is now heading to **`B01_FamilyHouse`** (grounded landmark wording, zero compass jargon) to meet **Bu Lastri**.
- **STILL LOCKED entering Act 1C:** Name **`"Laras"`** (unlocked BY Bu Lastri during `NPC_BuLastri`!), **`"Ratna"`**, **`"1981"`**, **`"Perjanjian Sela"`**, **`"Sedekah Batas"`**, **`"Jagad Liya"`** spirit realm.

---

### MILESTONE 2 — ACT 1C (*Investigasi Bu Lastri `B01` & Tugas Bengkel Barat `SQ-04` `B12`* · Sabtu, 19 Okt 1996 · 16.10–17.25 WIB) `[LIVE · MIXED VO — 8 Act 1C rewritten lines text-only pending TTS regen: LeaveB01, SQ04_Intro[5,6], SQ04_During[1], SQ04_Done[5–8]]`

#### 1C-1. B01 Front Door 3-Knock Sequence & Front Doorway Cutscene (`B01_FamilyHouse`)
- **Knock 1 (Silent):** Quiet wood knocks only — **no Raka thought/TTS line**.
- **Knock 2 (Silent + Footstep):** Quiet wood knocks + muffled indoor wood footstep shuffle (`211987063`) — **no Raka thought/TTS line**.
- **Knock 3 (`Act1C_Lastri_FromInside`, BuLastri muffled):** `"...Iya, sebentar..."` → unlocks & swings open `Door_Front`, Bu Lastri steps smoothly to doorway and speaks face-to-face!
- **`NPC_BuLastri`** `(cutscene, lock, 4-stage micro-arc, Kore voice)`:
  - Tired doorway greeting mistaking Raka for village clerk → Raka gives name (`"Raka"`), mentions Mas Darma pointed him here, states he is a journalist from town.
  - **`revealSpeaker = "BuLastri"`**: `"Oh, Mas ini tamu yang kata warga dirawat Darma semalam ya? Saya Lastri. Anak saya... namanya Laras, kelas dua SD."` (**UNLOCKS `"Laras"`!**).
  - Reveals cover story (`"Orang balai desa bilang Laras hanyut di bendungan. Tapi dia takut air, Mas... ke pinggir kali saja nggak berani."`), mentions shadows drawn behind `"pohon beringin besar ujung desa"` (landmark wording).
  - Starts **`SQ-06` Part 1** (asks Raka to keep Laras's favorite belongings safe if found).
  - Invites Raka inside and walks slowly (`4.6 studs/s`, `useDirectWaypoints = true`, `disableJump = true`) to outside `Door_KamarLaras`.
- **`Act1C_BuLastri_DoorArrival`** `(cutscene, lock)`: `"Ini kamarnya, Mas... saya nggak kuat masuk lagi. Buku gambar sama fotonya ada di atas meja belajar."` → after `10.6s`, Bu Lastri walks manually back (`4.4 studs/s`, `B01_LASTRI_RETURN_WAYPOINTS`) to `Dalem_Kursi2` and sits via `SeatService:NpcSit`.
- Re-talks: **`Act1C_BuLastri_DuringRoom`**, **`Act1C_BuLastri_AfterRoom`** (mandatory **`Act1_PamitBuLastri`** farewell — `"Makasih banyak ya, Mas Raka... titip dijaga baik-baik. Saya duduk di sini dulu."`, **zero mention of Mas Darma!**) → after `7.4s`, Raka's quiet transition thought **`Act1C_Raka_LeaveB01`** *(text-only pending TTS regen)* (`"Aku balik ke bengkel dulu, mau ngobrol sama Mas Darma soal temuan di kamar Laras."`) hands off to `Act1_TemuiDarmaSQ04` at `B17`!

#### 1C-2. `KamarLaras` Clues (`NOTE 02`, `FotoKeluargaLaras`, `DOC02_SketsaLaras`)
- **`Act1C_Inspect_Note02`** *(Thought)*: Reacts to grade-2 handwriting mentioning `"masnya di bawah beringin"` & `"rumahku yang asli ada di balik kabut"`. *(Non-droppable `SharedPickup` hides locally via `LocalTransparencyModifier = 1` + disables prompt upon pickup while remaining intact for co-op teammates.)*
- **`Act1C_Inspect_FotoLaras`** *(Thought)*: Stores Laras's family photo safely per Bu Lastri's request. *(Hides locally upon pickup.)*
- **`Act1C_Photo_SketsaLaras`** *(Thought, `DOC-02` #1)*: Notes tall dark-cloth figure drawn above every village roof.
- **`Act1C_KamarLaras_Complete`** *(Thought)*: `"Buku gambar, foto, sama sketsa dindingnya sudah kudapat semua. Aku pamit dulu ke Bu Lastri di ruang tamu."` → advances to **`Act1C_PamitBuLastri`** (`Act1_PamitBuLastri`).

#### 1C-3. `SQ-04` Bengkel Barat (`B17` ↔ `B12_RumahKayuBarat`)
- **`Act1C_Darma_SQ04_Intro`** `(cutscene, lock, NO re-intro)`: Checks on Bu Lastri; Raka shares Laras fears water & sketches → Darma quietly cautions not to speak loudly outside (**zero `"Ratna"`/`"1981"` leak!**); asks Raka to fetch **`Kunci Inggris`** (internal Tool ID `KunciPas`, flat on `Dapur_MejaMakan`) + 2 ceramic plug fuses (hidden inside `"rumah kayu samping bengkel"` — **no exact cabinet/shelf spoiler in dialogue or objectives!**) and unbar the kitchen back door from inside (rewarding exploration shortcut via tactile 2-stage lift+slide `Unbar` simulation, `B12ShortcutUnbarred = true`, brackets mounted on `Door_Back.Leaf` so zero floating wood, **omitted from objective checklist**). Promises spare bandage.
  - *[ALL 9 ACT 1C PATCHED/NEW LINES NOW 100% VOICED via `ACT1C_PATCH_ATLAS = rbxassetid://127694601155614`! Also voiced `Amb_Bima_03`, `Amb_Siti_03` (`Leda`), `Amb_Siti_Rep` (`Leda`), `Amb_BuNarti_03` (`Aoede`). 7 minor Act 1B ambient lines (`Ambient_KangYanto[1..5]`, `Ambient_MbahKarto[3]`, `Ambient_MbahKarto_Repeat[1]`) remain text-only pending Gemini Free-Tier daily quota reset; `BuNarti_Repeat`, `BuWati`, & `PakGito` are now `[VO]` via `EXTRA_MISSING_VOICE_ATLAS` (`82016519777720`).]*
- Re-talk: **`Act1C_Darma_SQ04_During`**.
- **`Act1C_SQ04_BrokenEarly`** *(Thought, before SQ-04)*, **`Act1C_SQ04_NeedParts`** *(Thought)*, **`Act1C_SQ04_HoldWrench`** *(Thought, voiced: `"Harus pakai kunci inggris buat buka baut kotak sekring ini."` — `Bengkel_KotakSekring_SQ04` remains **inspectable** without `KunciPas` equipped, bolts rattle & refuse to loosen with warm-amber inline notice!)*, **`Act1C_SQ04_UnbarredB12`** *(Thought)*, **`Act1C_SQ04_FuseboxFixed`** *(Thought, after 3-stage `FuseBoxMinigameController` simulation; full `5.85s` line + `1.95s` calm silence before Mas Darma speaks!)*.
- *(Note: `NOTE 02`'s full canon text including `"kalau orang-orang bawa obor... sawahnya kering"` lives in `TabMenuController.Note02_BukuGambarLaras.noteBody` / Tool `NoteBody`, NOT spoken aloud in `Act1C_Inspect_Note02`.)*
- **`Act1C_Darma_SQ04_Done`** `(cutscene, lock, waits 8.4s so Raka's line finishes cleanly)`: Lines 1–4 retain `ACT1C_VOICE_ATLAS_B` (`Sw_Bengkel` `1.35`, dusk `15.5 → 17.25`, **`Flashlight` + `HTRadio` Ch 3 + `+1 Bandage`**). Lines 5–8 rewritten **`[text]`** (stale audio stripped pending TTS regen): pure investigative reason (ALL food/hunger reasoning removed!) → suggests asking around at Warung Bu Sari because before the school was boarded up, children used to walk past it and it's the liveliest spot in the afternoon.

#### End-of-Act-1C Knowledge Snapshot *(CRITICAL GATE FOR ACT 1D!)*
- **NEWLY ESTABLISHED IN ACT 1C:** Missing child's name **`"Laras"`** (grade 2 SD, fears water); `NOTE 02` (`"masnya di bawah beringin"`, `"rumahku yang asli ada di balik kabut"`, `"kalau orang-orang bawa obor... sawahnya kering"`); `FotoKeluargaLaras` saved; `DOC-02` #1 photographed; `B12_RumahKayuBarat` unlocked & rear kitchen shortcut unbarred (`B12ShortcutUnbarred = true`); `B17_BengkelMotor` workshop lit (`SQ04Completed = true`); **Raka now holds `Flashlight` + `HTRadio` (Ch 3) + `+1 Bandage`** as dusk sets in (`17.25`); screwdriver primed for Act 1E.
- **STILL LOCKED:** **`"Ratna"`**, **`"1981"`**, **`"1951"`**, **`"1966"`**, **`"Perjanjian Sela"`**, **`"Sedekah Batas"`**, **`"Pinilih"`**, **`"Penari Merah"`**, **`"Jagad Liya"`** spirit realm.

---

### MILESTONE 2 — ACT 1D (*Keliling Desa Sore: `SQ-02`, `SQ-03`, `SQ-05`, `DOC-02` #2–#5 & Pak Lurah `B16`* · Sabtu, 19 Okt 1996 · 17.25–18.15 WIB) `[LIVE · VO via ACT1D_VOICE_ATLAS_P1 126962223153003 + _P2 71586552643296 + _P3 105063665910884 (105 clips); Barrier_CemeteryClosedAfterSQ03[1] text-only pending quota]`

#### 1D-1. `SQ-02` Warung Kopi Sore — Tukar Informasi (`B04` ↔ `B05` ↔ `B07` ↔ `B04`, `17.25 → 17.42 WIB`)
- **`NPC_BuSari`** / **`Act1D_BuSari_SQ02_Intro_Known`** `(cutscene, lock)` + **`Act1D_BuSari_SQ02_During`**, **`Act1D_SQ02_PickupTray`**, **`Act1D_SQ02_NeedTray`**: Raka drops by to ask if Bu Sari saw Laras pass along the SD route (no food/gorengan pretext); reluctant to talk openly out front, Bu Sari trades info + film roll for delivering **`NampanKopi`** to Pak Slamet at **`"pos ronda depan"`** and Mbah Wiro (`RT 03 · NO. 03`). (`Intro_Known[1]` fixed to `"Eh, Mas yang tadi..."` since Raka never gave his name in `Act1B_Pre_BuSari`!)
- **`Act1D_PakSlamet_SQ02_Deliver`** / **`_Known`** (+ `_Repeat`): Accepts coffee at `B05` (`KopiSajian_Slamet`); confirms the bridge is **always chained every dusk** (aligned with Act 1A drone view), while the new order *beberapa hari lalu* from village hall was boarding up `B15` SD + 18.00 curfew & empty kentongan warning.
- **`Act1D_MbahWiro_SQ02_Deliver`** (`revealSpeaker = "MbahWiro"`) + **`Act1D_MbahWiro_SQ02_WaitTray`**: Accepts coffee at `B07` porch (`KopiSajian_Wiro`) **curtly & guardedly** — tells Raka to return Bu Sari's tray before dark (**NO** chore dump, **NO** offer to come back with questions!).
- **`Act1D_BuSari_SQ02_Done`** (+ `Act1D_BuSari_Repeat`): **Info payoff** — Laras never walked toward the river/dam; village hall officials bulk-bought kerosene & kemenyan and turned toward the old cemetery path; rewards **`RollFilm35mm`** (`+12` frames), unlocks **`B04.Doors.Door_Back`** shortcut, and **Bu Sari** tells Raka to ask **Mbah Wiro** (*juru kunci makam tua* whom Raka just delivered coffee to!), tweens dusk to **`17.42 WIB`**, enters `Act1D_SQ03_TalkWiro` (**`GerbangMakam_3D` remains CLOSED & padlocked**, `B07` `Sw_Dalem` ON, `SQ03B07Unlocked = true`).

#### 1D-2. `SQ-03` Makam Tua — Tukar Informasi (`B07` ↔ `L04_OldCemetery` ↔ `B07`, `17.42 → 17.58 WIB`)
- **`Act1D_MbahWiro_SQ03_Intro`** `(cutscene, lock)`: Raka protects Bu Sari's anonymity (`"Saya dengar Mbah juru kunci makam tua"`). Reluctant caretaker deflection (claims kerosene/kemenyan was just *bersih-bersih makam malam Jumat kemarin*, since today is Saturday!); lets Raka peek before `18.00` only if Raka sweeps kamboja leaves & pulls weeds off 3 neglected graves. **`KunciMakamSore`** hidden inside **`B07.Interior.Kamar_Nakas`** (`nakas_door_Node`), **`SapuLidi`** beside front door inside; return both.
- **Gate / Broom / Return Thoughts:** **`Act1D_SQ03_GateLockedNoKey`**, **`Act1D_SQ03_HoldKey`**, **`Act1D_SQ03_GateUnlocked`** (smoothly swings BOTH actual wrought-iron leaves of **`GerbangMakam_3D`** inward `76°` over `1.35s` + hides `gerbang_makam_gembok` + `CemeterySQ03Active = true`), **`Act1D_SQ03_NeedBroom`**, **`Act1D_SQ03_NeedBroomToReturn`**, **`Act1D_SQ03_BroomReturned`**, **`Act1D_SQ03_NeedReturnBroom`**, **`Act1D_SQ03_AllDone`**.
- **Order-Independent Scattered Grave Weeds (`MakamKijing_13/53/77`):** **`Act1D_SQ03_Weed_1_1951/1966/1981`**, **`Act1D_SQ03_Weed_2_1951/1966/1981`**, **`Act1D_SQ03_Weed_3_1951/1966/1981`** (fades `nisan_siklus_<yr>_1996_canvas.Transparency` `1 -> 0` as weeds fade out; preserves `'R.'` photo callback on whichever beat uncovers `1981` — **NEVER `"Ratna"`!**), plus **`Act1D_SQ03_EmptyPit`** (recessed 3D `OpenGrave_LiangLahat` with *ceruk*, roots, teak *papan penutup liang*, *tikar*, `cangkul`, and PBR `OpenGraveLantern`).
- **`Act1D_MbahWiro_SQ03_During`**, **`Act1D_MbahWiro_SQ03_Done`** (+ **`Act1D_SQ03_AfterWiroLie`**, `Act1D_MbahWiro_Repeat`, **`Barrier_CemeteryClosedAfterSQ03`**): Takes back broom/key (`_consumeAllTeamTools`), defers swinging `GerbangMakam_3D` shut until teammates exit (`Barrier_CemeteryClosedAfterSQ03`), **coldly gaslights/deflects** (claims old stone carvings eroded in rain & claims the fresh pit is just a `"galian resapan air hujan"`), sends Raka away toward Mbah Karto (`B03`); **`Act1D_SQ03_AfterWiroLie`** clocks the obvious lie (burial planks stacked beside the pit!), tweens dusk to **`17.58 WIB`**.

#### 1D-3. `SQ-05` Musholla Sore — Tukar Informasi (`B03_Musholla`, `17.58 → 18.06 WIB`)
- **`Act1D_MbahKarto_SQ05_Intro`** / **`_Known`**, **`_During`**, **`Act1D_SQ05_AllDone`**, **`Act1D_MbahKarto_SQ05_Done`**, **`Act1D_MbahKarto_Repeat`**: Fearful elder warning on `18.00` kentongan (*kunci pintu & jangan menengok suara di kabut*), trades warning for straightening 3 sajadah + flipping all 3 musholla lights (`Switch_Teras`, `Switch_RuangSholat`, `Switch_RuangToa`; gentong wudhu task retired, `FillGentongPrompt.Enabled = false`); directs official questions to **Pak Lurah at Balai Desa** (no whistleblower archive tip!). Tweens dusk to **`18.06 WIB`**, unlocks `B16LurahUnlocked = true`.

#### 1D-4. Pak Lurah Suroto (`B16_BalaiDesa`), `DOC-02` #2–#5 & Contextual Reactions (`18.06 → 18.15 WIB`)
- **`NPC_PakLurah`** `(cutscene, lock)` (+ `Act1D_PakLurah_Repeat`): Formal bureaucratic deflection (`"terpeleset di dekat bendungan"`, warns against newspaper coverage & night wandering) — motivates Act 1E `B16` archive stealth.
- **`DOC-02` Photos:** **`Act1D_Photo_PapanUtara`**, **`Act1D_Photo_RantaiL05`**, **`Act1D_Photo_PintuSD`**, **`Act1D_Photo_Nisan`**, **`Act1D_DOC02_Complete`**.
- **Clue Inspections & Tap:** **`Act1D_Inspect_JejakSepatu`**, **`Act1D_Inspect_PapanBeringin`**, **`Act1D_Inspect_PetaDesa`**, **`Act1D_Kentongan_Tap`**.
- **Camera Flash Reactions:** **`Act1D_Flash_BuSari`**, **`Act1D_Flash_PakSlamet`**, **`Act1D_Flash_Mbah`** (`MbahKarto`), **`Act1D_Flash_MbahWiro`** (`MbahWiro`), **`Act1D_Flash_PakLurah`** (`"Mas..."` no leaked name), **`Act1D_Flash_Warga`** (`"lampu kilat"`), **`Act1D_Flash_Anak`**.
- **`Act1D_DuskComplete`** (`18.15 WIB`, `ClockTime = 18.25`, `StoryAct = "Act1_Petang"`): `"Jawaban Pak Lurah terlalu rapi. Kalau pintu ruang arsip di sebelah terus ditutup rapat, pasti ada yang disembunyikan."`
- *(All Act 1D world props wired & Playtest-verified in Studio: `Act1D_Inspect_JejakSepatu`, `Act1D_Inspect_PapanBeringin`, `Act1D_Inspect_PetaDesa`, `Act1D_Kentongan_Tap`, `NisanSiklus_1951/1966/1981`, `RumputNisan_*`, `LeafPiles_SQ03`, `Sajadah_1..3`, `GentongWudhu_SQ05`, `RollFilm35mm`.)*

#### End-of-Act-1D Knowledge Snapshot *(CRITICAL GATE FOR ACT 1E!)*
- **NEWLY ESTABLISHED IN ACT 1D:** `SQ-02`, `SQ-03`, `SQ-05` complete; `DOC-02` **`5/5`** complete; `B04.Doors.Door_Back` unlocked; `RollFilm35mm` economy live (`12` frames + reload); cycle years **`1951`, `1966`, `1981 R.`** + empty 4th grave pit discovered physically at `L04` (`L04` now locked again); child shoe prints outside boarded `B15`; Pak Lurah Suroto's official cover-up & ban on interviewing villagers; dusk at **`18.15 WIB`**.
- **STILL LOCKED:** Full name **`"Ratna"`** (`'R.'` only!), **`"Perjanjian Sela"`**, **`"Sedekah Batas"`**, **`"Pinilih"`**, **`"Penari Merah"`**, **`"Jagad Liya"`** spirit realm.

---

### MILESTONE 2 — ACT 1E (*Stealth Petang `B16_BalaiDesa` [`DOC-03`] & First Indoor Horror `B15_SDDesa` → `20.15 WIB`* · Sabtu, 19 Okt 1996 · 18.15–20.15 WIB) `[LIVE · 35 sequence / 51 baris — 31 aktif [VO 139894406463012] Canonical (+ Act1D_RestAtB18[1] = 32 klip) · 13 dibisukan di Act1EStoryModule · 0 ref 119397173858198 Rejected]`

- **`Act1E_DuskLockdown`** `[VO 139894406463012]` *(Thought, `18.15`)*:
  1. `"Warga sudah masuk rumah semua. Pintu depan balai desa juga sudah dikunci."`
  2. `"Ada senter ronda lewat di halaman depan. Jendela samping ruang arsip tadi agak terbuka."`
- **`Act1E_Slamet_CatchB16`** `[VO 139894406463012]` *(`PenjagaRonda`, cutscene/lock — non-lethal, knows `"Mas Raka"` from Act 1D)*:
  1. `"Mas Raka? Balai desa sudah tutup sejak maghrib."`
  2. `"Tolong jangan mendekat ke sisi samping. Mari saya antar kembali ke depan pos."`
- **`Act1E_B16_FrontLocked`** *(dormant/unused — teks toast `StoryLockMessage`)*: `"Pintunya terkunci rapat dari luar. Pak Lurah sudah pulang."`
- **`Act1E_B16_ClimbWindowIn`** *(muted in `Act1EStoryModule` `v967`)*: `"Engsel jendelanya agak longgar. Untung tidak ada yang mengunci dari dalam."`
- **`Act1E_Inspect_Note06`** `[VO 139894406463012]` *(NO `"Ratna"` — only redacted `'R'`!)*:
  1. `"17 Oktober 1981... namanya ternoda, cuma terbaca huruf depannya, R."`
  2. `"Ada surat camat juga di baliknya. Kasus itu ditutup karena panen sawah desa ini."`
- **`Act1E_Photo_DOC03_Arsip`** *(muted in `Act1EStoryModule` `v967`)*: `"Berkas aslinya kubiarkan di meja supaya tidak ketahuan. Fotonya sudah cukup jelas."`
- **`Act1E_Photo_DOC03_Kas`** *(muted in `Act1EStoryModule` `v967`)*: `"Daftar belanja kemenyan, kain mori, dan minyak tanah ini pakai kas desa semua."`
- **`Act1E_Pickup_KunciRuangGuru`** *(muted in `Act1EStoryModule` `v967` — SFX + auto-toast `NotificationController`)*: `"Labelnya kunci Ruang Guru SD. Kusimpan dulu, siapa tahu nanti berguna."`
- **`Act1E_Pickup_KunciKelas1`** *(muted in `Act1EStoryModule` `v967` — SFX + auto-toast)*: `"Labelnya kunci Kelas 1. Bisa dipakai untuk membuka gembok dari selasar."`
- **`Act1E_Pickup_KunciKelas3`** *(muted in `Act1EStoryModule` `v967` — SFX + auto-toast)*: `"Labelnya kunci Kelas 3. Bisa dipakai untuk membuka gembok dari selasar."`
- **`Act1E_SD_Kelas1NeedKey`** *(muted in `Act1EStoryModule` `v967` — handled by `LockInteractController`)*: `"Pintu Kelas 1 digembok. Mungkin kuncinya ada di Ruang Guru."`
- **`Act1E_SD_Kelas3NeedKey`** *(muted in `Act1EStoryModule` `v967` — handled by `LockInteractController`)*: `"Pintu Kelas 3 digembok. Mungkin kuncinya ada di Ruang Guru."`
- **`Act1E_Pickup_KunciBelakangLurah`** *(muted in `Act1EStoryModule` `v967` — SFX + auto-toast)*: `"Kunci pintu belakang rumah Pak Lurah. Disimpan di laci meja kerjanya ternyata."`
- **`Act1E_B16_LeaveArsipReady`** `[VO 139894406463012]`: `"Foto dan kuncinya sudah lengkap. Keluar lewat jendela tadi sebelum senter ronda balik lagi."`
- **`Act1E_B16_Exited`** `[VO 139894406463012]`: `"Sebaiknya kutemui Mas Darma di bengkel. Dia perlu tahu soal berkas tahun 1981 itu."`
- **`Act1E_Darma_Consult`** `[VO 139894406463012]` *(cutscene/lock — 8 lines, `17 Okt 1981` tremor + Laras motive + handyman vent motive, ZERO `"Ratna"`/`"adik"` leak!)*:
  1. *(Raka)* `"Mas Darma, maaf mengganggu malam-malam. Saya habis melihat arsip balai desa."`
  2. *(Raka)* `"Ada berita acara anak hilang bulan Oktober 1981. Namanya rusak kena noda, cuma tersisa huruf R."`
  3. *(KangDarma)* `"Jangan bicara itu di luar, Mas. Dari mana Mas bisa masuk ke ruang arsip?"`
  4. *(Raka)* `"Dari jendela samping. Di sana juga tersimpan kunci Ruang Guru SD, tapi ruang kelas Laras dipaku papan dari luar."`
  5. *(KangDarma)* `"17 Oktober 1981... ternyata arsipnya belum dibuang."`
  6. *(KangDarma)* `"Kalau barang sekolah Laras masih ada di loker, atau ada catatan lama di meja guru itu, mungkin bisa membantu."`
  7. *(KangDarma)* `"Dulu saya pernah diminta membetulkan kipas dan kisi ventilasi di belakang gedung SD. Bautnya cuma pakai obeng biasa."`
  8. *(KangDarma)* `"Obeng saya ada di kamar saya di rumah. Ini kuncinya. Buka dulu Ruang Guru dari halaman SD, lalu perhatikan sekitar kelas Laras kalau ada jalan masuk lain. Hati-hati dengan senter Pak Slamet."`
- **`Act1E_Darma_Consult_Repeat`** `[VO 139894406463012]`: `"Kuncinya sudah Mas bawa. Ambil obeng di kamar saya di rumah, lalu periksa Ruang Guru dan sekitar kelas Laras di gedung SD."`
- **`Act1E_SD_BoardedDoor`** *(dormant, audio stripped `v967`)*: `"Pintunya dipaku rapat dari luar. Harus cari jalan masuk lewat belakang gedung."`
- **`Act1E_SD_VentNeedScrewdriver`** *(muted in `Act1EStoryModule` `v967` — handled by `LockInteractController`)*: `"Kisi ventilasinya dibaut kuat. Aku harus memegang obeng di tangan untuk membukanya."`
- **`Act1E_SD_VentOpened`** *(muted in `Act1EStoryModule` `v967` — `CLICK_SFX_ID` only)*: `"Sudah longgar semua. Pelan-pelan saja supaya tidak terdengar ke depan."`
- **`Act1E_SD_DoorJammedEarly`** *(dormant, audio stripped `v967`)*: `"Grendel besinya berkarat macet dari dalam. Coba periksa ruangan di sini dulu."`
- **`Act1E_SD_FuseRestored`** `[VO 139894406463012]`:
  1. `"Loh, baru menyala sebentar sudah mati lagi dari ujung sana..."`
  2. `"Tadi seperti ada bunyi kapur menggores papan tulis di lorong kelas."`
- **`Act1E_SD_FlashReveal`** `[VO 139894406463012]`: `"Barusan... siapa yang berdiri di ujung lorong itu?"`
- **`Act1E_SD_PickupKotakPensil`** `[VO 139894406463012]`: `"Kotak pensil dengan nama Laras. Sebaiknya kusimpan bersama buku gambarnya."`
- **`Act1E_SD_GuruDoorNeedKey`** *(muted in `Act1EStoryModule` `v967` — handled by `LockInteractController`)*: `"Pintu Ruang Guru digembok. Aku perlu kunci Ruang Guru untuk membukanya."`
- **`Act1E_SD_InspectNote05`** `[VO 139894406463012]`: `"Catatan guru tahun 1966. Warga tidak mencari anaknya... mereka sedang menutup gerbang."`
- **`Act1E_SD_ClimaxTrap`** `[VO 139894406463012]`:
  1. `"Suara apa itu?! Pintu Ruang Guru membanting sendiri..."`
- **`Act1E_SD_VentBlocked`** *(dormant/unreachable, audio stripped `v967` — `_sdVentBlocked = false`)*: `"Tertutup rapat oleh lemari buku yang roboh. Satu-satunya jalan lewat grendel pintu kelas sebelah."`
- **`Act1E_SD_VentBlockedOutside`** *(dormant/unreachable, audio stripped `v967`)*: `"Kisi ventilasinya tertutup sesuatu dari dalam."`
- **`Act1E_SD_DoorOpened`** *(dormant, audio stripped `v967`)*: `"Akhirnya terbuka... cepat keluar dari sini."`
- **`Act1E_Pickup_KunciGudangHutan`** *(muted in `Act1EStoryModule` `v967` — SFX + auto-toast)*: `"Labelnya kunci gudang hutan. Tersimpan di laci meja guru Kelas 3. Sebaiknya kutunjukkan ke Mas Darma nanti."`
- **`Act1E_SD_AllDone`** `[VO 139894406463012]`: `"Catatan tahun 1966, kunci gudang hutan, dan kotak pensil Laras sudah ada semua. Sebaiknya aku kembali ke rumah Mas Darma."`
- **`Act1E_Darma_AfterSD`** `[VO 139894406463012]` *(cutscene at `B18` `Tamu_Kursi3`, ~`20.10 WIB`, 5 lines — tired protective warning citing 1966 teacher; Darma walks into `Door_KamarDarma` & locks it)*:
  1. *(Raka)* `"Mas Darma, saya menemukan catatan guru tahun 1966 di Ruang Guru, dan kunci gudang hutan di Kelas 3."`
  2. *(Raka)* `"Isinya soal anak hilang, dan malam hari warga mengosongkan rumah menuju hutan."`
  3. *(KangDarma)* `"Sebelum 1981... ternyata sudah pernah terjadi juga. Kunci gudang itu simpan rapat-rapat dulu."`
  4. *(KangDarma)* `"Sudah lewat jam delapan, Mas. Guru tahun 1966 itu juga hilang karena keluar malam-malam. Istirahat dulu sampai besok pagi, siapa tahu longsornya mulai dibersihkan."`
  5. *(KangDarma)* `"Saya masuk kamar dulu, jangan nekat keluar rumah ya, Mas."`
- **`Act1E_Darma_AfterSD_Repeat`** *(dormant/muted, `123596724624501`)*: `"Saya masuk kamar dulu, jangan nekat keluar rumah ya, Mas."`
- **`Act1E_EmptyVillage_2015`** `[VO 139894406463012]` *(on exiting `B18` after hidden wall-enclosed `20.15 WIB` swap — ZERO `"bengkel"`, ZERO blackscreen cut!)*:
  1. `"Pukul delapan lewat seperempat... lampu jalan, warung, dan pos ronda padam semua?"`
  2. `"Senter ronda Pak Slamet juga tidak ada. Sebaiknya jangan bangunkan Mas Darma dulu... nanti kalau ada apa-apa baru kupanggil lewat HT."`

#### End-of-Act-1E Knowledge Snapshot *(CRITICAL GATE FOR ACT 2A!)*
- **NEWLY ESTABLISHED IN ACT 1E:** `NOTE 06` (`17 Okt 1981`, `'R...'` binti Sumarno + 1982 Camat suppression letter), `BukuKasSesajen` (`DOC-03` 2/2), `KunciRuangGuru` (`"R. GURU"`), `KunciBelakangLurah`, `KunciKamarDarma`, `Screwdriver` (*Obeng*), `KunciKelas1` (`"KELAS 1"`), `KunciKelas3` (`"KELAS 3"`), `NOTE 05` (`21 Nov 1966` teacher diary), `KotakPensilLaras` (`SQ-06` 2/3), `KunciGudangHutan`, village suddenly empty at **`20.15 WIB`** (`StoryAct = "Act2_Malam"`).
- **STILL LOCKED:** Full name **`"Ratna"`** (`'R...'` only!), **`"Perjanjian Sela"`**, **`"Sedekah Batas"`**, **`"Pinilih"`**, **`"Penari Merah"`**, **`"Jagad Liya"`** spirit realm.

---

### MILESTONE 3 — ACT 2A (*Desa Kosong `20.15 WIB`, 3 Rumah Warga `B06`/`B19`/`B08`, Chase Penari Merah `L02→B12` & Barat Laut `B09`/`SW_WoodcutterGubuk`* · Sabtu, 19 Okt 1996 · 20.15–21.30 WIB) `[LIVE · Act2_Darma_RadioDesaKosong [VO] + 20 sequence Act2A_* [text]]`

- **`Act2_Darma_RadioDesaKosong`** `[VO 123596724624501 + 130334849021441]` *(HT Ch 3 call as Raka investigates empty village — Mas Darma ALIVE)*:
  1. `[Radio]` *(KangDarma)* `"Mas Raka, Mas sudah keluar? Rumah tetangga kosong semua, pintunya nggak dikunci... kayaknya persis seperti catatan tahun 1966 itu."`
  2. `[Radio]` *(KangDarma)* `"Hati-hati di jalan, Mas. Cek rumah sekitar dulu, saya coba susul pantau arah hutan."`
  3. `[Thought]` *(Raka)* `"Semua warga lenyap begitu saja... kompor warung bahkan masih menyala."`
- **`Act2A_Photo_DOC04_DesaKosong`** *(Thought, `DOC-04` #1)*: `"Sore tadi warung dan pos ronda ini masih ramai. Sekarang termos kopinya masih mengepul, tapi orangnya lenyap semua."`
- **`Act2A_Inspect_Note03`** *(Thought, `NOTE 03` at `B04`)*: `"Bon minyak tanah lima belas liter untuk obor warga... ditambah sobekan buku ronda soal giliran lima belas tahun."`
- **`Act2A_DesaKosong_Done`** *(Thought)*: `"Persis catatan guru tahun 1966. Aku harus periksa rumah Pak Lurah dan rumah warga yang tertutup sebelum menyusul mereka."`
- **`B06_JogloLurah` (`KunciBelakangLurah` + 2F Poltergeist + Safe `1978`):**
  - **`Act2A_B06_Poltergeist`**: `"Suara gedoran keras dari lantai atas... padahal TV di ruang tengah baru saja menyala sendiri."`
  - **`Act2A_B06_EmptyRoomWet`**: `"Kosong... tidak ada siapa-siapa di dalam, cuma jejak kaki basah di lantai kayu."`
  - **`Act2A_B06_SafeOpened`** (`BuktiSuap1978` + `RollFilm35mm`): `"Kwitansi penutupan proyek pintu air tahun 1978. Pak Lurah juga curiga ada warga sini yang diam-diam mengirim surat ke kota."`
- **`B19_RumahKayuTengah` (Side Window Climb + `NOTE 07` + Unbar Front Door):**
  - **`Act2A_B19_RadioShadow`**: `"Radionya menyala sendiri... barusan seperti ada bayangan lewat di balik tirai dapur."`
  - **`Act2A_Inspect_Note07`**: `"Draf surat kaleng yang dikirim ke redaksiku di kota! Jadi penghuni rumah ini yang memintaku datang sebelum bulan ini habis."`
- **`B08_LimasanTimur` (Screwdriver Window + `CatatanJembatanL05` + Lights Out):**
  - **`Act2A_Inspect_CatatanJembatan`**: `"Jembatan beton digembok dari seberang. Satu-satunya jalan lewat jembatan bambu di ujung sawah, tapi butuh kapak dari gubuk barat laut."`
  - **`Act2A_B08_LightsOut`**: `"Listriknya putus mendadak. Sebaiknya cepat keluar lewat jendela tadi."`
- **`Act2A_RumahWarga_AllDone`**: `"Dari arah pendopo alun-alun terdengar bunyi gamelan pelan... apa masih ada warga yang tertinggal di sana?"`
- **Mini-Arc Penari Merah (`L02_VillageSquare` → `B12_RumahKayuBarat` — ZERO-STUN IMMUNE):**
  - **`Act2A_PenariMerah_Approach`** *(Speech, Raka)*: `"Mbak? Permisi, warga yang lain pada pergi ke mana malam-malam begini?"`
  - **`Act2A_PenariMerah_ChaseStart`**: `"Kepalanya... lari ke barat! Masuk ke rumah kayu samping bengkel!"`
  - **`Act2A_PenariMerah_DoorBarred`**: `"Dia masih menggaruk jendela depan. Pintu dapur belakang sudah terbuka, aku harus menyelinap keluar pelan-pelan."`
  - **`Act2A_PenariMerah_EscapedHT`** *(HT Ch 3 with Mas Darma)*:
    1. `[Radio]` *(Raka)* `"Mas Darma, barusan ada sosok penari berbaju merah mengejar saya dari alun-alun sampai rumah kayu barat."`
    2. `[Radio]` *(KangDarma)* `"Mas Raka tidak apa-apa?! Jangan balik ke alun-alun, Mas, tetap menjauh dari poros tengah!"`
    3. `[Thought]` *(Raka)* `"Itu jelas bukan manusia... pantas warga selalu mengunci rapat pintu begitu gelap turun."`
- **Barat Laut (`B09_RumahBataUtara` & `SW_WoodcutterGubuk`):**
  - **`Act2A_B09_CurtainPeek`**: `"Tirai jendela rumah bata itu baru saja bergerak. Seperti ada yang mengintip dari dalam."`
  - **`Act2A_B09_JanganNoleh`**: `[Whisper]` `"Jangan menoleh..."` → `[Thought]` `"Suara tangisan itu persis di belakang punggungku... ingat pesan Mas Darma, jangan menoleh."`
  - **`Act2A_Pickup_Kerosene`**: `"Jerigen minyak tanahnya masih terisi. Kusimpan dulu kalau nanti butuh menyalakan lentera."`
  - **`Act2A_Pickup_Axe`**: `"Kapak tebang yang masih tajam. Dengan ini aku bisa membuka jalan ke sawah selatan dan jembatan bambu."`
  - **`Act2A_Complete_Ready2B`** *(HT Ch 3 handoff to Act 2B)*:
    1. `[Radio]` *(Raka)* `"Mas Darma, saya sudah dapat kapak sama minyak tanah cadangan di ujung barat laut. Jembatan beton dikunci dari seberang."`
    2. `[Radio]` *(KangDarma)* `"Bagus, Mas Raka. Langit mulai mendung berat, lewat jalur kebun belakang rumah Bu Lastri saja kalau mau memutar ke sawah selatan."`

#### End-of-Act-2A Knowledge Snapshot *(CRITICAL GATE FOR ACT 2B!)*
- **NEWLY ESTABLISHED IN ACT 2A:** `DOC-04` #1 (`DOC04_DesaKosong`), `NOTE 03` (`Note03_CatatanRonda`), `B06_JogloLurah` `1978` safe (`BuktiSuap1978`), `B19_RumahKayuTengah` `NOTE 07` (`Note07_DrafSuratKaleng` + front door unbarred), `B08_LimasanTimur` `CatatanJembatanL05` (`L05` locked from east side -> must detour via `L06` bamboo bridge using `Kapak`), survived **Penari Merah** (`L02→B12`, immune to flash stun, despawned permanently past NW threshold), collected `KeroseneCan` (`B09`) + `Axe` (*Kapak*, `SW_WoodcutterGubuk`). Mas Darma alive on HT Ch 3 directing Raka toward south ricefields behind Bu Lastri's house.
- **STILL LOCKED:** Full name **`"Ratna"`** (`'R...'` only!), **`"Perjanjian Sela"`**, **`"Sedekah Batas"`**, **`"Pinilih"`**, **`"Goa Sela"`**, **`"Watu Sela"`**, **`"Jagad Liya"`** spirit realm.

---

## 3. Global / World System Dialogues `[LIVE]`

- **Escort Wait Callout:** `Act1_Escort_WaitPlayer` → *(KangDarma)* `"Sini, Mas... jangan ketinggalan. Bengkelnya nggak jauh di depan."`
- **Natural World Barriers (`WORLD_BARRIER_VOICE_ATLAS` `[VO]`):**
  - `Barrier_RiverCurrent` / `_2`: Cold fast current on East River (`"Brr... airnya sedingin es..."` / `"Arusnya terlalu deras..."`).
  - `Barrier_LoopingFog` / `_2`: North `L03_OldBanyan` Pedut mist (`"Lho... kabutnya pekat banget. Kok jalannya malah kerasa muter balik ke desa?"`).
  - `Barrier_OuterForest` / `_2`: Map 1 forest edge.
  - `Barrier_OuterSouthMarsh` / `_2`: Map 2 south marsh edge.
  - `Barrier_OuterVillageEdge` / `_2`: Map 2 forest perimeter edge.
  - `Barrier_Act1SouthSawah` / `_2` (Act 1 south sawah fence/muddy path), `Barrier_L05_ChainGate` (`L05` bolted iron bridge gate), `Barrier_L06_Bamboo` (`L06` fallen bamboo pile), `Barrier_RiverDam_Gate` (`RiverDam_3D` locked spiked iron dam gate), `Barrier_CemeteryLocked` (`L04` padlocked cemetery gate).
- **Act 3B.5 `Map3_GoaSela` Hypnotic Walk-In Entry & Collapsed One-Way Exit (`GoaSelaEntryCutsceneController` + `DialogueData` `[LIVE]`):**
  - `GoaSela_HypnoticWhisper_1` *(Whisper, Fade, `PROLOGUE_GHOST_ATLAS` `rbxassetid://81902812333083` slice `1.000..4.014` callback to Prolog Act 6 tunnel)*: `"...Rakaaa..."`
  - `GoaSela_HypnoticTrance` *(Fade)*: *(Raka Thought)* `"Suara itu lagi... dari dalam sana..."` → *(Whisper)* `"...Sini... turun lebih dalam..."`
  - `GoaSela_WakeCollapsedExit` *(Raka Thought, Fade, inside `EntryGrotto` turning 180° to `RuntuhanMulutGoa_Blender`)*: `"Hah...?! Kapan aku sudah masuk sejauh ini...?"` → `"Celahnya runtuh tertutup batu... nggak ada jalan balik."`
  - `GoaSela_InspectCollapsedExit` *(Raka Thought, `InspectCollapsedExitPrompt`)*: `"Batu kapur dan balok tuanya ambruk menutup celah. Harus terus ke dalam."`

---

## 4. Upcoming Story Master Canon Gates (`docs/story-master.md` v2.9)

Quick reference of what each upcoming Act beat is canonically allowed to unlock:

| Beat | Time (1996) | New Canon Unlocks / Reveals |
| :--- | :---: | :--- |
| **Act 1B** | Sab 19 Okt · 15.45 | Escort `B18→B17`; vehicle progress & broken workshop fuse (`SQ-04` tease); `DOC-01` (5 photos: `L09`, `GerbangWening_3D`, `B04` warga, `B02` pendopo/kids, `B16` balai desa); ambient villagers → **return to `B17_BengkelMotor` to receive Bu Lastri's exact address `RT 02 · NO. 05`**. **Still NO `"Laras"`!** *(DOC-02 NOT activated until `Door_KamarLaras` in Act 1C; Flashlight + HT Ch 3 moved to post-`SQ-04` in Act 1C.)* |
| **Act 1C** | Sab 19 Okt · 16.10 | Meet **Bu Lastri** (`B01`) → **UNLOCKS name `"Laras"`** + `"hanyut di bendungan"` cover story + Laras's room (`NOTE 02`, `FotoKeluargaLaras`, `SQ-06`). Also `SQ-04` (`B12` wrenches/fuses + one-way shortcut + `B17` lamp → **Flashlight + HT Ch 3 + `+1 Bandage`**). |
| **Act 1D** | Sab 19 Okt · 17.25–18.15 | Meet **Bu Sari** (`B04`), **Pak Slamet** (`B05`), **Mbah Wiro** (`B07`), **Pak Lurah Suroto** (`B16`). `SQ-02`, `SQ-03` (`L04` gravestones `1951`, `1966`, `1981 R.` + empty 4th pit), `SQ-05` (`B03`), `DOC-02` (5 photos). *(Decimal `ClockTime`: `17.42 → 17.70 → 17.97 → 18.10 → 18.25`.)* |
| **Act 1E** | Sab 19 Okt · 18.15–20.15 | Stealth `B16` (`DOC-03`, **`NOTE 06`** `'R...'` redacted 1981 report + 1982 Camat letter, `KunciRuangGuru`, `KunciBelakangLurah`), `KunciKamarDarma` → `Screwdriver` (*Obeng*) from `B18`, `B15_SDDesa` (5 independent rooms: `Door_Guru`/`Door_Kelas1`/`Door_Kelas3` courtyard padlocks, `Door_Toilet` unlocked, `Door_Kelas2` chained+nailed vent-only; **`NOTE 05`** 1966 diary slams `Door_Guru` without grendel, `KunciKelas1`/`KunciKelas3` [`0/3` Ruang Guru], **`KunciGudangHutan`** in **`K3_MejaGuru.LaciAtas`**, `KotakPensilLaras`), **`Act1_LaporDarmaSD`** → `B18` Darma report → hidden `B18` swap to `20.15 WIB` → exit monologue (`Act1E_EmptyVillage_2015`, no blackscreen). |
| **Act 2A** | Sab 19 Okt · 20.15 | Villagers vanished to sacrifice Laras (`DOC-04` #1, Darma HT call), `B06` safe `1978`, `B19` **`NOTE 07`** (anonymous letter draft), `B08` bridge note, **Penari Merah** chase (`L02→B12`), `B09` kerosene, `SW_WoodcutterGubuk` Axe. |
| **Act 2B** | Sab 19 Okt · 21.30–23.30 | Storm + **Dusun Selatan (`D01–D05`; `D03` lumbung padi menghitam)** + ricefield stealth (`B11`, `B22` `BonekaLaras`, `B23`), `L07`/`B13`, `L06`, East Island (`B24`, `B14` **`NOTE 08`** + BoltCutter, `L05` unlock, `B10` 2F Fuse30A, `RiverDam_3D` + **Mas Darma**, `B25` **`NOTE 09`** + `LenteraPusaka` + `DOC-04` #2) → **escape back across `L05` TOGETHER with Mas Darma (Mas Darma SURVIVES Act 2!)**. |
| **Act 2C** | Sab–Min 19–20 Okt · 23.30–01.15 | `B03` revisit, `B20`, break `L03` *Looping Fog* with lit `LenteraPusaka`, `B07` `1951–1996` puzzle (**UNLOCKS *Serat Wewaler* / `NOTE 10`** + Seal #1), `L04` night stealth (`DOC-05` #1 new `1996` grave, Seals #2–#3), release outer seal at `L08` → unseals `MulutGoaSela` on East Island cliffside while Mas Darma coordinates on HT to follow. |
| **Act 3 (`Map3_GoaSela`)** | Min 20 Okt · 01.15–02.30 | Walk deep into `MulutGoaSela` (`DeepEntryTriggerZone`, no button) → **Hypnotic `"Rakaaa"` Trance Walk & One-Way Collapse Cutscene** (`RuntuhanMulutGoa_Blender` cuts off Mas Darma's HT outside) → 3-sector 90-cell `Terrain` labyrinth (S1 `KampSurvei1978` `NOTE 11` + `Gate1_Besi1978` → S2 `Rongga Lueng Hujan` + `ValveLever_1..3` → S3 `Ceruk Sesajen`, `Bayangan Sela`, `PasakBatu_1951/1966/1981`) → **End of Maze (`Watu Sela`):** catch villagers sacrificing Laras (`DOC-05` #2 no-flash evidence photo); Laras's soul has crossed into the Otherworld & Raka is pulled through `Watu Sela` into *Jagad Liya*! |
| **Act 4 & Epilog** | Min–Sen 20–21 Okt | **Act 4 (*Jagad Liya*):** **Cutscene Sang Ratu (*Ratu Pedut Kidul*) diarak bersama barisan Prajurit Kraton** → sneak through indoor shortcuts + **`NPC_Ratna`** (`1981`) reveal → awaken **`NPC_Laras`** (`FotoKeluargaLaras` + `SQ-06`) → chased by **Prajurit Kraton** → **escape FAILS / cornered** near exit threshold → **Mas Darma arrives & sacrifices himself** holding off the soldiers so Raka & Laras escape to the normal world! **Epilog:** Raka's `DOC-01..05` evidence leads **police to examine/arrest all complicit villagers**, ending at **`L04_OldCemetery`** where Raka, Bu Lastri, & Laras lay **Mas Darma** to rest one final time (`END`). |

---

## 5. Legacy / Unrevised Placeholders in `DialogueData` (DO NOT WIRE AS-IS)

These sequences currently exist in `ReplicatedStorage.Shared.DialogueData` from early prototyping and **must be audited/rewritten** before being wired into their respective Acts:

| Sequence ID | Current Status / Conflict with Live Canon | Action Required |
| :--- | :--- | :--- |
| `Prolog_MbahNingsih_Intro`, `_Car` | Unused legacy version superseded by `NPC_MbahNingsih` (`[VO]`). | Keep dormant / do not wire. |
| `NPC_Laras`, `NPC_Ratna`, `Act3_Whisper_Beringin` | Early 2–4 line drafts for Act 3–Act 4 (`cutscene`/`lockPlayer` not set yet). | Expand & align with `horror-dialogue-conversation-craft` + this ledger when implementing each respective Act! (`Act2_Darma_RadioDesaKosong` is now LIVE in Act 2A.) |
| `Act1E_SD_BoardedDoor`, `Act1E_SD_DoorJammedEarly`, `Act1E_SD_VentBlocked`, `Act1E_SD_VentBlockedOutside` | Dormant/unreachable legacy Act 1E lines (`_sdVentBlocked = false`; 5 independent room redesign). | Leave unreferenced or remove during audio/cleanup pass. *(Also note `Act1E_SD_FuseRestored[2]` & `Act1E_SD_FlashReveal[1]` still say `"lorong"` — queued for next TTS pass.)* |

---

## 6. Lampiran Verbatim Lengkap (DialogueData Live Snapshot — 221 Sequence / 448 Baris)

> **Catatan:** Diekstrak langsung 1:1 tanpa disingkat dari `ReplicatedStorage.Shared.DialogueData` (Studio Edit, 2026-12-29, `v951`). Total: **`405` `[VO]` / `43` `[text]`** (`MISSING_44_VOICE_ATLAS` `83413005529547` [`Approved`]; `ACT1E_VOICE_ATLAS` `119397173858198` saat ini `Rejected` oleh moderasi audio Roblox).

### 6.1 Prolog & Act 1A (Prolog*, Moto_*, NPC_MbahNingsih*, Ambient_PakKarno*, NPC_PakWarsito*, Act1_*)

- **`Act1_DoorLocked_BeforeInspect`**
  1. `[Thought]` *(Raka · [VO])* "Pintunya nggak bisa dibuka... coba aku periksa dulu sekeliling kamar ini."
- **`Act1_Escort_WaitPlayer`**
  1. `[Speech]` *(KangDarma · [VO])* "Sini, Mas... jangan ketinggalan. Bengkelnya nggak jauh di depan."
- **`Act1_Inspect_FotoRatna`**
  1. `[Thought]` *(Raka · [VO])* "Foto lama yang sudah menguning... kelihatannya potret tahun delapan puluhan. Di pojoknya cuma ada inisial 'R.'"
- **`Act1_Inspect_JamDinding`**
  1. `[Thought]` *(Raka · [VO])* "Jam setengah empat sore...? Tunggu, kemarin waktu masuk terowongan sudah hampir maghrib. Berarti aku nggak sadar dari kemarin sore sampai sore ini..."
- **`Act1_Inspect_JendelaKamar`**
  1. `[Thought]` *(Raka · [VO])* "Di luar udah terang, tanahnya basah bekas hujan... aku udah keluar dari terowongan. Tapi ini rumah siapa?"
- **`Act1_Inspect_TehMinyak`**
  1. `[Thought]` *(Raka · [VO])* "Ada segelas teh masih hangat sama botol minyak kayu putih... berarti ada yang bawa dan merawatku ke sini."
- **`Act1_KangDarma_AfterDrone`**
  1. `[Speech]` *(KangDarma [REVEALS:KangDarma] · [VO])* "Nah, kurang lebih begitu keadaan desa kami, Mas. Tenang kalau sore begini..."
  2. `[Speech]` *(Raka · [VO])* "Makasih banyak udah nolongin saya, Mas Darma. Saya mau cek kendaraan saya dulu, sekaligus sebenarnya saya wartawan dari kota yang mau cari tahu soal kabar anak kecil yang hilang di desa ini."
  3. `[Speech]` *(KangDarma · [VO])* "Anak kecil yang hilang? Maksud Mas, anaknya Bu Lastri? Ssst, jangan disebut keras-keras di luar nanti, Mas."
  4. `[Speech]` *(KangDarma · [VO])* "Ayo keluar ikut saya ke bengkel depan sekarang, biar Mas lihat sendiri kendaraannya sebelum ketemu Bu Lastri."
- **`Act1_KangDarma_Intro`**
  1. `[Speech]` *(KangDarma · [VO])* "Eh... udah bangun toh, Mas?"
  2. `[Speech]` *(KangDarma · [VO])* "Syukurlah. Dari semalam sampai siang tadi badan Mas panas dingin."
  3. `[Speech]` *(Raka · [VO])* "Maaf, Mas... saya di mana ini? Bukannya terakhir saya masih di dalem terowongan ya?"
  4. `[Speech]` *(KangDarma [REVEALS:KangDarma] · [VO])* "Tenang dulu, Mas. Kenalkan, saya Darma, tukang bengkel deket gerbang sana."
  5. `[Speech]` *(KangDarma · [VO])* "Kemarin menjelang maghrib saya menemukan Mas pingsan di mulut terowongan, jadi langsung saya bawa ke sini. Hampir seharian Mas tidak sadar."
  6. `[Speech]` *(Raka · [VO])* "Seharian penuh...? Tunggu, Mas, kendaraan saya gimana?! Terus di dalem terowongan kemarin lampunya mati semua, kayak ada sosok di belakang..."
  7. `[Speech]` *(KangDarma · [VO])* "Terowongan buatan tujuh delapan itu emang pengap, Mas. Kalau kabut udah turun, orang baru sering linglung sendiri."
  8. `[Speech]` *(KangDarma · [VO])* "Kendaraan Mas aman, udah saya dorong ke bengkel depan. Cuma semalam kehujanan berat jadi businya kemasukan air, ditambah tebing terowongan longsor ketutup total."
  9. `[Speech]` *(KangDarma · [VO])* "Sudah, tidak usah dipikirkan berat dulu. Biar saya ceritakan sekilas tentang Desa Jagad Liya ini sebelum kita keluar ke bengkel."
- **`Act1_WakeUp_Monologue`**
  1. `[Thought]` *(Raka · [VO])* "Ugh... kepalaku berat banget... Aku... di mana ini?"
  2. `[Thought]` *(Raka · [VO])* "Bukannya tadi aku masih di dalem terowongan ya? Kayak ada sesuatu yang ngejar di belakang..."
  3. `[Thought]` *(Raka · [VO])* "Bentar... rasanya asing sekali. Coba aku lihat sekeliling dulu."
- **`Ambient_PakKarno`**
  1. `[Speech]` *(PakKarno [REVEALS:PakKarno] · [VO])* "Gerimis sore begini enaknya memang ngopi dulu di teras, Mas. Kenalkan, saya Karno, motor Mas mogok tepat di depan warung ya?"
  2. `[Speech]` *(Raka · [VO])* "Iya, Pak... motor saya kehabisan bensin pas depan sini. Desa Jagad Liya masih jauh?"
  3. `[Speech]` *(PakKarno · [VO])* "Sudah dekat kok, tinggal lewat terowongan barat. Coba ngobrol dulu sama yang punya warung sebelah sini, barangkali beliau tahu di mana mandor kebun nitip bensin cadangan."
  4. `[Speech]` *(PakKarno · [VO])* "Cuma pesan saya nanti kalau udah lewat terowongan, jangan keluyuran setelah maghrib ya. Warga di lembah sana agak tertutup sama orang kota."
- **`Ambient_PakKarno_Car`**
  1. `[Speech]` *(PakKarno [REVEALS:PakKarno] · [VO])* "Gerimis sore begini enaknya memang ngopi dulu di teras, Mas. Kenalkan, saya Karno, mobilnya mogok tepat di depan warung ya?"
  2. `[Speech]` *(Raka · [VO])* "Iya, Pak... mobil kami kehabisan bensin pas depan sini. Desa Jagad Liya masih jauh?"
  3. `[Speech]` *(PakKarno · [VO])* "Sudah dekat kok, tinggal lewat terowongan barat. Coba ngobrol dulu sama yang punya warung sebelah sini, barangkali beliau tahu di mana mandor kebun nitip bensin cadangan."
  4. `[Speech]` *(PakKarno · [VO])* "Cuma pesan saya nanti kalau udah lewat terowongan, jangan keluyuran setelah maghrib ya. Warga di lembah sana agak tertutup sama orang kota."
- **`Ambient_PakKarno_DuringTask`**
  1. `[Speech]` *(PakKarno · [VO])* "Pelan-pelan aja beresin terasnya, Mas, sapu lidinya ada di sebelah situ. Nanti habis rapi baru kita urus soal bensin motormu."
- **`Ambient_PakKarno_DuringTask_Car`**
  1. `[Speech]` *(PakKarno · [VO])* "Pelan-pelan aja beresin terasnya, Mas, sapu lidinya ada di sebelah situ. Nanti habis rapi baru kita urus soal bensin mobilmu."
- **`Ambient_PakKarno_Known`**
  1. `[Speech]` *(PakKarno · [VO])* "Sini duduk lagi kalau masih gerimis, Mas. Kopi tubruk di teras memang paling pas buat sore dingin begini."
  2. `[Speech]` *(PakKarno · [VO])* "Ingat pesan tadi ya, warga di lembah sana agak curigaan sama orang kota. Jangan asal masuk pekarangan rumah orang sebelum permisi."
- **`Moto_DriveNoEngine`**
  1. `[Thought]` *(Narasi · [VO])* "Mesinnya belum nyala... perlu distarter dulu."
- **`Moto_DriveNoEngine_Car`**
  1. `[Thought]` *(Narasi · [VO])* "Mesin mobilnya belum nyala... putar kontak dulu buat starter."
- **`Moto_HeadlightAtNight`**
  1. `[Thought]` *(Narasi · [VO])* "Gelap banget jalannya... mending nyalain lampu depan dulu pakai tombol L."
- **`Moto_RideInRain`**
  1. `[Thought]` *(Narasi · [VO])* "Hujan turun pas di jalan... pandangan mulai buram, harus pelan-pelan."
- **`Moto_RideInStorm`**
  1. `[Thought]` *(Narasi · [VO])* "Badainya makin kencang! Jalanan licin banget, lebih aman cari tempat berteduh dulu."
- **`Moto_StarterNoFuel`**
  1. `[Thought]` *(Narasi · [VO])* "Bensinnya memang sudah kosong... harus isi dulu."
- **`Moto_StarterNoFuel_Car`**
  1. `[Thought]` *(Narasi · [VO])* "Bensin mobilnya memang sudah kosong... harus diisi dulu."
- **`NPC_MbahNingsih`**
  1. `[Speech]` *(MbahNingsih · [VO])* "Hujan-hujan begini kok nekat lewat jalan hutan, Nak? Berteduh dulu, kopi masih hangat."
  2. `[Speech]` *(PakKarno · [VO])* "Iya, Mas. Sini ikut berteduh di teras, motor Mas mogok tepat di depan warung ya?"
  3. `[Speech]` *(Raka · [VO])* "Iya, Pak, Mbah... motor saya kehabisan bensin tepat di depan warung. Desa Jagad Liya masih jauh dari sini?"
  4. `[Speech]` *(PakKarno [REVEALS:PakKarno] · [VO])* "Sudah dekat kok, tinggal lewat terowongan barat. Kenalkan, saya Karno, warga dusun seberang yang mampir ngopi."
  5. `[Speech]` *(MbahNingsih [REVEALS:MbahNingsih] · [VO])* "Panggil saja Mbah Ningsih, Nak. Soal bensin nanti kita pikirkan. Ini teras lagi penuh daun basah kena angin, bantu Mbah sapukan dulu sama rapikan kayu bakar di samping ya."
  6. `[Speech]` *(PakKarno · [VO])* "Bantu sebentar ya, Mas, mumpung gerimisnya belum tambah deras. Nanti habis beres saya kasih tahu soal titipan bensin mandor kebun."
- **`NPC_MbahNingsih_AfterTask`**
  1. `[Speech]` *(Raka · [VO])* "Sudah beres semua, Mbah, Pak. Oh iya, pas nyapu di bawah bangku tadi saya nemu kliping koran lama tahun 1978 tentang bendungan Desa Jagad Liya."
  2. `[Speech]` *(MbahNingsih [REVEALS:MbahNingsih] · [VO])* "Kamu nemu koran itu ya, Nak... Dengar pesan Mbah baik-baik. Kalau sudah lewat terowongan barat dan malam turun, jangan sekali-kali ke arah beringin utara."
  3. `[Speech]` *(MbahNingsih · [VO])* "Kalau warga di sana mendadak hilang dari jalanan, cepat kunci pintu dan tunggu sampai pagi. Nih, simpan perban ini buat jaga-jaga di jalan."
  4. `[Speech]` *(PakKarno [REVEALS:PakKarno] · [VO])* "Sekarang soal motormu, Mas. Tadi mandor kebun lewat arah seberang jalan. Coba cek gubuk tua di depan sana, biasanya dia nitip jerigen bensin cadangan di dalam."
  5. `[Thought]` *(Narasi · [VO])* "Dua orang itu sama-sama mewanti-wanti soal desa di balik terowongan... ada apa sebenarnya di Desa Jagad Liya?"
- **`NPC_MbahNingsih_AfterTask_Car`**
  1. `[Speech]` *(Raka · [VO])* "Sudah beres semua, Mbah, Pak. Oh iya, pas nyapu di bawah bangku tadi saya nemu kliping koran lama tahun 1978 tentang bendungan Desa Jagad Liya."
  2. `[Speech]` *(MbahNingsih [REVEALS:MbahNingsih] · [VO])* "Kamu nemu koran itu ya, Nak... Dengar pesan Mbah baik-baik. Kalau sudah lewat terowongan barat dan malam turun, jangan sekali-kali ke arah beringin utara."
  3. `[Speech]` *(MbahNingsih · [VO])* "Kalau warga di sana mendadak hilang dari jalanan, cepat kunci pintu dan tunggu sampai pagi. Nih, simpan perban ini buat jaga-jaga di jalan."
  4. `[Speech]` *(PakKarno [REVEALS:PakKarno] · [VO])* "Sekarang soal mobilmu, Mas. Tadi mandor kebun lewat arah seberang jalan. Coba cek gubuk tua di depan sana, biasanya dia nitip jerigen bensin cadangan di dalam."
  5. `[Thought]` *(Narasi · [VO])* "Dua orang itu sama-sama mewanti-wanti soal desa di balik terowongan... ada apa sebenarnya di Desa Jagad Liya?"
- **`NPC_MbahNingsih_Car`**
  1. `[Speech]` *(MbahNingsih · [VO])* "Hujan-hujan begini kok nekat lewat jalan hutan, Nak? Berteduh dulu, kopi masih hangat."
  2. `[Speech]` *(PakKarno · [VO])* "Iya, Mas. Sini ikut berteduh di teras, mobilnya mogok tepat di depan warung ya?"
  3. `[Speech]` *(Raka · [VO])* "Iya, Pak, Mbah... mobil kami kehabisan bensin tepat di depan warung. Desa Jagad Liya masih jauh dari sini?"
  4. `[Speech]` *(PakKarno [REVEALS:PakKarno] · [VO])* "Sudah dekat kok, tinggal lewat terowongan barat. Kenalkan, saya Karno, warga dusun seberang yang mampir ngopi."
  5. `[Speech]` *(MbahNingsih [REVEALS:MbahNingsih] · [VO])* "Panggil saja Mbah Ningsih, Nak. Soal bensin nanti kita pikirkan. Ini teras lagi penuh daun basah kena angin, bantu Mbah sapukan dulu sama rapikan kayu bakar di samping ya."
  6. `[Speech]` *(PakKarno · [VO])* "Bantu sebentar ya, Mas, mumpung gerimisnya belum tambah deras. Nanti habis beres saya kasih tahu soal titipan bensin mandor kebun."
- **`NPC_MbahNingsih_DuringTask`**
  1. `[Speech]` *(MbahNingsih [REVEALS:MbahNingsih] · [VO])* "Sapu lidinya ada di teras warung, Nak. Sapukan daun basahnya dulu sama rapikan tumpukan kayu bakar di samping ya."
- **`NPC_MbahNingsih_KnownKarno`**
  1. `[Speech]` *(MbahNingsih · [VO])* "Hujan-hujan begini kok nekat lewat jalan hutan, Nak? Tadi sudah ngobrol sama Pak Karno ya? Berteduh dulu, kopi masih hangat."
  2. `[Speech]` *(Raka · [VO])* "Sudah, Mbah. Kata Pak Karno mungkin di sini ada info bensin cadangan, soalnya motor saya kehabisan bensin tepat di depan warung."
  3. `[Speech]` *(MbahNingsih [REVEALS:MbahNingsih] · [VO])* "Panggil saja Mbah Ningsih, Nak. Sebentar ya, teras lagi kotor penuh daun basah kena angin. Bantu Mbah ambil sapu lidi buat nyapu teras sama rapikan kayu bakar di samping dulu, nanti baru kita urus bensinnya."
  4. `[Speech]` *(PakKarno · [VO])* "Bantu sebentar ya, Mas, biar terasnya nggak licin kena gerimis."
- **`NPC_MbahNingsih_KnownKarno_Car`**
  1. `[Speech]` *(MbahNingsih · [VO])* "Hujan-hujan begini kok nekat lewat jalan hutan, Nak? Tadi sudah ngobrol sama Pak Karno ya? Berteduh dulu, kopi masih hangat."
  2. `[Speech]` *(Raka · [VO])* "Sudah, Mbah. Kata Pak Karno mungkin di sini ada info bensin cadangan, soalnya mobil kami kehabisan bensin tepat di depan warung."
  3. `[Speech]` *(MbahNingsih [REVEALS:MbahNingsih] · [VO])* "Panggil saja Mbah Ningsih, Nak. Sebentar ya, teras lagi kotor penuh daun basah kena angin. Bantu Mbah ambil sapu lidi buat nyapu teras sama rapikan kayu bakar di samping dulu, nanti baru kita urus bensinnya."
  4. `[Speech]` *(PakKarno · [VO])* "Bantu sebentar ya, Mas, biar terasnya nggak licin kena gerimis."
- **`NPC_MbahNingsih_Repeat`**
  1. `[Speech]` *(MbahNingsih [REVEALS:MbahNingsih] · [VO])* "Coba cek gubuk tua di jalur hutan seberang sana, Nak. Kadang mandor jalan nitip jerigen bensin cadangan di sana."
  2. `[Speech]` *(PakKarno [REVEALS:PakKarno] · [VO])* "Begitu tangki motormu terisi nanti, jangan berlama-lama di jalan ya, Mas. Sebentar lagi kabutnya turun tebal."
- **`NPC_MbahNingsih_Repeat_Car`**
  1. `[Speech]` *(MbahNingsih [REVEALS:MbahNingsih] · [VO])* "Coba cek gubuk tua di jalur hutan seberang sana, Nak. Kadang mandor jalan nitip jerigen bensin cadangan di sana."
  2. `[Speech]` *(PakKarno [REVEALS:PakKarno] · [VO])* "Begitu tangki mobilmu terisi nanti, jangan berlama-lama di jalan ya, Mas. Sebentar lagi kabutnya turun tebal."
- **`NPC_PakWarsito_Repeat`**
  1. `[Speech]` *(PakWarsito [REVEALS:PakWarsito] · [VO])* "Bensinnya ada di dalam gubuk jalan sebelah timur sana, Mas. Ingat pesan saya, jangan berhenti di tengah terowongan."
- **`Prolog_EngineStarted`**
  1. `[Thought]` *(Narasi · [VO])* "Akhirnya nyala juga... cepat masuk ke terowongan sebelum kabutnya makin tebal."
- **`Prolog_EngineStarted_Car`**
  1. `[Thought]` *(Narasi · [VO])* "Akhirnya mesin mobilnya nyala juga... ayo cepat masuk terowongan sebelum kabutnya makin tebal."
- **`Prolog_MandorWarsito_Intro`**
  1. `[Speech]` *(PakWarsito · [VO])* "Walah, ngawur kamu, Mas! Saya ini orang, bukan setan! Saya malah ikut kaget, saya kira babi hutan atau maling..."
  2. `[Speech]` *(PakWarsito · [VO])* "Tadi saya cuma turun ke semak sebentar buat buang air kecil, balik-balik kok sudah ada orang di atas pos."
  3. `[Speech]` *(PakWarsito · [VO])* "Mana lampu pos ini memang suka mati-nyala sendiri lagi... kabelnya sudah tua, memang sudah waktunya diganti."
  4. `[Speech]` *(Raka · [VO])* "Maaf, Pak... beneran saya kira kenapa-kenapa, pas lampunya mati langsung petir kenceng. Saya Raka, motor saya mogok kehabisan bensin di depan warung Mbah Ningsih."
  5. `[Speech]` *(Raka · [VO])* "Kata Pak Karno ada bensin cadangan di gubuk jalan, dan di pintunya ada catatan kalau kuncinya di pos ini."
  6. `[Speech]` *(PakWarsito [REVEALS:PakWarsito] · [VO])* "Oh, disuruh Mbah Ningsih sama Karno? Saya Warsito, penjaga pos jalur hutan sini. Pakai saja kuncinya, Mas."
  7. `[Speech]` *(PakWarsito · [VO])* "Di dalam gubuk masih ada satu jerigen penuh buat cadangan genset. Ngomong-ngomong, gerimis begini Mas mau ke mana?"
  8. `[Speech]` *(Raka · [VO])* "Saya mau ke Desa Jagad Liya, Pak. Saya wartawan, mau cari tahu soal kabar anak kecil yang hilang di sana."
  9. `[Speech]` *(PakWarsito · [VO])* "Desa Jagad Liya? Kalau begitu Mas harus ekstra hati-hati. Suasana jalur sana aneh sejak tiga hari terakhir."
  10. `[Speech]` *(PakWarsito · [VO])* "Dua hari lalu ada warga dari sana lewat buru-buru pakai mobil, disapa nggak mau berhenti. Lampu terowongan barat juga sering padam sendiri."
  11. `[Speech]` *(PakWarsito · [VO])* "Teman-teman jaga pos yang lain sampai nggak ada yang berani ambil shift malam lewat maghrib. Semalam... dari mulut terowongan terdengar kayak suara gamelan pelan."
  12. `[Speech]` *(PakWarsito · [VO])* "Ambil saja bensinnya di gubuk, Mas. Cuma pesan saya... kalau nanti sudah masuk terowongan, jangan sekali-kali berhenti di tengah."
  13. `[Thought]` *(Narasi · [VO])* "Mbah Ningsih, Pak Karno, sekarang Pak Warsito... semuanya memperingatkan hal yang sama tentang Desa Jagad Liya."
- **`Prolog_MandorWarsito_Intro_Car`**
  1. `[Speech]` *(PakWarsito · [VO])* "Walah, ngawur kamu, Mas! Saya ini orang, bukan setan! Saya malah ikut kaget, saya kira babi hutan atau maling..."
  2. `[Speech]` *(PakWarsito · [VO])* "Tadi saya cuma turun ke semak sebentar buat buang air kecil, balik-balik kok sudah ada orang di atas pos."
  3. `[Speech]` *(PakWarsito · [VO])* "Mana lampu pos ini memang suka mati-nyala sendiri lagi... kabelnya sudah tua, memang sudah waktunya diganti."
  4. `[Speech]` *(Raka · [VO])* "Maaf, Pak... beneran kami kira kenapa-kenapa, pas lampunya mati langsung petir kenceng. Saya Raka, mobil kami mogok kehabisan bensin di depan warung Mbah Ningsih."
  5. `[Speech]` *(Raka · [VO])* "Kata Pak Karno ada bensin cadangan di gubuk jalan, dan di pintunya ada catatan kalau kuncinya di pos ini."
  6. `[Speech]` *(PakWarsito [REVEALS:PakWarsito] · [VO])* "Oh, disuruh Mbah Ningsih sama Karno? Saya Warsito, penjaga pos jalur hutan sini. Pakai saja kuncinya, Mas."
  7. `[Speech]` *(PakWarsito · [VO])* "Di dalam gubuk masih ada satu jerigen penuh buat cadangan genset. Ngomong-ngomong, gerimis begini Mas mau ke mana?"
  8. `[Speech]` *(Raka · [VO])* "Saya mau ke Desa Jagad Liya, Pak. Saya wartawan, mau cari tahu soal kabar anak kecil yang hilang di sana."
  9. `[Speech]` *(PakWarsito · [VO])* "Desa Jagad Liya? Kalau begitu Mas harus ekstra hati-hati. Suasana jalur sana aneh sejak tiga hari terakhir."
  10. `[Speech]` *(PakWarsito · [VO])* "Dua hari lalu ada warga dari sana lewat buru-buru pakai mobil, disapa nggak mau berhenti. Lampu terowongan barat juga sering padam sendiri."
  11. `[Speech]` *(PakWarsito · [VO])* "Teman-teman jaga pos yang lain sampai nggak ada yang berani ambil shift malam lewat maghrib. Semalam... dari mulut terowongan terdengar kayak suara gamelan pelan."
  12. `[Speech]` *(PakWarsito · [VO])* "Ambil saja bensinnya di gubuk, Mas. Cuma pesan saya... kalau nanti sudah masuk terowongan, jangan sekali-kali berhenti di tengah."
  13. `[Thought]` *(Narasi · [VO])* "Mbah Ningsih, Pak Karno, sekarang Pak Warsito... semuanya memperingatkan hal yang sama tentang Desa Jagad Liya."
- **`Prolog_MbahNingsih_Intro`**
  1. `[Speech]` *(MbahNingsih · [text])* "Hujan begini kok nekat lewat hutan, Nak? Masuk dulu, kopi masih hangat."
  2. `[Speech]` *(Raka · [text])* "Terima kasih, Mbah. Motor saya kehabisan bensin di depan warung. Desa Jagad Liya masih jauh?"
  3. `[Speech]` *(MbahNingsih [REVEALS:MbahNingsih] · [text])* "Desa Jagad Liya? Saya Mbah Ningsih, yang jaga warung di pinggir hutan ini."
  4. `[Speech]` *(MbahNingsih · [text])* "Kalau sudah lewat terowongan barat dan malam turun... jangan sekali-kali ke arah beringin utara."
  5. `[Speech]` *(MbahNingsih · [text])* "Kalau warga mendadak hilang dari jalanan, kunci pintu dan tunggu pagi."
  6. `[Thought]` *(Narasi · [text])* "Nada suaranya langsung berubah begitu aku sebut nama desa itu..."
- **`Prolog_MbahNingsih_Intro_Car`**
  1. `[Speech]` *(MbahNingsih · [text])* "Hujan begini kok nekat lewat hutan, Nak? Masuk dulu, kopi masih hangat."
  2. `[Speech]` *(Raka · [text])* "Terima kasih, Mbah. Mobil kami kehabisan bensin di depan warung. Desa Jagad Liya masih jauh?"
  3. `[Speech]` *(MbahNingsih [REVEALS:MbahNingsih] · [text])* "Desa Jagad Liya? Saya Mbah Ningsih, yang jaga warung di pinggir hutan ini."
  4. `[Speech]` *(MbahNingsih · [text])* "Kalau sudah lewat terowongan barat dan malam turun... jangan sekali-kali ke arah beringin utara."
  5. `[Speech]` *(MbahNingsih · [text])* "Kalau warga mendadak hilang dari jalanan, kunci pintu dan tunggu pagi."
  6. `[Thought]` *(Narasi · [text])* "Nada suaranya langsung berubah begitu aku sebut nama desa itu..."
- **`Prolog_MotorKedip`**
  1. `[Thought]` *(Narasi · [VO])* "Hujannya makin deras... lampu motorku juga mulai kedip-kedip."
  2. `[Thought]` *(Narasi · [VO])* "Di depan ada cahaya warung. Lebih baik menepi dulu sebentar."
- **`Prolog_MotorKedip_Car`**
  1. `[Thought]` *(Narasi · [VO])* "Hujannya makin deras... lampu mobilku juga mulai kedip-kedip."
  2. `[Thought]` *(Narasi · [VO])* "Di depan ada cahaya warung. Lebih baik menepi dulu sebentar."
- **`Prolog_ReadGubukNote`**
  1. `[Thought]` *(Narasi · [VO])* "Catatan dari Penjaga Pos Warsito... kunci gubuk ditaruh di Pos Pantau ujung barat. Aku cek ke sana dulu."

### 6.2 Act 1B & Act 1C (Act1B_*, Act1C_*, Ambient_*, NPC_KangDarma*, NPC_BuLastri*)

- **`Act1B_Ambient_PakKarno`**
  1. `[Speech]` *(PakKarno [REVEALS:PakKarno] · [VO])* "Lho... sebentar, Mas yang kemarin sore ketemu di warung Mbah Ningsih bukan?"
  2. `[Speech]` *(Raka · [VO])* "Eh, Pak Karno! Iya, Pak. Bapak ternyata di dalam desa juga?"
  3. `[Speech]` *(PakKarno · [VO])* "Saya duluan lewat terowongan kemarin sebelum hujan tambah gede, Mas. Eh malah ikut ketahan longsor di sini."
  4. `[Speech]` *(PakKarno · [VO])* "Syukurlah Mas sampai juga. Cuma ingat omongan saya kemarin ya, kalau udah sore begini jangan mendekat ke pohon beringin besar ujung desa."
- **`Act1B_Ambient_PakKarno_Repeat`**
  1. `[Speech]` *(PakKarno · [VO])* "Ngopi dulu aja di warung Bu Sari sini, Mas. Suasananya lumayan tenang kalau sore begini."
- **`Act1B_DOC01_Complete`**
  1. `[Thought]` *(Raka · [VO])* "Foto pembukanya sudah cukup. Aku balik ke bengkel Mas Darma dulu untuk tanya alamat rumah Bu Lastri."
- **`Act1B_Darma_AfterDOC01`**
  1. `[Speech]` *(Raka · [VO])* "Fotonya sudah dapat semua, Mas Darma. Kalau rumah Bu Lastri tadi di sebelah mana ya?"
  2. `[Speech]` *(KangDarma · [VO])* "Di depan bengkel ada jalan kan, Mas? Tinggal lurus aja sampai ujung, itu rumah Bu Lastri, RT 02 nomor 05."
  3. `[Speech]` *(KangDarma · [VO])* "Ketuk aja pelan-pelan pintunya ya, Mas Raka. Beliau masih syok berat, jarang mau bukain pintu buat orang baru."
- **`Act1B_Darma_DuringDOC01`**
  1. `[Speech]` *(KangDarma · [VO])* "Mumpung cahayanya masih terang, Mas Raka. Gerbang sama terowongan barat lurus dari bengkel sini, warga biasanya ngumpul di dekat warung Bu Sari."
- **`Act1B_Darma_GoBuLastri_Repeat`**
  1. `[Speech]` *(KangDarma · [VO])* "Di depan bengkel tinggal lurus aja sampai ujung, itu rumah Bu Lastri, RT 02 nomor 05. Ketuk aja pelan-pelan."
- **`Act1B_Escort_Walk_1`**
  1. `[Speech]` *(KangDarma · [VO])* "Pelan-pelan keluarnya, Mas, halaman depan masih becek habis hujan."
  2. `[Speech]` *(Raka · [VO])* "Siap, Mas Darma. Panggil Raka aja."
- **`Act1B_Escort_Walk_2`**
  1. `[Speech]` *(Raka · [VO])* "Selain terowongan barat, apa tidak ada jalan keluar lain?"
  2. `[Speech]` *(KangDarma · [VO])* "Nggak ada, Mas Raka. Di ujung musholla sungai deras, di belakang sekolah hutannya rapat."
- **`Act1B_NorthBorder_Warning`**
  1. `[Thought]` *(Raka · [VO])* "Pohon beringin besar di ujung desa itu... Mas Darma sama Mbah Ningsih udah wanti-wanti jangan lewat batas sana. Mending balik ke arah pendopo dulu."
- **`Act1B_Photo_BalaiDesa`**
  1. `[Thought]` *(Narasi · [VO])* "Balai Desa Jagad Liya. Warganya santai ngobrol di depan, nggak ada tanda-tanda kampung ini lagi geger."
- **`Act1B_Photo_Gerbang`**
  1. `[Thought]` *(Raka · [VO])* "Gerbang Desa Jagad Liya... kalau dilihat sore begini, tenang sekali. Beda jauh sama peringatan orang-orang di jalan kemarin."
- **`Act1B_Photo_Longsor`**
  1. `[Thought]` *(Raka · [VO])* "Masuk. Tebing terowongan barat benar-benar ketutup total, nggak mungkin keluar lewat sini sebelum dibersihkan."
- **`Act1B_Photo_Pendopo`**
  1. `[Thought]` *(Narasi · [VO])* "Anak-anak masih main kejar-kejaran di depan pendopo... sore di sini kelihatannya benar-benar normal."
- **`Act1B_Photo_PusatDesa`**
  1. `[Thought]` *(Raka · [VO])* "Warganya kelihatan santai ngobrol sore begini, padahal baru saja ada anak kampung yang hilang... aneh juga."
- **`Act1B_Pre_BuSari`**
  1. `[Speech]` *(BuSari [REVEALS:BuSari] · [VO])* "Monggo, Mas, mampir dulu ke Warung Bu Sari. Kopi sama teh hangatnya masih ngebul nih."
  2. `[Speech]` *(Raka · [VO])* "Makasih banyak, Bu, tapi belum dulu. Saya masih buru-buru mau lihat-lihat sekitar desa mumpung belum gelap."
  3. `[Speech]` *(BuSari · [VO])* "Oh ya udah, Mas, nggak apa-apa. Kalau nanti ada perlu atau mau tanya-tanya soal desa, mampir aja lagi ya."
- **`Act1B_Pre_BuSari_Repeat`**
  1. `[Speech]` *(BuSari · [VO])* "Kalau nanti udah beres urusannya, mampir aja, Mas. Warung masih buka sampai sore."
- **`Act1B_Pre_PakSlamet`**
  1. `[Speech]` *(PenjagaRonda [REVEALS:PenjagaRonda] · [VO])* "Sore, Mas. Maaf, kayaknya baru kelihatan di kampung sini ya? Saya Slamet, yang biasa jaga pos ronda sini."
  2. `[Speech]` *(Raka · [VO])* "Sore, Pak Slamet. Iya, saya Raka, baru masuk kemarin sore. Cuma jalan-jalan sebentar lihat desa."
  3. `[Speech]` *(PenjagaRonda · [VO])* "Oh, hati-hati ya, Mas, jalanan masih licin habis hujan. Jangan keasyikan di luar lewat maghrib, kabutnya cepat turun."
- **`Act1B_Pre_PakSlamet_Repeat`**
  1. `[Speech]` *(PenjagaRonda · [VO])* "Santai aja, Mas Raka. Kalau lewat depan pos nanti tinggal sapa aja."
- **`Act1C_BuLastri_AfterRoom`**
  1. `[Speech]` *(BuLastri · [VO])* "Makasih banyak ya, Mas Raka... titip dijaga baik-baik. Saya duduk di sini dulu."
- **`Act1C_BuLastri_DoorArrival`**
  1. `[Speech]` *(BuLastri · [VO])* "Ini kamarnya, Mas... saya nggak kuat masuk lagi. Buku gambar sama fotonya ada di atas meja belajar."
- **`Act1C_BuLastri_DuringRoom`**
  1. `[Speech]` *(BuLastri · [VO])* "Mas masuk aja dulu. Buku gambar, foto keluarga, sama gambar yang ditempel di dinding atas meja itu."
- **`Act1C_Darma_SQ04_Done`**
  1. `[Speech]` *(KangDarma · [VO])* "Nah, akhirnya terang lagi bengkelnya. Makasih banyak lho, Mas Raka."
  2. `[Speech]` *(KangDarma · [VO])* "Langitnya udah mulai turun gelap nih. Nih, bawa senter sama HT cadangan saya dulu, puter aja ke saluran tiga."
  3. `[Speech]` *(KangDarma · [VO])* "Di lembah sini belum ada telepon, Mas. Kalau ada apa-apa di jalan, panggil saya di saluran tiga. Ini perban juga buat jaga-jaga."
  4. `[Speech]` *(Raka · [VO])* "Makasih banyak, Mas Darma. Sangat kepakai kalau nanti makin gelap."
  5. `[Speech]` *(KangDarma · [VO])* "Kalau Mas Raka masih mau cari tahu lebih jauh soal Laras, coba aja tanya-tanya ke warung Bu Sari."
  6. `[Speech]` *(Raka · [VO])* "Di warung Bu Sari? Kira-kira beliau sempat lihat sesuatu?"
  7. `[Speech]` *(KangDarma · [VO])* "Sebelum sekolah ditutup, anak-anak biasa pulang lewat depan situ, Mas. Warungnya juga paling ramai kalau sore."
  8. `[Speech]` *(KangDarma · [VO])* "Siapa tahu Bu Sari sempat lihat siapa aja yang lewat waktu Laras hilang."
- **`Act1C_Darma_SQ04_During`**
  1. `[Speech]` *(KangDarma · [VO])* "Ambil di rumah kayu persis sebelah bengkel ini, Mas Raka, alamatnya RT 02 nomor 02. Cari kunci inggris sama dua sekring cadangan di dalam ya."
- **`Act1C_Darma_SQ04_Intro`**
  1. `[Speech]` *(KangDarma · [VO])* "Oh, udah balik dari rumah Bu Lastri, Mas Raka? Gimana keadaan beliau?"
  2. `[Speech]` *(Raka · [VO])* "Masih syok berat, Mas. Katanya Laras takut air, nggak mungkin hanyut sendiri. Di kamarnya ada gambar sosok di atas atap..."
  3. `[Speech]` *(KangDarma · [VO])* "Pelan-pelan aja bahas itu di luar, Mas. Nanti malah tambah repot kalau ada yang dengar."
  4. `[Speech]` *(KangDarma · [VO])* "Mumpung masih agak terang, boleh minta tolong sekalian? Lampu bengkel ini remang banget gara-gara sekring putus."
  5. `[Speech]` *(KangDarma · [VO])* "Bisa tolong ambilin kunci inggris sama dua sekring cadangan saya di rumah kayu persis sebelah bengkel ini? Alamatnya RT 02 nomor 02, yang punya lagi ke ladang."
  6. `[Speech]` *(Raka · [VO])* "Baik, Mas. Saya ambil di rumah kayu RT 02 nomor 02 yang persis sebelah bengkel ini ya. Pintunya nggak dikunci?"
  7. `[Speech]` *(KangDarma · [VO])* "Tidak dikunci, Mas. Pemiliknya juga minta palang pintu dapurnya dilepas. Kalau sempat, tolong dilepas dari dalam, ya."
  8. `[Speech]` *(KangDarma · [VO])* "Biar enak potong jalan ke arah sekolah sama jalan utama. Nanti kalau lampunya sudah nyala saya kasih perban cadangan."
- **`Act1C_Inspect_FotoLaras`**
  1. `[Thought]` *(Narasi · [VO])* "Laras sama orang tuanya, masih kelihatan ceria. Aku simpan baik-baik foto ini seperti pesan Bu Lastri."
- **`Act1C_Inspect_Note02`**
  1. `[Thought]` *(Narasi · [VO])* "Tulisan tangan Laras... katanya rumah aslinya di balik kabut. Siapa 'masnya di bawah beringin'?"
- **`Act1C_KamarLaras_Complete`**
  1. `[Thought]` *(Narasi · [VO])* "Buku gambar, foto, sama sketsa dindingnya sudah kudapat semua. Aku pamit dulu ke Bu Lastri di ruang tamu."
- **`Act1C_Lastri_FromInside`**
  1. `[Speech]` *(BuLastri · [VO])* "...Iya, sebentar..."
- **`Act1C_Photo_SketsaLaras`**
  1. `[Thought]` *(Narasi · [VO])* "Masuk. Di atas setiap atap rumah, dia selalu gambar sosok tinggi berkain gelap... bukan coretan main-main biasa."
- **`Act1C_Raka_LeaveB01`**
  1. `[Thought]` *(Narasi · [VO])* "Aku balik ke bengkel dulu, mau ngobrol sama Mas Darma soal temuan di kamar Laras."
- **`Act1C_SQ04_BrokenEarly`**
  1. `[Thought]` *(Narasi · [VO])* "Kotak sekringnya putus. Nanti kutanya Mas Darma dulu soal kunci inggris dan sekring cadangannya."
- **`Act1C_SQ04_FuseboxFixed`**
  1. `[Thought]` *(Narasi · [VO])* "Dua sekring sudah masuk rapat... lampu bengkelnya langsung nyala lagi."
- **`Act1C_SQ04_HoldWrench`**
  1. `[Thought]` *(Raka · [VO])* "Harus pakai kunci inggris buat buka baut kotak sekring ini."
- **`Act1C_SQ04_NeedParts`**
  1. `[Thought]` *(Narasi · [VO])* "Kotak sekringnya butuh kunci inggris sama dua sekring keramik dulu. Kata Mas Darma ada di rumah kayu samping bengkel."
- **`Act1C_SQ04_UnbarredB12`**
  1. `[Thought]` *(Narasi · [VO])* "Palang kayunya udah lepas. Jalan tembus ke gang belakang terbuka."
- **`Ambient_Anak_Bima`**
  1. `[Speech]` *(Bima · [VO])* "Hosh... hosh... Mas dari mana? Kok bawa kamera gitu di tas?"
  2. `[Speech]` *(Raka · [VO])* "Dari kota, Dek, lagi jalan-jalan lihat kampung aja. Hati-hati larinya ya, tanahnya masih agak licin."
  3. `[Speech]` *(Bima · [VO])* "Nggak apa-apa, Mas, aku kan pakai sandal jepit. Tadi Dimas aja yang curang muter balik!"
- **`Ambient_Anak_Bima_Repeat`**
  1. `[Speech]` *(Bima · [VO])* "Aduh, dia larinya cepet banget, Mas! Aku kejar dulu!"
- **`Ambient_Anak_Dimas`**
  1. `[Speech]` *(Dimas · [VO])* "Eh...? Mas siapa? Bukan orang kampung sini ya?"
  2. `[Speech]` *(Raka · [VO])* "Bukan, Dek, baru mampir dari kota. Lagi main apa nih, kok lari-larian terus?"
  3. `[Speech]` *(Dimas · [VO])* "Main kejar-kejaran, Mas! Eh, jangan curang dong, aku kan lagi berhenti ngomong!"
- **`Ambient_Anak_Dimas_Repeat`**
  1. `[Speech]` *(Dimas · [VO])* "Minggir dulu, Mas, nanti ketangkap!"
- **`Ambient_Anak_Siti`**
  1. `[Speech]` *(Siti · [VO])* "Eh... sore, Mas. Lagi nyari siapa di pendopo?"
  2. `[Speech]` *(Raka · [VO])* "Nggak nyari siapa-siapa kok, Dek, cuma jalan santai. Kamu nggak ikut main sama mereka?"
  3. `[Speech]` *(Siti · [VO])* "Capek, Mas... mereka larinya nggak berhenti-berhenti. Nanti paling yang kalah disuruh beli es di warung."
- **`Ambient_Anak_Siti_Repeat`**
  1. `[Speech]` *(Siti · [VO])* "Tunggu napas dulu, Mas, abis ini aku ikut ngejar mereka lagi."
- **`Ambient_BuNarti`**
  1. `[Speech]` *(BuNarti · [VO])* "Eh, sore, Mas... baru kelihatan ya? Lagi mampir ke tempat saudara di sini?"
  2. `[Speech]` *(Raka · [VO])* "Sore, Bu. Bukan, cuma lagi mampir aja. Lumayan ramai juga ya sore begini, anak-anak masih pada main."
  3. `[Speech]` *(BuNarti [REVEALS:BuNarti] · [VO])* "Iya, mumpung hujan reda dan udaranya adem. Saya Narti, Mas. Dari tadi anak-anak nggak berhenti kejar-kejaran di depan pendopo."
- **`Ambient_BuNarti_Repeat`**
  1. `[Speech]` *(BuNarti · [VO])* "Udah sempat mampir ke warung Bu Sari, Mas? Pisang gorengnya enak kalau masih hangat."
- **`Ambient_BuWati`**
  1. `[Speech]` *(BuWati · [VO])* "Permisi, Mas... maaf agak buru-buru, mau cepet pulang ngangkat jemuran sebelum angin sore turun."
  2. `[Speech]` *(Raka · [VO])* "Oh silakan, Bu, nggak apa-apa."
  3. `[Speech]` *(BuWati [REVEALS:BuWati] · [VO])* "Saya Wati, Mas, rumah di ujung gang utara. Duluan ya."
- **`Ambient_BuWati_Repeat`**
  1. `[Speech]` *(BuWati · [VO])* "Duluan ya, Mas, jemuran di belakang belum diangkat semua."
- **`Ambient_KangYanto`**
  1. `[Speech]` *(KangYanto · [VO])* "Eh, sore, Mas. Baru lihat wajahnya di gang ini... main ke tempat saudara?"
  2. `[Speech]` *(Raka · [VO])* "Sore, Mas. Bukan, saya Raka, baru mampir kemarin sore. Mas lagi sibuk apa nih?"
  3. `[Speech]` *(KangYanto [REVEALS:KangYanto] · [VO])* "Oh, salam kenal, Mas Raka. Saya Yanto, biasa bantu urus saluran air. Ini lagi ngecek selokan habis hujan semalam."
  4. `[Speech]` *(Raka · [VO])* "Pantas masih agak menggenang ya. Kalau jalan ke sawah selatan sebelah sana masih bisa dilewati?"
  5. `[Speech]` *(KangYanto · [VO])* "Wah, jangan dulu, Mas Raka. Pagarnya masih ditutup, pematangnya licin banget habis hujan. Tunggu agak kering besok aja."
- **`Ambient_KangYanto_Repeat`**
  1. `[Speech]` *(KangYanto · [VO])* "Selokannya udah lumayan surut, Mas. Tapi arah sawah selatan masih becek banget."
- **`Ambient_MasBagus`**
  1. `[Speech]` *(MasBagus · [VO])* "Permisi, Mas... orang baru di sini ya? Saya jarang lihat muka Mas."
  2. `[Speech]` *(Raka · [VO])* "Iya, Mas, saya Raka, baru masuk kemarin sore. Mas sendiri warga sini?"
  3. `[Speech]` *(MasBagus [REVEALS:MasBagus] · [VO])* "Bukan, saya Bagus, sopir narik kayu dari kecamatan. Harusnya pagi tadi udah balik keluar, eh terowongan barat malah ketutup longsor."
  4. `[Speech]` *(Raka · [VO])* "Sama dong, Mas... kendaraan saya juga nggak bisa keluar lewat sana."
  5. `[Speech]` *(MasBagus · [VO])* "Makin sore makin nggak enak rasa kampung ini, Mas. Tadi saya sempat nanya soal bangunan SD yang dipaku papan itu, eh warga langsung buang muka."
- **`Ambient_MasBagus_Repeat`**
  1. `[Speech]` *(MasBagus · [VO])* "Semoga besok pagi longsorannya beneran dibersihin dah, Mas. Saya nggak betah nginep lama-lama di sini."
- **`Ambient_MbahKarto`**
  1. `[Speech]` *(MbahKarto · [VO])* "Monggo, Nak... baru lihat wajahnya. Datang dari kota ya?"
  2. `[Speech]` *(Raka · [VO])* "Iya, Mbah. Suasananya tenang banget ya di sekitar musholla sini."
  3. `[Speech]` *(MbahKarto [REVEALS:MbahKarto] · [VO])* "Alhamdulillah, Nak. Panggil saja Mbah Karto. Habis hujan begini, halaman musholla jadi sejuk sekali buat duduk-duduk."
- **`Ambient_MbahKarto_Repeat`**
  1. `[Speech]` *(MbahKarto · [VO])* "Monggo duduk dulu kalau capek jalan, Nak. Anginnya lagi enak sore ini."
- **`Ambient_MbokTini`**
  1. `[Speech]` *(MbokTini · [VO])* "Mari, Mas... mumpung hujannya udah reda. Baru datang dari luar ya?"
  2. `[Speech]` *(Raka · [VO])* "Iya, Bu, saya Raka. Lagi jalan-jalan lihat suasana desa aja mumpung masih sore."
  3. `[Speech]` *(MbokTini [REVEALS:MbokTini] · [VO])* "Saya Mbok Tini dari RT sebelah, Mas. Ini lagi buru-buru belanja dulu sebelum warung tutup sama pintu rumah dikunci semua."
  4. `[Speech]` *(MbokTini · [VO])* "Suasana kampung lagi kurang enak beberapa hari ini... kasihan Bu Lastri di rumah ujung jalan sana, sampai sekarang belum tenang."
- **`Ambient_MbokTini_Repeat`**
  1. `[Speech]` *(MbokTini · [VO])* "Permisi ya, Mas, saya buru-buru mau masak dulu sebelum pintu rumah dikunci semua."
- **`Ambient_PakGito`**
  1. `[Speech]` *(PakGito · [VO])* "Sore, Mas... baru kelihatan di kampung sini. Lagi mampir tempat saudara?"
  2. `[Speech]` *(Raka · [VO])* "Sore, Pak. Saya Raka, baru mampir dari kota. Bapak habis dari sawah?"
  3. `[Speech]` *(PakGito [REVEALS:PakGito] · [VO])* "Iya, saya Gito, baru balik dari petak sawah bawah. Syukur tahun ini padinya penuh lagi, padahal desa sebelah kena wereng."
  4. `[Speech]` *(PakGito · [VO])* "Hujan semalam deras sekali, untung petak bawah tidak kebanjiran."
- **`Ambient_PakGito_Repeat`**
  1. `[Speech]` *(PakGito · [VO])* "Numpang duduk bentar dulu, Mas, lumayan pegal habis dari sawah."
- **`Ambient_PakHendra`**
  1. `[Speech]` *(PakHendra · [VO])* "Sore, Mas. Ada perlu ke balai desa atau mau ketemu Pak Lurah?"
  2. `[Speech]` *(Raka · [VO])* "Belum, Pak, cuma lagi jalan keliling kampung aja mumpung masih terang."
  3. `[Speech]` *(PakHendra [REVEALS:PakHendra] · [VO])* "Oh silakan, Mas. Kalau nanti ada urusan surat, cari aja saya, Hendra. Biasanya masih di balai sampai sore."
- **`Ambient_PakHendra_Repeat`**
  1. `[Speech]` *(PakHendra · [VO])* "Balai desa buka sampai sore, Mas. Kalau butuh apa-apa, bilang aja."
- **`NPC_BuLastri`**
  1. `[Speech]` *(BuLastri · [VO])* "Maaf lama, Mas. Kalau dari balai desa, saya sudah bilang nggak usah ke sini lagi."
  2. `[Speech]` *(Raka · [VO])* "Permisi, Bu. Saya Raka, bukan dari balai desa. Mas Darma tadi bilang saya boleh mampir pelan-pelan."
  3. `[Speech]` *(Raka · [VO])* "Saya wartawan dari kota. Maaf mengganggu sore-sore, Bu. Saya hanya mau mendengar sedikit soal putri Ibu."
  4. `[Speech]` *(BuLastri [REVEALS:BuLastri] · [VO])* "Oh, Mas ini tamu yang kata warga dirawat Darma semalam ya? Saya Lastri. Anak saya... namanya Laras, kelas dua SD."
  5. `[Speech]` *(BuLastri · [VO])* "Orang balai desa bilang Laras hanyut di bendungan. Tapi dia takut air, Mas... ke pinggir kali saja nggak berani."
  6. `[Speech]` *(Raka · [VO])* "Iya, Bu. Saya tidak akan langsung percaya laporan itu. Belakangan ini Laras sering main ke mana?"
  7. `[Speech]` *(BuLastri · [VO])* "Paling sekolah sama rumah. Belakangan dia diam-diam menggambar bayangan di balik pohon beringin besar ujung desa..."
  8. `[Speech]` *(BuLastri · [VO])* "Kalau Mas nanti menemukan barang kesayangan Laras di luar sana, tolong dijaga ya... saya simpan buat dia pulang."
  9. `[Speech]` *(BuLastri · [VO])* "Mari masuk dulu, Mas... saya antar sampai depan kamarnya."
- **`NPC_KangDarma`**
  1. `[Speech]` *(KangDarma [REVEALS:KangDarma] · [VO])* "Tuh, Mas Raka, aman di depan bengkel. Businya udah saya lepas tadi pagi biar kering, tinggal karburatornya belum kebongkar."
  2. `[Speech]` *(KangDarma · [VO])* "Besok pagi baru sempat saya beresin tuntas. Sekring lampu bengkel juga lagi putus, jadi sore ini dalemnya agak remang."
  3. `[Speech]` *(Raka · [VO])* "Nggak masalah, Mas Darma. Saya udah kebantu banget kendaraan saya diamanin ke sini."
  4. `[Speech]` *(Raka · [VO])* "Oh iya, Mas. Tadi di rumah Mas sempet wanti-wanti jangan sebut soal anaknya Bu Lastri keras-keras... memangnya kenapa?"
  5. `[Speech]` *(KangDarma · [VO])* "Di kampung sini, urusan orang hilang selalu ditutup rapat, Mas. Nggak ada yang mau bahas."
  6. `[Speech]` *(KangDarma · [VO])* "Kalau nanti Mas ketemu Pak Lurah atau warga lain, jangan langsung kelihatan kayak lagi ngorek berita."
  7. `[Speech]` *(Raka · [VO])* "Paham, Mas. Kebetulan kamera film saya masih aman di tas. Sebelum ke rumah Bu Lastri, saya keliling ambil beberapa foto desa dulu aja."
  8. `[Speech]` *(Raka · [VO])* "Longsoran terowongan, gerbang depan, sama suasana sore di tengah kampung... biar kelihatan kayak liputan desa biasa."
  9. `[Speech]` *(KangDarma · [VO])* "Nah, itu lebih aman, Mas Raka. Habis ambil foto-fotonya, balik ke bengkel sini sebentar ya, nanti saya tunjukkan arah rumah Bu Lastri."
- **`NPC_KangDarma_Car`**
  1. `[Speech]` *(KangDarma [REVEALS:KangDarma] · [VO])* "Tuh, Mas Raka, aman di depan bengkel. Businya udah saya lepas tadi pagi biar kering, tinggal karburatornya belum kebongkar."
  2. `[Speech]` *(KangDarma · [VO])* "Besok pagi baru sempat saya beresin tuntas. Sekring lampu bengkel juga lagi putus, jadi sore ini dalemnya agak remang."
  3. `[Speech]` *(Raka · [VO])* "Nggak masalah, Mas Darma. Saya udah kebantu banget kendaraan kami diamanin ke sini."
  4. `[Speech]` *(Raka · [VO])* "Oh iya, Mas. Tadi di rumah Mas sempet wanti-wanti jangan sebut soal anaknya Bu Lastri keras-keras... memangnya kenapa?"
  5. `[Speech]` *(KangDarma · [VO])* "Di kampung sini, urusan orang hilang selalu ditutup rapat, Mas. Nggak ada yang mau bahas."
  6. `[Speech]` *(KangDarma · [VO])* "Kalau nanti Mas ketemu Pak Lurah atau warga lain, jangan langsung kelihatan kayak lagi ngorek berita."
  7. `[Speech]` *(Raka · [VO])* "Paham, Mas. Kebetulan kamera film saya masih aman di tas. Sebelum ke rumah Bu Lastri, saya keliling ambil beberapa foto desa dulu aja."
  8. `[Speech]` *(Raka · [VO])* "Longsoran terowongan, gerbang depan, sama suasana sore di tengah kampung... biar kelihatan kayak liputan desa biasa."
  9. `[Speech]` *(KangDarma · [VO])* "Nah, itu lebih aman, Mas Raka. Habis ambil foto-fotonya, balik ke bengkel sini sebentar ya, nanti saya tunjukkan arah rumah Bu Lastri."

### 6.3 Act 1D (Act1D_*, NPC_BuSari*, NPC_PakLurah*)

- **`Act1D_BuSari_Repeat`**
  1. `[Speech]` *(BuSari · [VO])* "Jangan bilang siapa-siapa saya ngomong tadi ya, Mas. Tanya langsung aja ke Mbah Wiro yang tadi Mas anterin kopi."
- **`Act1D_BuSari_SQ02_Done`**
  1. `[Speech]` *(BuSari · [VO])* "Makasih ya, Mas Raka. Sini mendekat sedikit, dengerin pelan-pelan aja."
  2. `[Speech]` *(BuSari · [VO])* "Sore waktu Laras hilang, saya nggak lihat dia jalan ke arah kali atau bendungan sama sekali."
  3. `[Speech]` *(BuSari · [VO])* "Yang lewat depan sini malah orang-orang balai desa, borong minyak tanah sama kemenyan lalu belok ke jalur makam tua."
  4. `[Speech]` *(BuSari · [VO])* "Ini roll filmnya. Pintu belakang warung juga saya buka kalau Mas mau jalan memutar."
  5. `[Speech]` *(BuSari · [VO])* "Kalau mau tanya soal jalur makam itu, coba tanya lebih lengkap ke Mbah Wiro yang tadi Mas anterin kopi. Beliau juru kuncinya."
- **`Act1D_BuSari_SQ02_During`**
  1. `[Speech]` *(BuSari · [VO])* "Antar dulu kopinya ke Pak Slamet di pos ronda depan sama ke rumah Mbah Wiro di RT 03 nomor 03 ya, Mas."
- **`Act1D_BuSari_SQ02_Intro_Known`**
  1. `[Speech]` *(BuSari · [VO])* "Eh, Mas yang tadi mampir lagi. Ada perlu apa sore-sore begini?"
  2. `[Speech]` *(Raka · [VO])* "Iya, Bu. Saya Raka. Kata Mas Darma, sebelum sekolah ditutup anak-anak biasa pulang lewat sini. Waktu Laras hilang, Ibu sempat lihat dia?"
  3. `[Speech]` *(BuSari · [VO])* "Ssst, jangan kencang-kencang di depan warung begini, Mas. Dapur saya juga lagi keteteran."
  4. `[Speech]` *(BuSari · [VO])* "Tolong antar baki kopi ini dulu ke Pak Slamet di pos ronda depan, sama ke rumah Mbah Wiro di RT 03 nomor 03."
  5. `[Speech]` *(Raka · [VO])* "Boleh, Bu. Sesudah bakinya balik, Ibu mau cerita?"
  6. `[Speech]` *(BuSari · [VO])* "Iya, pas bakinya balik nanti saya ceritain pelan-pelan di sini. Ada roll film lebih juga di laci."
- **`Act1D_DOC02_Complete`**
  1. `[Thought]` *(Raka · [VO])* "Lima foto jejak awal lengkap di kamera. Sekarang tinggal selesaikan urusan sama Pak Lurah."
- **`Act1D_DuskComplete`**
  1. `[Thought]` *(Raka · [VO])* "Jawaban Pak Lurah terlalu rapi. Kalau pintu ruang arsip di sebelah terus ditutup rapat, pasti ada yang disembunyikan."
- **`Act1D_Flash_Anak`**
  1. `[Speech]` *(Dimas · [VO])* "Wah, silau banget! Mas punya kamera beneran ya?"
- **`Act1D_Flash_BuSari`**
  1. `[Speech]` *(BuSari · [VO])* "Aduh, silau banget, Mas! Jangan main blitz ke arah muka dong."
- **`Act1D_Flash_Mbah`**
  1. `[Speech]` *(MbahKarto · [VO])* "Astaghfirullah, silau sekali, Nak. Kameranya diarahkan ke tempat lain saja."
- **`Act1D_Flash_MbahWiro`**
  1. `[Speech]` *(MbahWiro · [VO])* "Silau, Nak. Jangan menyorot wajah orang tua dengan lampu seperti itu."
- **`Act1D_Flash_PakLurah`**
  1. `[Speech]` *(PakLurah · [VO])* "Mas, saya tidak mengizinkan foto dengan lampu kilat di dalam balai desa."
- **`Act1D_Flash_PakSlamet`**
  1. `[Speech]` *(PenjagaRonda · [VO])* "Waduh, Mas, matanya perih nih. Tolong jangan difoto langsung pakai lampu."
- **`Act1D_Flash_Warga`**
  1. `[Thought]` *(Raka · [VO])* "Warganya kelihatan kaget dan buru-buru memalingkan wajah dari lampu kilat."
- **`Act1D_Inspect_JejakSepatu`**
  1. `[Thought]` *(Raka · [VO])* "Jejak lumpur sepatu ukuran anak kecil... masih baru menempel di dekat halaman SD."
- **`Act1D_Inspect_PapanBeringin`**
  1. `[Thought]` *(Raka · [VO])* "Catnya sudah mengelupas, tapi tulisannya masih tegas. Dilarang melintas lewat jam 18.00."
- **`Act1D_Inspect_PetaDesa`**
  1. `[Thought]` *(Raka · [VO])* "Peta desa tahun 1996. Jalan keluar memang cuma satu lewat terowongan yang longsor itu."
- **`Act1D_Kentongan_Tap`**
  1. `[Thought]` *(Raka · [VO])* "Bunyinya nyaring sekali... sebaiknya nggak dipukul keras-keras sore begini."
- **`Act1D_MbahKarto_Repeat`**
  1. `[Speech]` *(MbahKarto · [VO])* "Terima kasih sudah bantu tadi, Nak. Pak Lurah biasanya masih di Balai Desa menjelang petang."
- **`Act1D_MbahKarto_SQ05_Done`**
  1. `[Speech]` *(MbahKarto · [VO])* "Terima kasih sudah bantu menyiapkan musholla, Nak Raka. Sebentar lagi kentongan jam enam dipukul."
  2. `[Speech]` *(MbahKarto · [VO])* "Dengarkan pesan orang tua baik-baik. Kalau kentongan jam enam sudah dipukul, kunci pintu rapat dan jangan keluar."
  3. `[Speech]` *(MbahKarto · [VO])* "Biarpun ada suara memanggil dari kabut, jangan pernah menengok dari jendela. Mbah tidak berani bicara lebih dari itu."
  4. `[Speech]` *(MbahKarto · [VO])* "Kalau Nak masih mencari penjelasan soal anak yang hilang, hadap langsung Pak Lurah di Balai Desa sebelum kantornya tutup."
- **`Act1D_MbahKarto_SQ05_During`**
  1. `[Speech]` *(MbahKarto · [VO])* "Tiga sajadah di ruang sholat, sama tiga saklar lampu musholla ya, Nak."
- **`Act1D_MbahKarto_SQ05_Intro`**
  1. `[Speech]` *(MbahKarto [REVEALS:MbahKarto] · [VO])* "Sore, Nak. Panggil saja Mbah Karto. Sebentar lagi maghrib, ada perlu apa kemari?"
  2. `[Speech]` *(Raka · [VO])* "Sore, Mbah. Saya Raka. Kata Mbah Wiro, mungkin Mbah bisa cerita kenapa semua pintu wajib ditutup jam enam."
  3. `[Speech]` *(MbahKarto · [VO])* "Itu soal yang berat untuk diceritakan sambil berdiri begini, Nak. Musholla juga belum siap buat adzan."
  4. `[Speech]` *(MbahKarto · [VO])* "Tolong bantu luruskan tiga sajadah di dalam, sama nyalakan ketiga lampu musholla. Nanti Mbah cerita."
- **`Act1D_MbahKarto_SQ05_Intro_Known`**
  1. `[Speech]` *(MbahKarto · [VO])* "Eh, Nak mampir lagi. Sebentar lagi maghrib, Mbah lagi keteteran siap-siap sendiri."
  2. `[Speech]` *(Raka · [VO])* "Iya, Mbah. Saya Raka. Mbah Wiro menyuruh saya bertanya kenapa pintu wajib ditutup jam enam."
  3. `[Speech]` *(MbahKarto · [VO])* "Bukan hal ringan buat diceritakan buru-buru begini, Nak. Musholla juga belum siap buat adzan."
  4. `[Speech]` *(MbahKarto · [VO])* "Bantu Mbah sebentar luruskan tiga sajadah di dalam, sama nyalakan ketiga lampu musholla. Nanti Mbah cerita."
- **`Act1D_MbahWiro_Repeat`**
  1. `[Speech]` *(MbahWiro · [VO])* "Makam sudah Mbah gembok lagi, Nak. Jangan berkeliaran di sini kalau kentongan jam enam hampir bunyi."
- **`Act1D_MbahWiro_SQ02_Deliver`**
  1. `[Speech]` *(MbahWiro [REVEALS:MbahWiro] · [VO])* "Taruh saja di meja situ, Nak. Orang-orang sini memanggilku Mbah Wiro."
  2. `[Speech]` *(Raka · [VO])* "Titipan kopi dari Bu Sari, Mbah. Saya Raka, baru masuk desa kemarin sore."
  3. `[Speech]` *(MbahWiro · [VO])* "Sudah cukup. Nampannya ditunggu Bu Sari di warung, lekas kembalikan sebelum gelap."
- **`Act1D_MbahWiro_SQ02_WaitTray`**
  1. `[Speech]` *(MbahWiro · [VO])* "Nampan Bu Sari belum kamu kembalikan ke warung, Nak. Jangan berdiri lama-lama di sini."
- **`Act1D_MbahWiro_SQ03_Done`**
  1. `[Speech]` *(MbahWiro · [VO])* "Sapunya sudah balik di dalam. Sini kunci gemboknya, biar Mbah tutup lagi makamnya."
  2. `[Speech]` *(Raka · [VO])* "Tiga makam yang rumputnya saya cabut itu bertahun 1951, 1966, dan 1981 berinisial R. Di sudut makam juga ada liang galian baru, Mbah."
  3. `[Speech]` *(MbahWiro · [VO])* "Batu lama memang sering aus kena hujan, Nak. Pahatan namanya habis dimakan lumut, jangan disambung-sambungkan sendiri."
  4. `[Speech]` *(MbahWiro · [VO])* "Lubang di sudut itu cuma galian resapan air hujan supaya tanah makam tidak becek. Sudah cukup kamu melihatnya."
  5. `[Speech]` *(MbahWiro · [VO])* "Sebentar lagi kentongan maghrib dipukul. Kalau mau tanya aturan jam enam, tanya saja Mbah Karto di musholla."
- **`Act1D_MbahWiro_SQ03_During`**
  1. `[Speech]` *(MbahWiro · [VO])* "Kuncinya di dalam nakas kamar tidur, sapunya di samping pintu depan, sebelah dalam. Bereskan sebelum jam enam lalu taruh balik sapunya."
- **`Act1D_MbahWiro_SQ03_Intro`**
  1. `[Speech]` *(MbahWiro · [VO])* "Nampannya sudah balik, tapi kamu malah kembali kemari, Nak. Ada urusan apa lagi?"
  2. `[Speech]` *(Raka · [VO])* "Saya dengar Mbah juru kunci makam tua. Waktu anak Bu Lastri hilang, katanya ada yang membawa minyak tanah dan kemenyan ke sana."
  3. `[Speech]` *(MbahWiro · [VO])* "Itu cuma untuk bersih-bersih makam, malam Jumat kemarin. Tidak usah dipikir macam-macam, Nak."
  4. `[Speech]` *(Raka · [VO])* "Kalau memang cuma bersih-bersih biasa, boleh saya tengok sebentar sebelum jam enam, Mbah?"
  5. `[Speech]` *(MbahWiro · [VO])* "Pinggang Mbah sedang kaku. Kalau kamu ngotot mau masuk, sekalian sapu daun kamboja dan cabut rumput liar di tiga makam tua yang tak terurus."
  6. `[Speech]` *(MbahWiro · [VO])* "Kunci gemboknya Mbah simpan di dalam nakas kamar tidur, sapunya di samping pintu depan, sebelah dalam. Selesai nanti kembalikan keduanya."
- **`Act1D_PakLurah_Repeat`**
  1. `[Speech]` *(PakLurah · [VO])* "Balai desa sebentar lagi saya tutup, Mas Raka. Tidak perlu membuang waktu menanyai warga malam begini."
- **`Act1D_PakSlamet_SQ02_Deliver`**
  1. `[Speech]` *(PenjagaRonda [REVEALS:PenjagaRonda] · [VO])* "Wah, pas banget kopi dari Bu Sari. Saya Slamet, Mas, yang jaga pos ronda sini."
  2. `[Speech]` *(Raka · [VO])* "Sore, Pak Slamet. Saya Raka. Kenapa jembatan beton di ujung selalu dirantai kalau sudah sore?"
  3. `[Speech]` *(PenjagaRonda · [VO])* "Kalau jembatan memang selalu dirantai tiap sore, Mas. Tapi beberapa hari lalu balai desa juga perintahkan pintu SD dipaku papan."
  4. `[Speech]` *(PenjagaRonda · [VO])* "Lewat jam enam jangan keluyuran dekat pohon beringin, apalagi ikutin bunyi kentongan yang bukan dari pos sini."
- **`Act1D_PakSlamet_SQ02_Deliver_Known`**
  1. `[Speech]` *(PenjagaRonda · [VO])* "Lho, Mas Raka yang nganter kopi Bu Sari? Taruh situ aja, repot-repot amat."
  2. `[Speech]` *(Raka · [VO])* "Nggak apa-apa, Pak Slamet. Kenapa jembatan beton di ujung selalu dirantai sore begini?"
  3. `[Speech]` *(PenjagaRonda · [VO])* "Jembatan memang selalu dirantai tiap sore. Cuma beberapa hari lalu balai desa ikut perintahkan pintu SD dipaku papan biar nggak ada yang lewat."
  4. `[Speech]` *(PenjagaRonda · [VO])* "Mas Raka jangan keluyuran lewat jam enam ya. Nanti saya sendiri yang mulai keliling bawa senter."
- **`Act1D_PakSlamet_SQ02_Repeat`**
  1. `[Speech]` *(PenjagaRonda · [VO])* "Makasih kopinya, Mas Raka. Cepat beresin urusannya mumpung belum terlalu gelap."
- **`Act1D_Photo_Nisan`**
  1. `[Thought]` *(Raka · [VO])* "Masuk. Liang lahat baru yang masih menganga kosong di sudut makam, tanah galiannya masih basah."
- **`Act1D_Photo_PapanUtara`**
  1. `[Thought]` *(Raka · [VO])* "Masuk. Papan larangan lewat jam enam tepat di depan pohon beringin besar."
- **`Act1D_Photo_PintuSD`**
  1. `[Thought]` *(Raka · [VO])* "Pintu kelas dipaku silang dari luar. Padahal ini masih hari sekolah biasa."
- **`Act1D_Photo_RantaiL05`**
  1. `[Thought]` *(Raka · [VO])* "Rantai besi tebal mengunci jembatan beton ke seberang sungai. Sengaja ditutup rapat."
- **`Act1D_RestAtB18`**
  1. `[Thought]` *(Raka · [text])* "Sudah makin gelap dan warga mulai menutup pintu. Lebih baik kembali ke kamar rumah Mas Darma dulu, istirahat sebentar sambil menunggu suasana sepi."
- **`Act1D_SQ02_NeedTray`**
  1. `[Thought]` *(Raka · [VO])* "Nampan kopinya belum kuambil dari meja Warung Bu Sari."
- **`Act1D_SQ02_PickupTray`**
  1. `[Thought]` *(Raka · [VO])* "Masih hangat. Antar dulu ke pos ronda depan, lalu ke rumah Mbah Wiro di RT 03 nomor 03."
- **`Act1D_SQ03_AfterWiroLie`**
  1. `[Thought]` *(Raka · [VO])* "Galian resapan air apa yang disiapkan papan penutup liang lahat di pinggirnya... Mbah Wiro jelas berbohong."
- **`Act1D_SQ03_AllDone`**
  1. `[Thought]` *(Raka · [VO])* "Semua sudah bersih dan fotonya masuk. Aku kembalikan sapu lidinya ke rumah Mbah Wiro dulu."
- **`Act1D_SQ03_BroomReturned`**
  1. `[Thought]` *(Raka · [VO])* "Sapunya sudah balik di tempatnya. Sekarang aku tanya langsung ke Mbah Wiro di teras."
- **`Act1D_SQ03_EmptyPit`**
  1. `[Thought]` *(Raka · [VO])* "Liang lahat baru yang sudah digali dalam, lengkap dengan papan penutup di pinggirnya... padahal tidak ada kabar warga meninggal."
- **`Act1D_SQ03_GateLockedNoKey`**
  1. `[Thought]` *(Raka · [VO])* "Gerbang besinya digembok rapat. Harus cari kuncinya dulu di dalam nakas kamar rumah Mbah Wiro."
- **`Act1D_SQ03_GateUnlocked`**
  1. `[Thought]` *(Raka · [VO])* "Gemboknya terbuka. Kubersihkan daun kamboja dan rumput liar di makam tua itu sambil memeriksa ke dalam."
- **`Act1D_SQ03_HoldKey`**
  1. `[Thought]` *(Raka · [VO])* "Pegang dulu kunci gerbang makamnya di tangan untuk membuka gembok ini."
- **`Act1D_SQ03_NeedBroom`**
  1. `[Thought]` *(Raka · [VO])* "Ambil dulu sapu lidi di samping pintu depan, sebelah dalam rumah Mbah Wiro."
- **`Act1D_SQ03_NeedBroomToReturn`**
  1. `[Thought]` *(Raka · [VO])* "Bawa sapu lidinya dulu untuk ditaruh balik di sini."
- **`Act1D_SQ03_NeedReturnBroom`**
  1. `[Speech]` *(MbahWiro · [VO])* "Sapu lidinya taruh balik dulu di samping pintu depan, sebelah dalam, Nak. Jangan ditinggal di luar."
- **`Act1D_SQ03_Weed_1_1951`**
  1. `[Thought]` *(Raka · [VO])* "Di balik rumput liarnya ada pahatan tahun 1951... tanpa nama lengkap sama sekali."
- **`Act1D_SQ03_Weed_1_1966`**
  1. `[Thought]` *(Raka · [VO])* "Batu makamnya tertutup rumput rapat... cuma terukir angka tahun 1966 tanpa nama."
- **`Act1D_SQ03_Weed_1_1981`**
  1. `[Thought]` *(Raka · [VO])* "Di balik rumputnya terukir tahun 1981 dan satu huruf R. Sama kayak inisial di foto lama rumah Mas Darma."
- **`Act1D_SQ03_Weed_2_1951`**
  1. `[Thought]` *(Raka · [VO])* "Tahun 1951, juga tanpa nama lengkap... kenapa makam tanpa nama ini terpisah jauh begini?"
- **`Act1D_SQ03_Weed_2_1966`**
  1. `[Thought]` *(Raka · [VO])* "Tahun 1966, lagi-lagi tanpa nama. Selisih tahunnya pas kelipatan lima belas tahun."
- **`Act1D_SQ03_Weed_2_1981`**
  1. `[Thought]` *(Raka · [VO])* "Tahun 1981 dengan inisial R., persis kayak foto lama di rumah Mas Darma. Selisih tahunnya juga kelipatan lima belas."
- **`Act1D_SQ03_Weed_3_1951`**
  1. `[Thought]` *(Raka · [VO])* "1951, 1966, 1981... tiga makam terpisah, semuanya selisih persis lima belas tahun. Dan tahun ini 1996."
- **`Act1D_SQ03_Weed_3_1966`**
  1. `[Thought]` *(Raka · [VO])* "1951, 1966, 1981... ketiganya selisih persis lima belas tahun tanpa nama lengkap. Dan sekarang tahun 1996."
- **`Act1D_SQ03_Weed_3_1981`**
  1. `[Thought]` *(Raka · [VO])* "Tahun 1981 berinisial R. kayak foto di rumah Mas Darma... 1951, 1966, 1981. Selisih lima belas tahun, dan sekarang 1996."
- **`Act1D_SQ05_AllDone`**
  1. `[Thought]` *(Raka · [VO])* "Sajadah sama semua lampu musholla sudah beres. Kembali ke Mbah Karto dulu."
- **`NPC_BuSari`**
  1. `[Speech]` *(BuSari [REVEALS:BuSari] · [VO])* "Monggo mampir, Mas. Saya Bu Sari, yang jaga warung sini. Ada yang perlu dicari, Mas?"
  2. `[Speech]` *(Raka · [VO])* "Sore, Bu Sari. Saya Raka. Kata Mas Darma, sebelum sekolah ditutup anak-anak biasa pulang lewat sini. Waktu Laras hilang, Ibu sempat lihat dia lewat?"
  3. `[Speech]` *(BuSari · [VO])* "Ssst, jangan kencang-kencang di depan sini, Mas. Dapur saya juga lagi keteteran sendiri."
  4. `[Speech]` *(BuSari · [VO])* "Tolong antar baki kopi ini dulu ke Pak Slamet di pos ronda depan, sama ke rumah Mbah Wiro di RT 03 nomor 03."
  5. `[Speech]` *(Raka · [VO])* "Boleh, Bu. Sesudah bakinya balik, Ibu mau cerita?"
  6. `[Speech]` *(BuSari · [VO])* "Iya, nanti pas bakinya balik saya ceritain pelan-pelan di sini. Di laci juga ada roll film lebih."
- **`NPC_PakLurah`**
  1. `[Speech]` *(PakLurah [REVEALS:PakLurah] · [VO])* "Mas Raka, silakan duduk. Saya Suroto, Lurah desa ini. Kabar tamu kota yang menginap di rumah Darma sudah sampai ke saya."
  2. `[Speech]` *(Raka · [VO])* "Sore, Pak Lurah. Saya wartawan lokal, cuma mau pastikan kondisi desa sama kabar anak Bu Lastri yang hilang."
  3. `[Speech]` *(PakLurah · [VO])* "Laporan kami sudah jelas, Mas. Anak itu terpeleset di dekat bendungan. Warga masih berduka, nggak perlu ditulis jadi berita besar."
  4. `[Speech]` *(Raka · [VO])* "Tapi Bu Lastri bilang anaknya takut air, Pak. Gedung SD juga dipaku papan seperti ditutup mendadak."
  5. `[Speech]` *(PakLurah · [VO])* "Ibu yang sedang terpukul sering bicara macam-macam. Saya minta Mas berhenti bertanya ke warga soal urusan internal desa."
  6. `[Speech]` *(PakLurah · [VO])* "Sudah lewat jam enam, Mas. Sebaiknya Mas segera kembali dan beristirahat sampai jalan terowongan selesai dibersihkan."

### 6.4 Act 1E (`Act1E_*` — 35 Sequence / 51 Baris: `46` `[VO]` aktif [`P1 88369889192395` · `P2 80202215538123` · `P3 130334849021441` · `End 123596724624501`] / `5` *dormant* `119397173858198` `Rejected`)

- **`Act1E_B16_ClimbWindowIn`**
  1. `[Thought]` *(Raka · [VO])* "Engsel jendelanya agak longgar. Untung tidak ada yang mengunci dari dalam."
- **`Act1E_B16_Exited`**
  1. `[Thought]` *(Raka · [VO])* "Sebaiknya kutemui Mas Darma di bengkel. Dia perlu tahu soal berkas tahun 1981 itu."
- **`Act1E_B16_FrontLocked`**
  1. `[Thought]` *(Raka · [VO])* "Pintunya terkunci rapat dari luar. Pak Lurah sudah pulang."
- **`Act1E_B16_LeaveArsipReady`**
  1. `[Thought]` *(Raka · [VO])* "Foto dan kuncinya sudah lengkap. Keluar lewat jendela tadi sebelum senter ronda balik lagi."
- **`Act1E_Darma_Consult`**
  1. `[Speech]` *(Raka · [VO])* "Mas Darma, maaf mengganggu malam-malam. Saya habis melihat arsip balai desa."
  2. `[Speech]` *(Raka · [VO])* "Ada berita acara anak hilang bulan Oktober 1981. Namanya rusak kena noda, cuma tersisa huruf R."
  3. `[Speech]` *(KangDarma · [VO])* "Jangan bicara itu di luar, Mas. Dari mana Mas bisa masuk ke ruang arsip?"
  4. `[Speech]` *(Raka · [VO])* "Dari jendela samping. Di sana juga tersimpan kunci Ruang Guru SD, tapi ruang kelas Laras dipaku papan dari luar."
  5. `[Speech]` *(KangDarma · [VO])* "17 Oktober 1981... ternyata arsipnya belum dibuang."
  6. `[Speech]` *(KangDarma · [VO])* "Kalau barang sekolah Laras masih ada di loker, atau ada catatan lama di meja guru itu, mungkin bisa membantu."
  7. `[Speech]` *(KangDarma · [VO])* "Dulu saya pernah diminta membetulkan kipas dan kisi ventilasi di belakang gedung SD. Bautnya cuma pakai obeng biasa."
  8. `[Speech]` *(KangDarma · [VO])* "Obeng saya ada di kamar saya di rumah. Ini kuncinya. Buka dulu Ruang Guru dari halaman SD, lalu perhatikan sekitar kelas Laras kalau ada jalan masuk lain. Hati-hati dengan senter Pak Slamet."
- **`Act1E_Darma_Consult_Repeat`**
  1. `[Speech]` *(KangDarma · [VO])* "Kuncinya sudah Mas bawa. Ambil obeng di kamar saya di rumah, lalu periksa Ruang Guru dan sekitar kelas Laras di gedung SD."
- **`Act1E_DuskLockdown`**
  1. `[Thought]` *(Raka · [VO])* "Warga sudah masuk rumah semua. Pintu depan balai desa juga sudah dikunci."
  2. `[Thought]` *(Raka · [VO])* "Ada senter ronda lewat di halaman depan. Jendela samping ruang arsip tadi agak terbuka."
- **`Act1E_Inspect_Note06`**
  1. `[Thought]` *(Raka · [VO])* "17 Oktober 1981... namanya ternoda, cuma terbaca huruf depannya, R."
  2. `[Thought]` *(Raka · [VO])* "Ada surat camat juga di baliknya. Kasus itu ditutup karena panen sawah desa ini."
- **`Act1E_Photo_DOC03_Arsip`**
  1. `[Thought]` *(Raka · [VO])* "Berkas aslinya kubiarkan di meja supaya tidak ketahuan. Fotonya sudah cukup jelas."
- **`Act1E_Photo_DOC03_Kas`**
  1. `[Thought]` *(Raka · [VO])* "Daftar belanja kemenyan, kain mori, dan minyak tanah ini pakai kas desa semua."
- **`Act1E_Pickup_KunciBelakangLurah`**
  1. `[Thought]` *(Raka · [VO])* "Kunci pintu belakang rumah Pak Lurah. Disimpan di laci meja kerjanya ternyata."
- **`Act1E_Pickup_KunciKelas1`**
  1. `[Thought]` *(Raka · [VO])* "Labelnya kunci Kelas 1. Bisa dipakai untuk membuka gembok dari selasar."
- **`Act1E_Pickup_KunciKelas3`**
  1. `[Thought]` *(Raka · [VO])* "Labelnya kunci Kelas 3. Bisa dipakai untuk membuka gembok dari selasar."
- **`Act1E_Pickup_KunciRuangGuru`**
  1. `[Thought]` *(Raka · [VO])* "Labelnya kunci Ruang Guru SD. Kusimpan dulu, siapa tahu nanti berguna."
- **`Act1E_SD_BoardedDoor`** *(dormant)*
  1. `[Thought]` *(Raka · [VO])* "Pintunya dipaku rapat dari luar. Harus cari jalan masuk lewat belakang gedung."
- **`Act1E_Darma_AfterSD`**
  1. `[Speech]` *(Raka · [VO])* "Mas Darma, saya menemukan catatan guru tahun 1966 di Ruang Guru, dan kunci gudang hutan di Kelas 3."
  2. `[Speech]` *(Raka · [VO])* "Isinya soal anak hilang, dan malam hari warga mengosongkan rumah menuju hutan."
  3. `[Speech]` *(KangDarma · [VO])* "Sebelum 1981... ternyata sudah pernah terjadi juga. Kunci gudang itu simpan rapat-rapat dulu."
  4. `[Speech]` *(KangDarma · [VO])* "Sudah lewat jam delapan, Mas. Guru tahun 1966 itu juga hilang karena keluar malam-malam. Istirahat dulu sampai besok pagi, siapa tahu longsornya mulai dibersihkan."
  5. `[Speech]` *(KangDarma · [VO])* "Saya masuk kamar dulu, jangan nekat keluar rumah ya, Mas."
- **`Act1E_Darma_AfterSD_Repeat`** *(dormant/muted)*
  1. `[Speech]` *(KangDarma · [VO])* "Saya masuk kamar dulu, jangan nekat keluar rumah ya, Mas."
- **`Act1E_EmptyVillage_2015`**
  1. `[Thought]` *(Raka · [VO])* "Pukul delapan lewat seperempat... lampu jalan, warung, dan pos ronda padam semua?"
  2. `[Thought]` *(Raka · [VO])* "Senter ronda Pak Slamet juga tidak ada. Sebaiknya jangan bangunkan Mas Darma dulu... nanti kalau ada apa-apa baru kupanggil lewat HT."
- **`Act1E_Pickup_KunciGudangHutan`**
  1. `[Thought]` *(Raka · [VO])* "Labelnya kunci gudang hutan. Tersimpan di laci meja guru Kelas 3. Sebaiknya kutunjukkan ke Mas Darma nanti."
- **`Act1E_SD_AllDone`**
  1. `[Thought]` *(Raka · [VO])* "Catatan tahun 1966, kunci gudang hutan, dan kotak pensil Laras sudah ada semua. Sebaiknya aku kembali ke rumah Mas Darma."
- **`Act1E_SD_ClimaxTrap`**
  1. `[Thought]` *(Raka · [VO])* "Suara apa itu?! Pintu Ruang Guru membanting sendiri..."
- **`Act1E_SD_GuruDoorNeedKey`**
  1. `[Thought]` *(Raka · [VO])* "Pintu Ruang Guru digembok. Aku perlu kunci Ruang Guru untuk membukanya."
- **`Act1E_SD_Kelas1NeedKey`**
  1. `[Thought]` *(Raka · [VO])* "Pintu Kelas 1 digembok. Mungkin kuncinya ada di Ruang Guru."
- **`Act1E_SD_Kelas3NeedKey`**
  1. `[Thought]` *(Raka · [VO])* "Pintu Kelas 3 digembok. Mungkin kuncinya ada di Ruang Guru."
- **`Act1E_SD_DoorJammedEarly`** *(dormant)*
  1. `[Thought]` *(Raka · [VO])* "Grendel besinya berkarat macet dari dalam. Coba periksa ruangan di sini dulu."
- **`Act1E_SD_DoorOpened`** *(dormant)*
  1. `[Thought]` *(Raka · [VO])* "Akhirnya terbuka... cepat keluar dari sini."
- **`Act1E_SD_FlashReveal`**
  1. `[Thought]` *(Raka · [VO])* "Barusan... siapa yang berdiri di ujung lorong itu?"
- **`Act1E_SD_FuseRestored`**
  1. `[Thought]` *(Raka · [VO])* "Loh, baru menyala sebentar sudah mati lagi dari ujung sana..."
  2. `[Thought]` *(Raka · [VO])* "Tadi seperti ada bunyi kapur menggores papan tulis di lorong kelas."
- **`Act1E_SD_InspectNote05`**
  1. `[Thought]` *(Raka · [VO])* "Catatan guru tahun 1966. Warga tidak mencari anaknya... mereka sedang menutup gerbang."
- **`Act1E_SD_PickupKotakPensil`**
  1. `[Thought]` *(Raka · [VO])* "Kotak pensil dengan nama Laras. Sebaiknya kusimpan bersama buku gambarnya."
- **`Act1E_SD_VentBlocked`** *(dormant)*
  1. `[Thought]` *(Raka · [VO])* "Tertutup rapat oleh lemari buku yang roboh. Satu-satunya jalan lewat grendel pintu kelas sebelah."
- **`Act1E_SD_VentBlockedOutside`** *(dormant)*
  1. `[Thought]` *(Raka · [VO])* "Kisi ventilasinya tertutup sesuatu dari dalam."
- **`Act1E_SD_VentNeedScrewdriver`**
  1. `[Thought]` *(Raka · [VO])* "Kisi ventilasinya dibaut kuat. Aku harus memegang obeng di tangan untuk membukanya."
- **`Act1E_SD_VentOpened`**
  1. `[Thought]` *(Raka · [VO])* "Sudah longgar semua. Pelan-pelan saja supaya tidak terdengar ke depan."
- **`Act1E_Slamet_CatchB16`**
  1. `[Speech]` *(PenjagaRonda · [VO])* "Mas Raka? Balai desa sudah tutup sejak maghrib."
  2. `[Speech]` *(PenjagaRonda · [VO])* "Tolong jangan mendekat ke sisi samping. Mari saya antar kembali ke depan pos."

### 6.5 Barriers, Goa Sela & Upcoming / Legacy Placeholders (Barrier_*, GoaSela_*, Act2_*, Act3_*, NPC_Laras, NPC_Ratna)

- **`Act2_Darma_RadioDesaKosong`**
  1. `[Radio]` *(KangDarma · [VO 123596724624501])* "Mas Raka, Mas sudah keluar? Rumah tetangga kosong semua, pintunya nggak dikunci... kayaknya persis seperti catatan tahun 1966 itu."
  2. `[Radio]` *(KangDarma · [VO 123596724624501])* "Hati-hati di jalan, Mas. Cek rumah sekitar dulu, saya coba susul pantau arah hutan."
  3. `[Thought]` *(Raka · [VO 130334849021441])* "Semua warga lenyap begitu saja... kompor warung bahkan masih menyala."
- **`Act3_Whisper_Beringin`**
  1. `[Whisper]` *(Narasi · [text])* "Jangan menoleh..."
- **`Barrier_Act1SouthSawah`**
  1. `[Thought]` *(Narasi · [VO])* "Pagar ke sawah selatan ditutup rapat. Lagian pematangnya masih becek banget habis hujan, nggak ada perlu ke sana sore ini."
- **`Barrier_Act1SouthSawah_2`**
  1. `[Thought]` *(Narasi · [VO])* "Lumpurnya dalam banget di balik pagar itu... mending fokus dulu di area desa."
- **`Barrier_CemeteryClosedAfterSQ03`**
  1. `[Thought]` *(Narasi · [VO])* "Gerbang makamnya sudah digembok lagi oleh Mbah Wiro."
- **`Barrier_CemeteryLocked`**
  1. `[Thought]` *(Narasi · [VO])* "Gerbang makamnya digembok dari luar. Mungkin harus minta izin penjaganya dulu nanti."
- **`Barrier_L05_ChainGate`**
  1. `[Thought]` *(Narasi · [VO])* "Jembatan beton ke timur dirantai besi tebal sama digembok. Nggak bakal bisa lewat tanpa pemotong besi."
- **`Barrier_L06_Bamboo`**
  1. `[Thought]` *(Narasi · [VO])* "Jembatan bambunya ketutup tumpukan bambu tumbang yang rapat. Butuh kapak buat buka jalan ini."
- **`Barrier_LoopingFog`**
  1. `[Thought]` *(Raka · [VO])* "Lho... kabutnya pekat banget. Kok jalannya malah kerasa muter balik ke desa?"
- **`Barrier_LoopingFog_2`**
  1. `[Thought]` *(Raka · [VO])* "Nggak kelihatan apa-apa di depan... kayaknya percuma maksa tembus kabut ini."
- **`Barrier_OuterForest`**
  1. `[Thought]` *(Raka · [VO])* "Hutannya makin gelap sama rapat... mending balik ke jalan aja."
- **`Barrier_OuterForest_2`**
  1. `[Thought]` *(Raka · [VO])* "Nggak kelihatan ujungnya di dalam sana... jangan jauh-jauh dari jalan."
- **`Barrier_OuterSouthMarsh`**
  1. `[Thought]` *(Raka · [VO])* "Tanahnya makin lembek sama rimbun... udah nggak ada jalan ke selatan."
- **`Barrier_OuterSouthMarsh_2`**
  1. `[Thought]` *(Raka · [VO])* "Semaknya terlalu tinggi di sini... mending puter balik ke arah sawah."
- **`Barrier_OuterVillageEdge`**
  1. `[Thought]` *(Raka · [VO])* "Udah kejauhan dari desa ini... bahaya kalau sampai nyasar di hutan."
- **`Barrier_OuterVillageEdge_2`**
  1. `[Thought]` *(Raka · [VO])* "Makin gelap aja kalau terus masuk... balik ke arah desa dulu."
- **`Barrier_RiverCurrent`**
  1. `[Thought]` *(Raka · [VO])* "Brr... airnya sedingin es, arusnya juga kenceng banget. Nggak mungkin nyeberang."
- **`Barrier_RiverCurrent_2`**
  1. `[Thought]` *(Raka · [VO])* "Arusnya terlalu deras di sini... harus cari jembatan lain buat nyebrang."
- **`Barrier_RiverDam_Gate`**
  1. `[Thought]` *(Narasi · [VO])* "Pintu besi bendungannya berkarat parah, digembok rapat, dan atasnya penuh tombak. Jelas jalur pintu air ini sengaja ditutup."
- **`GoaSela_HypnoticTrance`**
  1. `[Thought]` *(Raka · [VO])* "Suara itu lagi... dari dalam sana..."
  2. `[Whisper]` *(Narasi · [VO])* "...Sini... turun lebih dalam..."
- **`GoaSela_HypnoticWhisper_1`**
  1. `[Whisper]` *(Narasi · [VO])* "...Rakaaa..."
- **`GoaSela_InspectCollapsedExit`**
  1. `[Thought]` *(Raka · [VO])* "Batu kapur dan balok tuanya ambruk menutup celah. Harus terus ke dalam."
- **`GoaSela_WakeCollapsedExit`**
  1. `[Thought]` *(Raka · [VO])* "Hah...?! Kapan aku sudah masuk sejauh ini...?"
  2. `[Thought]` *(Raka · [VO])* "Celahnya runtuh tertutup batu... nggak ada jalan balik."
- **`NPC_Laras`**
  1. `[Speech]` *(Laras [REVEALS:Laras] · [text])* "Om? Om kenal sama Ibu? Di sini dingin banget... Laras nggak bisa lihat jalan pulang."
  2. `[Speech]` *(Raka · [text])* "Laras! Ini Om Raka, Ibu nyuruh Om jemput kamu. Pegang tangan Om, kita pulang sekarang!"
  3. `[Speech]` *(Laras · [text])* "Tapi kata orang-orang bertopi hitam tadi... kalau Laras pulang, sawahnya nanti kering semua..."
- **`NPC_Ratna`**
  1. `[Whisper]` *(Ratna · [text])* "Mas Darma masih nunggu di bengkel..."
  2. `[Speech]` *(Ratna [REVEALS:Ratna] · [text])* "Saya Ratna, Kak... lewat gang belakang pendopo, di sana nggak ada yang jaga. Tolong bawa Laras pulang."

