-- Hatıralar (Revizyon 05, K10/K22). Install only; ENABLE_MEMORIES defaults OFF.
-- Account-wide collection: one row per unlocked boss family; tier 1 Normal, 2 Usta, 3 Efsane (only rises).
USE player;
CREATE TABLE IF NOT EXISTS account_memory (
 account_id INT UNSIGNED NOT NULL,
 memory_id TINYINT UNSIGNED NOT NULL,
 tier TINYINT UNSIGNED NOT NULL,
 unlocked_at INT UNSIGNED NOT NULL DEFAULT 0,
 PRIMARY KEY(account_id,memory_id),
 CONSTRAINT account_memory_valid CHECK(account_id>0 AND memory_id<16 AND tier BETWEEN 1 AND 3)
) ENGINE=InnoDB;
