-- Hüner Damgaları (Revizyon 06, K12/K21). Install only; ENABLE_SKILL_MARKS defaults OFF.
-- One row per marked attack skill; choices packs 2 bits per stage (0 none, 1 A, 2 B) for 3 stages.
-- The game writes an idempotent upsert after the draft/ink/yang are taken in the same server tick.
USE player;
CREATE TABLE IF NOT EXISTS player_skill_mark (
 player_id INT UNSIGNED NOT NULL,
 skill_vnum TINYINT UNSIGNED NOT NULL,
 choices TINYINT UNSIGNED NOT NULL,
 updated_at INT UNSIGNED NOT NULL DEFAULT 0,
 PRIMARY KEY(player_id,skill_vnum),
 CONSTRAINT player_skill_mark_valid CHECK(player_id>0 AND skill_vnum>0 AND choices<64
  AND (choices&3)<=2 AND ((choices>>2)&3)<=2 AND ((choices>>4)&3)<=2)
) ENGINE=InnoDB;
