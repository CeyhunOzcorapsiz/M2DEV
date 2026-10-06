-- M2DEV Migration 004: Offline shop fixes
-- Stores all 7 attributes (5 normal + 2 rare), makes attribute types unsigned
-- and indexes vnum for the market search.

USE player;

ALTER TABLE player.offline_shop_item
    ADD COLUMN IF NOT EXISTS attr_type5 TINYINT UNSIGNED NOT NULL DEFAULT 0 AFTER attr_value4,
    ADD COLUMN IF NOT EXISTS attr_value5 SMALLINT NOT NULL DEFAULT 0 AFTER attr_type5,
    ADD COLUMN IF NOT EXISTS attr_type6 TINYINT UNSIGNED NOT NULL DEFAULT 0 AFTER attr_value5,
    ADD COLUMN IF NOT EXISTS attr_value6 SMALLINT NOT NULL DEFAULT 0 AFTER attr_type6;

ALTER TABLE player.offline_shop_item
    MODIFY attr_type0 TINYINT UNSIGNED NOT NULL DEFAULT 0,
    MODIFY attr_type1 TINYINT UNSIGNED NOT NULL DEFAULT 0,
    MODIFY attr_type2 TINYINT UNSIGNED NOT NULL DEFAULT 0,
    MODIFY attr_type3 TINYINT UNSIGNED NOT NULL DEFAULT 0,
    MODIFY attr_type4 TINYINT UNSIGNED NOT NULL DEFAULT 0;

CREATE INDEX IF NOT EXISTS idx_offline_shop_item_vnum ON player.offline_shop_item (vnum);
