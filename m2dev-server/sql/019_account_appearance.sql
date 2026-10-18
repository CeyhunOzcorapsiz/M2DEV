-- Görünüm Arşivi (D5.1). Install only; ENABLE_WARDROBE defaults OFF.
-- Account-wide collection of body armour and weapon looks (refine chain +0 vnum). Collecting a
-- look never changes an item; the selected look per character is a quest flag (wd.body / wd.weapon).
USE player;
CREATE TABLE IF NOT EXISTS account_appearance (
 account_id INT UNSIGNED NOT NULL,
 vnum INT UNSIGNED NOT NULL,
 unlocked_at INT UNSIGNED NOT NULL DEFAULT 0,
 PRIMARY KEY(account_id,vnum),
 CONSTRAINT account_appearance_valid CHECK(account_id>0 AND vnum>0 AND vnum%10=0)
) ENGINE=InnoDB;
