## Ringkasan Perubahan

Jelaskan secara singkat apa yang ditambahkan, diubah, atau diperbaiki di PR ini:

- **Tipe Perubahan:**
  - [ ] 3D Entity / Blender Ghost Asset (`assets/entities/`)
  - [ ] Environment / Prop / Kit (`scripts/blender/`, `assets/`)
  - [ ] Gameplay / Roblox Studio Sync
  - [ ] Story / Docs / Agent Harness (`AGENTS.md`, `.agents/`, `docs/`)
- **Entitas / Sistem Terkait:** *(mis. `penari_merah`, `Act 2A`, `dialogue-ledger.md`)*

---

## Checklist 3D Ghost / Blender Asset (`assets/entities/`)

*(Isi jika PR ini menambahkan atau mengubah model 3D / tekstur / animasi)*

- [ ] Disimpan di `assets/entities/<entity_id>/` lengkap dengan `manifest.json` dan render `previews/` (`front.png`, `side.png`, `back.png`)
- [ ] Skala terkalibrasi **`1 stud = 0.28m`**, `Ctrl+A → All Transforms`, pivot kaki tepat di `Z = 0`, normals menghadap keluar
- [ ] Triangle count sesuai budget (**High `<= 6,500 tris`** / boss `<= 8,000`, **Low `<= 2,500 tris`**) & UV tidak tumpang tindih
- [ ] Material **Matte PBR** (`Roughness 0.85–0.96` pada kain/kulit, tanpa kilap plastik) sesuai `docs/art-style-spec.md`
- [ ] **Aman Moderasi Roblox** (tanpa bercak darah merah terang, teks tak sengaja, watermark, atau logo pihak ketiga)
- [ ] **Lampirkan screenshot `previews/` di deskripsi PR ini** agar review visual cepat

---

## Checklist Integrasi & Agent Harness Sync (Lead / Studio)

*(Diisi oleh Lead saat merge atau jika PR menyentuh script/cerita/aturan agent)*

- [ ] `AGENTS.md` / `context/*/AGENTS.md` disinkronkan jika ada kontrak, folder, atau aset baru
- [ ] `.agents/skills/horror-dialogue-memory-ledger/references/dialogue-ledger.md` disinkronkan jika ada perubahan dialog atau `docs/story-master.md`
- [ ] `docs/progress-tracker.md` & `build/asset-ids.json` diperbarui setelah aset di-upload ke **Roblox Group `927479567`**
