# Game Design Document (GDD v0.2) — Android Vertical Top-Down Roguelite (*Expanded Arena*)

> [!NOTE]
> Dokumen ini adalah pembaruan dari GDD v0.1 dengan fokus pada **perluasan area bermain (*wide explorable arena*)**, sistem **kamera bergerak (*scrolling Camera2D*)**, serta integrasi *landmark* dan objektif eksplorasi agar pemain aktif berkeliling map. Siap dibawa ke Hermes untuk pematangan *balancing* & konten, lalu dibangun di **Godot 4.7.2**.

---

## 1. Ringkasan Proyek

| Atribut | Detail |
| :--- | :--- |
| **Judul Sementara** | *(Belum ditentukan — tentukan di Hermes)* |
| **Genre** | 2D Top-Down Roguelite Action (*Survivor-like*) |
| **Platform Target** | Android (diuji langsung di perangkat fisik via USB) |
| **Orientasi Layar** | Vertical / Portrait (`9:16`, resolusi referensi `720×1280` atau `1080×1920`) |
| **Engine & Bahasa** | **Godot 4.7.2 Stable** (**GDScript**) |
| **Mode Main** | Single-player, Offline, Sesi Singkat (3–10 menit per run) |
| **Skala Area** | **Arena Luas (~4×4 ukuran layar HP)** dengan kamera mengikuti karakter (*Camera2D*) |

---

## 2. Core Gameplay Loop & Eksplorasi Area Luas

Pemain mengendalikan karakter utama dalam sudut pandang *top-down* di sebuah arena reruntuhan kuno yang luas. Berbeda dari ruang sempit 1 layar, pemain bebas berlari ke segala arah (360°), memanfaatkan *obstacle* (pilar/obelisk) untuk memutar dan mengurai kerumunan musuh (*kiting*), serta menjelajahi sudut arena untuk mencari peti harta atau *shrine*.

### Core Loop
1. **Jelajah & Kiting**: Gerakkan karakter 1 tangan melintasi arena terbuka, manfaatkan pilar/ruang kosong untuk menghindari kepungan 360°.
2. **Serang Otomatis**: Dimulai dari **1 senjata proyektil dasar** (*auto-aim* & *auto-fire* ke musuh terdekat).
3. **Kumpulkan XP Gem**: Musuh yang kalah menjatuhkan *XP Gem* (membentuk jejak di belakang rute lari pemain) dan tersedot lewat radius magnet.
4. **Level Up & Build**: Saat XP bar penuh, permainan *pause* dan muncul **3 pilihan kartu upgrade** (upgrade senjata utama, upgrade proyektil, senjata orbit pelindung, atau pasif karakter).
5. **Objektif Map & Eskalasi**: Di sela bertahan hidup, pemain terdorong bergerak menuju **Treasure Chest**, **Mana Shrine**, atau **Mini-Boss** yang ditunjukkan oleh *off-screen indicator* di tepi layar.

---

## 3. Referensi Visual & Konsep Area Luas

### A. Early-Run: Area Terbuka Tanpa Tembok Pinggir Layar
Lantai batu dan rumput berlumut menyambung bebas ke 4 arah dengan kamera lebih *zoom out* (~25% lebih lega) supaya kepungan musuh dari segala arah terbaca jelas.

![Open Arena Early-Run](/Users/fikranakbar/.gemini/antigravity/brain/1b235493-14db-4dfe-a1e9-947bd2afc8bd/open_arena_survivor_zoomed_out_9x16_1797617193770.jpg)

### B. Mid-Run: Tactical Kiting, Landmark & Off-Screen Indicator
Pemain berlari memutari *landmark* (obelisk rune) sambil menembakkan *multi-shot* dan dilindungi 4 bilah orbit. Di tepi layar muncul **indikator panah tengkorak** yang menunjuk ke arah Mini-Boss/objektif di luar layar, serta **peti emas** di area terbuka.

![Mid-Run Exploration & Kiting](/Users/fikranakbar/.gemini/antigravity/brain/1b235493-14db-4dfe-a1e9-947bd2afc8bd/gameplay_mockup_midrun_kiting_final_1797617182324.jpg)

