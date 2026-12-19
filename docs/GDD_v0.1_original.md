# Game Design Document (GDD) — Proyek Game Roguelite Android (Draft v0.1)

> **Catatan untuk AI / Kolaborator (Hermes & Antigravity):**
> Dokumen ini adalah draf awal (*living document*) untuk game Android 2D pertama yang dikembangkan secara solo dengan bantuan AI. Fokus utamanya adalah menjaga ruang lingkup tetap kecil, realistis, dan cepat mencapai versi yang bisa dimainkan (*playable prototype*) di Godot 4.7.2 sebelum memperluas fitur.

---

## 1. Ringkasan Proyek

| Atribut | Detail |
| :--- | :--- |
| **Judul Sementara** | *(Belum ditentukan — silakan brainstorm di Hermes)* |
| **Genre** | 2D Top-Down Roguelite Action (*Survivor-like*) |
| **Platform Target** | Android (diuji langsung di perangkat fisik via USB) |
| **Orientasi Layar** | Vertical / Portrait (`9:16`, target resolusi referensi `720x1280` atau `1080x1920`) |
| **Engine & Bahasa** | **Godot 4.7.2 Stable** (**GDScript**) |
| **Mode Main** | Single-player, Offline, Sesi Singkat (3–10 menit per run) |
| **Referensi Visual** | `concept/key_visual.jpg` |

---

## 2. Konsep Inti & Core Gameplay Loop

Pemain mengendalikan satu karakter utama dari sudut pandang *top-down* di dalam arena yang dipenuhi gelombang musuh. Permainan dimulai sangat sederhana: karakter hanya memiliki **1 senjata proyektil dasar**. Setiap kali musuh dikalahkan, musuh menjatuhkan **XP Gem**. Saat XP penuh dan karakter naik level, permainan berhenti sejenak (*pause*) dan pemain memilih **1 dari 3 kartu upgrade** untuk memperkuat serangan, proyektil, atau menambah senjata pelindung yang memutari karakter.

### Core Loop
1. **Gerak & Hindar**: Pemain menggerakkan karakter dengan 1 jempol untuk menghindari kerumunan musuh.
2. **Serang Otomatis**: Karakter otomatis menembakkan proyektil ke arah musuh terdekat (ditambah serangan senjata orbit jika sudah dibuka).
3. **Kumpulkan XP**: Musuh yang kalah menjatuhkan *XP Gem*; pemain mendekat untuk memungutnya (dengan efek magnet jarak pendek).
4. **Level Up & Build**: Saat bar XP penuh, muncul 3 pilihan upgrade acak (upgrade senjata, upgrade proyektil, senjata orbit, atau pasif karakter).
5. **Eskalasi**: Gelombang musuh semakin ramai dan kuat seiring berjalannya waktu hingga pemain bertahan sampai akhir run atau kalah (*Game Over*).

---

## 3. Kontrol & Antarmuka (UI/HUD)

Dirancang khusus agar nyaman dimainkan **satu tangan (portrait)** di layar HP Android:

- **Kontrol Pergerakan**: *Virtual Joystick* semi-transparan di area bawah layar (idealnya *floating joystick* yang muncul di posisi sentuhan jari agar jempol lebih nyaman).
- **Kontrol Serangan**: *Auto-aim* & *Auto-fire* (pemain fokus pada *positioning* dan menghindar).
- **HUD Atas (Minimalis, tidak menghalangi area tempur)**:
  - **XP Bar**: Memanjang di bagian paling atas layar.
  - **Indikator Level**: Contoh `LV 4` di kiri atas.
  - **Timer Bertahan Hidup**: Contoh `02:15` di tengah atas.
  - **Kill Counter & Tombol Pause**: Di kanan atas.
- **HUD Dunia (*In-World*)**:
  - Bar HP kecil (dan bar shield jika ada) tepat di atas kepala karakter utama.
  - Bar HP mini di atas musuh yang sudah terkena damage.
  - Efek visual kilatan/percikan saat proyektil mengenai musuh (*hit feedback*).

---

## 4. Sistem Senjata & Progresi Level-Up

Saat memulai permainan (*Level 1*), pemain hanya memiliki **1 senjata proyektil utama**. Setiap naik level, pemain memilih 1 dari 3 kartu upgrade yang terbagi ke dalam beberapa kategori:

### A. Upgrade Senjata Utama
- **Damage Up**: Meningkatkan damage proyektil utama.
- **Fire Rate Up**: Mempercepat jeda tembakan.
- **Range / Projectile Speed**: Proyektil meluncur lebih cepat dan menjangkau lebih jauh.

### B. Upgrade Proyektil
- **Multi-Shot (+1 Projectile)**: Menembakkan beberapa peluru sekaligus (pola menyebar / paralel).
- **Piercing**: Proyektil bisa menembus 1 atau lebih musuh.
- **Ricochet / Split** *(opsional fase lanjut)*: Peluru memantul ke musuh lain atau pecah saat mengenai target.

### C. Senjata Orbit / Pelindung (Signature Upgrade)
- **Orbiting Blades / Swords**: Pedang atau bilah energi yang berputar mengelilingi karakter utama, memberikan damage dan mendorong balik (*knockback*) musuh yang mendekat.
- Jalur upgrade senjata orbit:
  - Tambah jumlah bilah/pedang (1 → 2 → 3 → dst.)
  - Tambah kecepatan putar
  - Tambah damage / radius orbit

### D. Upgrade Karakter (Pasif — Opsional untuk Variasi)
- **Move Speed Up**: Karakter berlari lebih lincah.
- **Max HP & Heal**: Menambah darah maksimum sekaligus memulihkan sebagian HP.
- **XP Magnet**: Memperluas jarak sedot *XP Gem*.

