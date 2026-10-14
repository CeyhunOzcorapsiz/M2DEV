-- Efsun inceltme budget (Revizyon 07, K4/K14). Install only; ENABLE_ATTR_REFINE defaults OFF.
-- One row per item that was refined at least once; the game increments it after the costs were taken.
USE player;
CREATE TABLE IF NOT EXISTS item_refine_budget (
 item_id INT UNSIGNED NOT NULL PRIMARY KEY,
 used TINYINT UNSIGNED NOT NULL DEFAULT 0,
 CONSTRAINT item_refine_budget_valid CHECK(item_id>0 AND used<=10)
) ENGINE=InnoDB;
