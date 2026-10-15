# Retired producer regressions

CMake/CTest compiles selected actual production method bodies rather than copied versions. Effects outside the tested gates (DB packet sink, allocation, UI grid and award tail) use explicit doubles. This is not a live DB or a running game test.

The mount tests link the server's actual liblua and C++ pc.is_retired_item helper, then execute both actual upgrade blocks copied from training_mount.quest. They check item/material/socket side effects on retired and active targets, plus invalid numbers. The whole NPC event state machine is not simulated.

The data test reads vnums from the compiled production policy. It checks canonical reward/mob/SQL NPC shop data, byte-preserving pruning and alias/index handling, active quest literals, drop factory wiring and purchase cost ordering. It does not query the player's live DB. Owned persistent item reconstruction stays on the unchanged generic CreateItem path.

Production flags both on and off are exercised for the selected gates. Full game/db builds are a separate CI step; actual launch/syserr, owned-item relog/storage and real purchases/loot remain manual acceptance requirements in docs/tasks/u03-retired-item-sources.md.
