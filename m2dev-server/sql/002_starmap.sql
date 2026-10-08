-- M2DEV Migration 002: Star Map (Yıldız Haritası) System
-- Adds mastery level, mastery exp, and constellation tree bitset data to player table

USE player;

ALTER TABLE player.player
    ADD COLUMN mastery_level SMALLINT UNSIGNED NOT NULL DEFAULT 0,
    ADD COLUMN mastery_exp INT UNSIGNED NOT NULL DEFAULT 0,
    ADD COLUMN starmap VARBINARY(160) NOT NULL DEFAULT '';

ALTER TABLE player.player_deleted
    ADD COLUMN mastery_level SMALLINT UNSIGNED NOT NULL DEFAULT 0,
    ADD COLUMN mastery_exp INT UNSIGNED NOT NULL DEFAULT 0,
    ADD COLUMN starmap VARBINARY(160) NOT NULL DEFAULT '';