---

## 5. Arah Visual & Audio

Mengacu pada `concept/key_visual.jpg`:
- **Gaya Visual**: 2D *stylized* dengan siluet tegas dan kontras tinggi (mudah dibaca di layar HP kecil dan ringan di-render di Android).
- **Palet Warna**:
  - **Latar Arena**: Gelap & netral (contoh: lantai batu dungeon berlumut gelap dengan tekstur halus) agar tidak mengganggu mata.
  - **Elemen Aksi**: Cerah & menyala (*glowing*) — proyektil biru-cyan/emas, senjata orbit bercahaya biru-putih, *XP Gem* hijau/cyan terang.
  - **Musuh**: Warna kontras (ungu gelap/merah menyala/putih tulang) agar mudah dibedakan dari lantai dan proyektil.
- **Audio (Fase Polish)**:
  - SFX tembakan ringan (tidak memekakkan saat *fire rate* cepat), suara *hit*, suara *pick up* XP gem (dengan *pitch* sedikit naik beruntun), suara *level up*, dan BGM latar yang enerjik tapi tidak mengganggu.

---

## 6. Rancangan Musuh & Gelombang (Awal)

Untuk menjaga lingkup tetap sederhana di awal, cukup mulai dengan **3 tipe musuh**:
1. **Slime (Chaser Lambat)**: HP rendah, bergerak lambat, muncul dalam jumlah banyak sejak awal.
2. **Imp (Fast Runner)**: HP rendah-sedang, bergerak lebih cepat untuk memaksa pemain terus berpindah tempat.
3. **Skeleton (Bruiser)**: HP lebih tebal, mulai muncul setelah beberapa menit untuk menguji *damage* build pemain.
4. *(Fase Lanjut)* **Mini-Boss / Boss**: Muncul di menit tertentu (misal menit ke-3 atau ke-5) dengan HP besar dan drop hadiah khusus.

---

## 7. Arsitektur Modular Godot 4 (Rencana Teknis)

Agar mudah dikembangkan secara bertahap bersama AI:
- `Player` (`CharacterBody2D`): Pergerakan, HP, area magnet XP, node container untuk senjata.
- `WeaponProjectile`: Timer tembak, pencarian musuh terdekat, spawn `Projectile`.
- `OrbitWeapon`: Node pivot yang berputar konstan di sekitar `Player`, menampung beberapa `OrbitBlade` (`Area2D`).
- `Enemy` (`CharacterBody2D`): Bergerak menuju `Player`, menerima damage, menjatuhkan `XPGem` saat mati.
- `EnemySpawner`: Mengatur jadwal spawn musuh di luar batas layar kamera sesuai timer.
- `UpgradeManager`: Mengelola daftar *Resource* upgrade, memilih 3 kartu acak saat level up, dan menerapkan efeknya ke `Player`/senjata.
- `HUD` (`CanvasLayer`): XP bar, timer, kill count, virtual joystick, dan popup pilihan 3 kartu Level Up.

---

## 8. Roadmap Pengembangan Bertahap

### Fase 1 — Prototipe Inti (MVP v0.1, Target di Mac dulu)
- [ ] Setup project Godot 4.7.2 (Portrait `720x1280`, stretch mode `canvas_items`, *Emulate Touch From Mouse*).
- [ ] Karakter bisa digerakkan dengan *virtual joystick* di arena sederhana.
- [ ] 1 senjata proyektil dasar (*auto-aim* & *auto-fire*).
- [ ] 1 tipe musuh yang mengejar karakter + bisa kalah & drop *XP Gem*.
- [ ] Sistem Level Up dasar + popup pilih 3 upgrade (minimal: *Fire Rate*, *Multi-Shot*, *Orbit Blade*).
- [ ] Layar *Game Over* + tombol *Restart*.

### Fase 2 — Tes di HP Android (v0.2)
- [ ] Install OpenJDK 17 + Android SDK Command-Line Tools (hemat storage).
- [ ] Download Godot 4.7.2 Export Templates & konfigurasi export Android.
- [ ] Build & tes langsung di HP Android via USB untuk cek *feel* kontrol jempol, ukuran UI, dan FPS.

### Fase 3 — Konten & Polish (v0.3)
- [ ] Tambah 2 tipe musuh lagi + sistem *wave scaling* berbasis timer.
- [ ] Tambah variasi upgrade proyektil (pierce, damage, orbit speed/count) & pasif.
- [ ] Ganti placeholder dengan aset 2D final + efek partikel, *screen shake* halus, dan SFX/BGM.
- [ ] Balancing durasi run & kurva kesulitan.

---

## 9. Daftar Topik untuk Didiskusikan / Dimatangkan di Hermes

Silakan gunakan bagian ini sebagai panduan diskusi dengan Hermes Agent untuk melengkapi GDD v0.2:
1. **Identitas & Tema Game**: Judul game, karakter utama (mage, ranger, knight, atau tema sci-fi/cyberpunk?), dan bentuk senjata orbit (pedang panjang, shuriken/chakram, atau perisai energi?).
2. **Struktur Arena**: Arena **terbatas** (ruangan dungeon berdinding seperti di key visual) atau **tak terbatas (*infinite scrolling*)**?
3. **Kondisi Menang / Durasi Run**: Target bertahan hidup berapa menit untuk menang (misal 5 menit + lawan Boss), atau murni *endless high score*?
4. **Daftar Final Upgrade MVP (6–8 Upgrade)**: Menentukan nama, ikon, efek tiap level (Lv 1–5), dan angka *balancing* awal (HP, damage, XP dibutuhkan per level).
5. **Meta-Progression (Opsional)**: Setelah mati, apakah murni reset dari nol, atau ada koin untuk upgrade permanen di menu utama?
