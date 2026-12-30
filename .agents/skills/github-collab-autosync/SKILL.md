---
name: github-collab-autosync
description: >-
  Automatic, zero-jargon GitHub & Git LFS sync, branch management, commit, push,
  and Pull Request workflow for non-programmer collaborators on AxelS27/alam-lain
  (Desa Jagad Liya 1996). Auto-activates at the start of any work session (to
  safely pull latest updates from GitHub origin/main), whenever the user asks to
  sync/update from GitHub, or right after completing a 3D ghost/entity task in
  assets/entities/ (to safely commit, push to an entity/<name> branch, and open
  a Pull Request for Lead review).
---

# GitHub Collaboration Auto-Sync (`AxelS27/alam-lain`)

Skill ini mengotomatisasi **100% urusan Git, Git LFS, branch, dan Pull Request** agar kolaborator non-programmer (khususnya **3D Ghost Artist** di Blender) tidak perlu menghafal satu pun perintah Git.

## Prinsip Keselamatan Wajib (Jangan Dilanggar)

1. **Jangan pernah merusak kerjaan lokal:** DILARANG menjalankan `git reset --hard`, `git checkout -- .`, `git clean -fd`, atau `git push --force`.
2. **Jangan pernah push langsung ke `main` untuk kerjaan 3D / fitur:** Selalu pastikan perubahan berada di branch scoped (`entity/<nama-entitas>`, `env/<nama>`, `feat/<nama>`).
3. **Jangan pernah stage file sensitif / cache:** Pastikan `.env`, `*.blend1..3`, dan folder cache `build/textures|meshes|audio|previews|renders|blend` tidak pernah ikut ter-commit.
4. **Bahasa ramah non-programmer:** Saat melaporkan ke user, gunakan bahasa Indonesia sehari-hari yang jelas (mis. *"Sudah kuambil update terbaru dari Axel"* / *"Model Penari Merah sudah aman terkirim ke GitHub, tinggal tunggu review Axel"*), tanpa membanjiri user dengan jargon Git.

---

## Fase 1 — Auto-Sync di Awal Sesi (Ambil Update Terbaru dari GitHub)

Jalankan **secara diam-diam di awal sesi kerja** sebelum mulai modeling/editing, ATAU kapan pun user bilang *"cek update"*, *"sync github"*, *"ambil update dari Axel"*, dsb.

### Langkah Eksekusi (PowerShell-safe)

1. Cek status lokal & remote:
   ```powershell
   git fetch origin main
   git status --short --branch
   ```
2. Baca kondisinya dan pilih jalur aman:
   - **Kasus A — Working tree bersih (`git status --short` kosong) dan sedang di `main`:**
     ```powershell
     git pull --ff-only origin main
     git lfs pull
     ```
     Laporkan singkat apa saja yang baru (mis. `git log HEAD@{1}..HEAD --oneline -n 5`) dalam bahasa sederhana.
   - **Kasus B — Working tree bersih, sedang di branch `entity/<nama>` dan ada commit baru di `origin/main`:**
     Cek apakah `origin/main` lebih maju (`git rev-list --count HEAD..origin/main`). Jika `> 0`, sinkronkan tanpa konflik:
     ```powershell
     git merge origin/main --no-edit
     git lfs pull
     ```
     *(Karena `entity/<nama>` hanya menyentuh `assets/entities/<entity_id>/`, merge dari `origin/main` hampir selalu bersih otomatis. Jika sampai ada konflik, JANGAN asal timpa — jalankan `git merge --abort` dan beri tahu user agar koordinasi dengan Axel.)*
   - **Kasus C — Ada file lokal yang belum disimpan (`git status --short` tidak kosong):**
     **JANGAN timpa file user!** Simpan sementara dengan stash bernama jelas, tarik update `origin/main`, lalu kembalikan kerjaan user:
     ```powershell
     git stash push -u -m "autosync-wip"
     git merge origin/main --no-edit
     git lfs pull
     git stash pop
     ```
     Jika `stash pop` menimbulkan konflik, hentikan dan beri tahu user dengan tenang bahwa kerjaan lokalnya tetap aman di stash (`autosync-wip`) dan bantu rapikan.

---

## Fase 2 — Auto-Save & Kirim ke GitHub Setelah Task Selesai

