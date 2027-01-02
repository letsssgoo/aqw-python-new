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

## Pending: story counterpart belum ada di Python

- [ ] `4361` Mind Games -> `bot/daily/lord_of_order.py` belum bisa preflight. Story Skua: `Story/QueenofMonsters/Extra/LivingDungeon.cs::LivingDungeonStory` atau `Story/Summer2015AdventureMap/CoreSummer.cs::LivingDungeon`.
- [ ] `3824` Defeat Alteon -> `bot/nation/core_nation.py::assisting_drudgen` belum bisa preflight. Story Skua: `Story/LordsofChaos/Core13LoC.cs::Extra` (`complete13loc(with_extras=True)` belum mem-port `Extra`).
- [ ] `4055` Light the Flame -> `bot/nation/various/void_spartan.py` dan alur `prime_fiend_shard.py::get_spartan` belum bisa preflight. Story Skua: `Story/Fireisland/CoreFireisland.cs::Embersea`.
- [ ] `2060` Fives Times the Fury -> `bot/LR/core_lr.py` belum bisa preflight. Story Skua: `Story/Doomwood/CoreDoomwood.cs::NecropolisDungeon`.
- [ ] `4614` Act 5 Complete -> `bot/LR/core_lr.py` dan `bot/dragon_of_time/dragon_of_time.py::quest_1_ancient_secrets` belum bisa preflight. Story Skua: `Story/CruxShip.cs::StoryLine`.
- [ ] `899` Tracking Down Nythera -> `bot/dragon_of_time/dragon_of_time.py::quest_2` belum bisa preflight. Story Skua: `Story/NytheraSaga.cs::BlindingSnow`.
- [ ] `6000` Argo's Not Stopping Us! -> alur `GetMysteriousEgg` di `bot/dragon_of_time/dragon_of_time.py::quest_9_heros_heartbeat` belum bisa preflight. Story Skua: `Story/7DeadlyDragons/Core7DD.cs::Envy`.
- [ ] `5807` Clear the Treeants -> `bot/enhancements/absolution.py` belum bisa preflight. Story Skua: `Story/QueenofMonsters/CoreQOM.cs::TheDestroyer` (quest akhir `5847`).
- [ ] `8564` Place the Lure -> `bot/story/hollowborn/CoreHollowborn.py::Shadowrealm` belum lengkap sampai quest `9788`; story Skua: `Story/Legion/DageRecruit.cs` / `Story/Legion/DarkWarLegionandNation.cs`.
- [ ] `9986` Isa, Reversed - Realized -> bagian `DawnSanctum` di `Story/Hollowborn/CoreHollowbornStory.cs` belum diporting ke `bot/story/hollowborn/CoreHollowborn.py`.

## Catatan

- Ultra sengaja tidak disentuh sesuai permintaan; perubahan preflight ultra sebelumnya sudah dibatalkan.
- `CoreBots.Join` masih memakai bypass client-slot (`2621`, `8776`, `4361`, `SimpleQuestBypass`) yang belum dimodelkan di `core/command.py::join_map`; ini bukan story prerequisite biasa, perlu diputuskan terpisah kalau mau diikuti.
- `CoreBLOD.cs` memanggil `UpdateQuest(4614)` di `BasicWK` dan `UpdateQuest(999)` di `UltimateWK`; kedua fungsi itu belum diporting ke `bot/core_blod.py`.
- `UpdateQuest(9/10, 159)` dan `UpdateQuest(chaosProgress, 182)` di DragonOfTime adalah bypass client-slot, bukan story.