### C. Peta Keseluruhan vs Ukuran Kamera HP (`9:16`)
Kotak biru cyan putus-putus memperlihatkan seberapa kecil area yang tampak di layar HP dibandingkan keseluruhan arena (~4×4 layar) yang bisa dijelajahi.

![Full Arena Map Overview](/Users/fikranakbar/.gemini/antigravity/brain/1b235493-14db-4dfe-a1e9-947bd2afc8bd/arena_topdown_map_overview_1797617150880.jpg)

---

## 4. Desain Dunia, Zona & Landmark Arena

Dengan memilih pendekatan **Large Bounded Arena (~4×4 layar)** yang dibatasi tembok benteng kuno di tepi terjauh, arena menjadi lebih berkarakter dan mudah diingat pemain:

| Zona / Landmark | Fungsi Gameplay |
| :--- | :--- |
| **Plaza Lingkaran Rune (Tengah)** | Titik *spawn* awal; area terbuka lebar tanpa banyak halangan untuk belajar gerak & kiting awal. |
| **Reruntuhan Pilar (Kiri Atas)** | *Obstacle* berkala yang bisa dipakai untuk memecah kerumunan musuh cepat (*Imp*). |
| **Mana Shrine / Fountain (Kanan Atas)** | Titik interaksi opsional — misal berdiri di dekatnya beberapa detik memberi *heal* atau *buff* sementara. |
| **Reruntuhan Patung & Chest (Kiri Bawah)** | Area berisiko dengan lorong agak sempit, tapi menyimpan **Treasure Chest** (hadiah upgrade/koin). |
| **Jembatan Batu & Anglo Api (Kanan Bawah)** | Jalur *chokepoint* strategis — sangat efektif saat pemain sudah punya proyektil *piercing* atau bilah orbit. |

> [!TIP]
> **Alternatif Infinite Map:** Jika nanti ingin mode *endless* tanpa tembok batas luar, konsep *tile* & *landmark* di atas juga bisa diubah menjadi *chunk* berulang secara prosedural. Untuk MVP v0.1–v0.2, **Large Bounded Arena (misal `2880×2880 px` atau `3200×3200 px`)** jauh lebih cepat dibangun, lebih mudah di-debug, dan terasa lebih "niat" secara desain level.

---

## 5. Kontrol, Kamera & HUD (Portrait 1 Tangan)

- **Kontrol**: *Floating Virtual Joystick* semi-transparan di separuh layar bawah + *Auto-aim & Auto-fire*.
- **Kamera (`Camera2D`)**:
  - Mengikuti karakter dengan *smoothing* halus (`position_smoothing_enabled = true`).
  - Zoom sedikit lebih keluar agar ruang pandang 360° nyaman untuk bereaksi di layar HP.
  - Dibatasi (`limit_left/right/top/bottom`) tepat pada batas tembok luar arena agar kamera tidak menampilkan area kosong di luar map.
- **HUD Minimalis**:
  - **Atas**: Full-width XP Bar, Badge Level (`LV 7`), Timer (`05:30`), Kill Counter (`418`), Tombol Pause.
  - **Tepi Layar (*Off-Screen Pointers*)**: Ikon panah mengambang di pinggir layar untuk menunjuk arah **Mini-Boss**, **Treasure Chest**, atau **Shrine** yang sedang berada di luar jangkauan kamera.
  - **In-World**: HP/Shield bar tipis di atas karakter, HP bar musuh saat terkena damage, *hit sparks*, dan jejak *XP Gem*.

---

## 6. Sistem Senjata, Upgrade & Musuh

### Kategori Upgrade Level-Up (Pilih 1 dari 3 Kartu)
1. **Senjata Utama**: *Damage Up*, *Fire Rate Up*, *Range / Projectile Speed*.
2. **Proyektil**: *Multi-Shot* (+peluru menyebar), *Piercing* (tembus musuh), *Ricochet / Split* (fase lanjut).
3. **Senjata Orbit / Pelindung**: Pedang/bilah berputar mengelilingi karakter (upgrade: jumlah bilah `1→2→3→4+`, kecepatan putar, radius orbit, damage & *knockback*).
4. **Pasif Karakter**: *Move Speed* (penting untuk jelajah map luas!), *Max HP / Regen*, *XP Magnet Radius*.