Aktifkan otomatis **setelah menyelesaikan task** (mis. selesai export `.fbx`/`.glb`, tekstur PBR, `previews/`, dan `manifest.json` di `assets/entities/<entity_id>/`), ATAU saat user bilang *"kirim ke github"*, *"udah beres"*, *"upload ke Axel"*, *"simpan"*.

### Langkah Eksekusi

1. **Cek kelengkapan minimal (khusus model hantu `assets/entities/<entity_id>/`):**
   - Pastikan file export utama ada (`<entity_id>_high.fbx` atau `.glb`).
   - Pastikan `manifest.json` valid (`python -m json.tool assets/entities/<entity_id>/manifest.json`).
   - Pastikan render `previews/front.png`, `side.png`, `back.png` ada (jika belum ada dan Blender MCP aktif, bantu render dulu sebelum push!).
   - Pastikan tidak menyentuh `build/asset-ids.json` (file itu khusus di-update Lead/Axel setelah upload ke Roblox Group `927479567`).

2. **Pastikan berada di branch yang benar (BUKAN `main`):**
   ```powershell
   $branch = git branch --show-current
   ```
   - Jika `$branch -eq "main"`, otomatis buat/pindah ke branch entitas (tanpa menghilangkan file yang baru dibuat):
     ```powershell
     git checkout -b entity/<nama-entitas-kebab-case>
     ```
     *(Contoh: folder `assets/entities/penari_merah` → branch `entity/penari-merah`.)*

3. **Stage hanya file relevan & validasi nol file terlarang:**
   ```powershell
   git add assets/entities/<entity_id>
   # (opsional jika ada skrip helper)
   # git add scripts/blender/entities/<entity_id>.py
   git status --short
   ```
   Pastikan tidak ada `.env`, `*.blend1`, atau folder `build/meshes|textures|audio` yang ter-stage.

4. **Commit & Push (Git LFS otomatis ikut meng-upload `.fbx`/`.glb`/`.png`):**
   ```powershell
   git commit -m "feat(entity): update <entity_id> model, textures, and previews"
   git push -u origin $branch
   ```

5. **Buka / Update Pull Request ke `main` secara otomatis:**
   - Cek apakah GitHub CLI (`gh`) tersedia dan sudah login (`gh auth status`):
     - **Jika `gh` aktif:** cek apakah PR untuk branch ini sudah ada (`gh pr view --json url`).
       - Jika sudah ada → PR otomatis ter-update oleh `git push`! Ambil URL-nya.
       - Jika belum ada → buat PR otomatis:
         ```powershell
         gh pr create --base main --head $branch --title "feat(entity): <DisplayName>" --body "Model & preview render untuk \`<entity_id>\` siap di-review dan di-upload ke Group 927479567."
         ```
     - **Jika `gh` belum terpasang / belum login:** jangan gagalkan alur — langsung berikan **1 link sekali klik** ke user:
       `https://github.com/AxelS27/alam-lain/compare/main...<branch>?expand=1`
       dan bilang: *"Modelnya sudah aman terkirim ke GitHub! Tinggal klik link ini lalu tekan tombol hijau **Create pull request** supaya Axel bisa langsung review & masukin ke Roblox."*

---

## Fase 3 — Setelah PR Di-Merge oleh Axel (Bersih-Bersih Otomatis)

Saat di sesi berikutnya kamu mendeteksi branch `entity/<nama>` sebelumnya sudah ter-merge ke `origin/main` (mis. `git branch --merged origin/main` memuat branch itu) dan working tree bersih:
- Pindah kembali ke `main` dan `git pull --ff-only origin main` supaya siap mulai entitas berikutnya dari state terbaru.

---

## Format Laporan ke User (Singkat & Ramah)

- **Saat awal sesi:**
  > *"Sudah kucek GitHub Axel — ada 2 update baru (cerita & daftar aset terbaru), sudah kusinkronkan ke komputermu. Aman, kita siap lanjut kerjain `<entity_id>`!"*
- **Saat selesai kirim:**
  > *"Beres! Model `<entity_id>` (`.fbx`/`.glb`, tekstur, preview, dan `manifest.json`) sudah aman ku-upload ke GitHub di branch `entity/<nama>`. Ini link PR-nya untuk di-review Axel: `<URL>`."*
