# Checklist mapping `UpdateQuest` / `QuestProgression`

Aturan:
- `UpdateQuest(quest_id)` pada script yang sudah diporting: cari story Skua yang menyelesaikan quest itu, lalu jalankan story tersebut sebagai preflight sebelum aksi target (pola Scion).
- `QuestProgression` internal story tidak perlu preflight tambahan kalau quest chain-nya sudah menjadi bagian script itu sendiri.
- `is_completed_before` sudah punya padanan di Python.
- Nama quest dicek dari `QuestData.json` (di-ignore, lokal) dan source Skua di `C:/Users/ACER/AppData/Roaming/Skua/Scripts`.
- Update checklist ini setiap item selesai.

## Selesai

- [x] `2814` Face Chaos Lord Lionfang! -> `bot/daily/lord_of_order.py` memanggil `core13loc.lionfang`.
- [x] `2215` Shatter It Just a Little Bit -> `bot/nation/core_nation.py::feed_the_fiend` memanggil `battle_under.battle_under_d`.
- [x] `597` Wolfwing Good End -> `bot/nation/various/the_game_of_gemstones.py` memanggil `core13loc.wolfwing`.
- [x] `3880` Defeat the 13th Lord of Chaos -> `bot/dragon_of_time/dragon_of_time.py::quest_9_heros_heartbeat` memanggil `core13loc.hero`.
- [x] `4361` Mind Games -> `bot/daily/lord_of_order.py` memanggil `living_dungeon.living_dungeon_story` (port `LivingDungeonStory`, 4348-4384).
- [x] `3824` Defeat Alteon -> `bot/nation/core_nation.py::assisting_drudgen` memanggil `core13loc.extra` (port `Core13LoC.Extra`, 3812-3824); `complete13loc(with_extras=True)` sekarang menjalankan `extra`.
- [x] `4055` Light the Flame -> `bot/nation/various/void_spartan.py` memanggil `fire_island.embersea` (port `CoreFireisland.Embersea`, 4054-4056); alur `prime_fiend_shard.py::get_spartan` ikut terbantu.
- [x] `5807` Clear the Treeants -> `bot/enhancements/absolution.py` memanggil `queen_of_monsters.the_destroyer.the_destroyer` (port `CoreQOM.TheDestroyer`, 5791-5847).
- [x] `2060` Fives Times the Fury -> `bot/LR/core_lr.py::revenant_spellscroll` memanggil `doomwood.necropolis_dungeon` (port `CoreDoomwood.NecropolisDungeon`, 2044-2061).
- [x] `8564` Place the Lure -> `bot/story/hollowborn/CoreHollowborn.py::Shadowrealm` sekarang lengkap sampai `9793` dan memanggil `legion.dage_recruit.dage_recruit` (port `Story/Legion/DageRecruit.cs`, 8556-8588) sebelum `9788`.
- [x] `9986` Isa, Reversed - Realized -> `bot/story/hollowborn/CoreHollowborn.py` sekarang mem-port `NeoTower` (9855-9864) dan `DawnSanctum` (9977-9986).
- [x] `6000` Argo's Not Stopping Us! -> `bot/dragon_of_time/dragon_of_time.py::quest_9_heros_heartbeat` memanggil `seven_deadly_dragons.envy` (port `Core7DD.Envy`, 5983-6005) sebelum hunt `Key of Envy`.
- [x] `4614` Act 5 Complete -> `bot/LR/core_lr.py::conquest_wreath` dan `bot/dragon_of_time/dragon_of_time.py::quest_1_ancient_secrets` memanggil `crux_ship.story_line` (port `Story/CruxShip.cs::StoryLine`, 4598-4614, termasuk cutscene dan packet 4601/4602).
- [x] `899` Tracking Down Nythera -> `bot/dragon_of_time/dragon_of_time.py::quest_2_train_yourself` memanggil `nythera_saga.do_all` (port `Northlands`, `KingCoal`, `Swallowed`, `BlindingSnow` 437-900, `Void` 901-904) sebelum hunt `Nythera's Patience`.

## Pending: story counterpart belum ada di Python

Tidak ada.

## Catatan

- Ultra sengaja tidak disentuh sesuai permintaan; perubahan preflight ultra sebelumnya sudah dibatalkan.
- `CoreBots.Join` masih memakai bypass client-slot (`2621`, `8776`, `4361`, `SimpleQuestBypass`) yang belum dimodelkan di `core/command.py::join_map`; ini bukan story prerequisite biasa, perlu diputuskan terpisah kalau mau diikuti.
- `CoreBLOD.cs` memanggil `UpdateQuest(4614)` di `BasicWK` dan `UpdateQuest(999)` di `UltimateWK`; kedua fungsi itu belum diporting ke `bot/core_blod.py`.
- `UpdateQuest(9/10, 159)` dan `UpdateQuest(chaosProgress, 182)` di DragonOfTime adalah bypass client-slot, bukan story.