### Tipe Musuh Awal (3 Tier + Mini-Boss)
1. **Shadow Slime**: Lambat, HP rendah, muncul bergerombol.
2. **Horned Imp**: Cepat & agresif, memaksa pemain terus bergerak dan memakai pilar untuk *kiting*.
3. **Skeleton**: Lebih tebal, muncul di fase *mid-run* untuk menguji DPS build pemain.
4. **Mini-Boss (Fase Lanjut)**: Muncul di menit tertentu dengan penanda panah tengkorak di tepi layar; menjatuhkan peti upgrade besar.

---

## 7. Catatan Arsitektur Teknis Godot 4.7.2 (Untuk Area Luas)

- **`TileMapLayer` (Godot 4.3+)**: Pisahkan layer lantai (*Floor*), dekorasi lumut/retakan (*Decals*), dan *obstacle*/tembok (*Walls & Pillars* dengan *Physics Collision*).
- **`Camera2D` pada `Player`**: Atur *zoom* dan batas map (*limits*) sesuai ukuran arena.
- **`EnemySpawner` Berbasis Posisi Kamera**:
  - Musuh di-*spawn* di cincin tepat **di luar viewport kamera saat ini** (bukan di sudut map yang jauh) supaya pertempuran tetap padat di mana pun pemain berada.
  - Jika musuh tertinggal terlalu jauh di belakang pemain, *reposition* (pindahkan) mereka ke depan arah gerak pemain agar performa HP Android tetap ringan dan jumlah musuh tetap aktif.
- **`OffScreenIndicator` (`CanvasLayer`)**: Proyeksi posisi target (*Boss/Chest/Shrine*) terhadap `Rect2` kamera, lalu *clamp* ikon panah di pinggir layar saat target berada di luar pandangan.
- **Optimasi Android**: Gunakan *object pooling* (atau batas maksimum musuh & *XP Gem* di layar + penggabungan *XP Gem* jauh menjadi 1 gem bernilai besar) agar stabil 60 FPS di HP Android.

---

## 8. Roadmap Pengembangan Bertahap

1. **MVP v0.1 (Playable di Mac)**
   - Setup Godot 4.7.2 (`720×1280` portrait, *Emulate Touch From Mouse*).
   - Arena luas sederhana (misal `2400×2400`) + `Camera2D` mengikuti `Player` + beberapa pilar *obstacle* & batas luar.
   - *Virtual joystick*, 1 senjata proyektil *auto-aim*, 1 tipe musuh (*spawn* di luar kamera), *XP Gem*, & popup 3 upgrade (*Fire Rate*, *Multi-Shot*, *Orbit Blade*).
2. **Android Build v0.2 (Tes di HP via USB)**
   - Setup hemat storage: OpenJDK 17 + Android SDK Command-Line Tools + Godot 4.7.2 Export Templates.
   - Uji rasa kontrol jempol, tingkat zoom kamera di layar HP asli, dan kestabilan FPS.
3. **Konten & Eksplorasi v0.3**
   - Tambah 3 tipe musuh, *landmark* interaktif (**Treasure Chest** & **Mana Shrine**), *off-screen arrow indicator*, aset visual final, partikel, dan audio.

---

## 9. Poin Keputusan Selanjutnya (Untuk Diskusi di Hermes)

1. **Bounded Arena vs Infinite Map**: Fix pakai **Large Bounded Arena (~4×4 layar)** dengan 4 zona landmark seperti di *Map Overview*, atau mau mode *infinite*?
2. **Fungsi Landmark**: Apakah **Mana Shrine** memberi *heal* atau *buff* sementara? Dan apa isi **Treasure Chest** (langsung bonus 1–3 upgrade gratis atau koin)?
3. **Identitas & Durasi Run**: Judul game, tema final karakter, dan target durasi 1 run (misal 5 menit + Boss Akhir, atau *endless*).
4. **Tabel Balancing Awal**: Daftar 6–8 kartu upgrade MVP lengkap dengan nilai per level (Lv 1–5) dan kurva spawn musuh per menit.
