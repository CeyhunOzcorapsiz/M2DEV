-- OFFLINE maintenance: verified backup, all game/auth/db writers stopped.
-- K20 (#36): retired Dragon Soul (DS) items become Seal Dust (vnum 59000) in the
-- owner's account-wide Material Storage balance. One ledger row per item ID makes
-- the conversion idempotent; original rows are archived, never discarded.
-- Dust per item = base[grade] * (step+1) * (4+strength) DIV 4 * count, base = 1/3/8/20/50.
USE player;
CREATE TABLE ds_conversion_log (
 item_id INT UNSIGNED NOT NULL PRIMARY KEY,
 account_id INT UNSIGNED NOT NULL, owner_id INT UNSIGNED NOT NULL,
 vnum INT UNSIGNED NOT NULL, `window` VARCHAR(32) NOT NULL, pos SMALLINT UNSIGNED NOT NULL,
 `count` INT UNSIGNED NOT NULL, dust INT UNSIGNED NOT NULL,
 converted_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
 KEY idx_ds_conversion_account(account_id),
 CHECK(account_id>0 AND dust>0)
) ENGINE=InnoDB;
CREATE TABLE retired_ds_item LIKE item;
ALTER TABLE retired_ds_item MODIFY id INT UNSIGNED NOT NULL;
DELIMITER //
CREATE FUNCTION m2dev_ds_dust(ds_vnum INT UNSIGNED, ds_count INT UNSIGNED)
RETURNS INT UNSIGNED DETERMINISTIC NO SQL SQL SECURITY INVOKER
BEGIN
 DECLARE grade INT DEFAULT (ds_vnum DIV 1000) MOD 10;
 DECLARE step INT DEFAULT (ds_vnum DIV 100) MOD 10;
 DECLARE strength INT DEFAULT (ds_vnum DIV 10) MOD 10;
 DECLARE base INT DEFAULT ELT(LEAST(grade,4)+1,1,3,8,20,50);
 RETURN (base*(LEAST(step,4)+1)*(4+LEAST(strength,6)) DIV 4)*GREATEST(ds_count,1);
END//
CREATE PROCEDURE m2dev_convert_dragon_souls()
SQL SECURITY INVOKER
BEGIN
 DECLARE converted BIGINT DEFAULT 0;
 DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; DROP TEMPORARY TABLE IF EXISTS ds_pending; RESIGNAL; END;
 DROP TEMPORARY TABLE IF EXISTS ds_pending;
 START TRANSACTION;
 -- Account: SAFEBOX/MALL rows are owned by the account, every other window by a character.
 CREATE TEMPORARY TABLE ds_pending ENGINE=InnoDB AS
   SELECT i.id AS item_id,
          IF(i.`window` IN ('SAFEBOX','MALL'),i.owner_id,p.account_id) AS account_id,
          i.owner_id,i.vnum,CAST(i.`window` AS CHAR(32)) AS `window`,i.pos,i.`count`,m2dev_ds_dust(i.vnum,i.`count`) AS dust
   FROM item i LEFT JOIN player p ON p.id=i.owner_id
   WHERE i.vnum DIV 10000 BETWEEN 11 AND 16
     AND NOT EXISTS(SELECT 1 FROM ds_conversion_log l WHERE l.item_id=i.id);
 -- Rows whose owner cannot be resolved (deleted character) stay untouched for a manual audit.
 DELETE FROM ds_pending WHERE account_id IS NULL OR account_id=0;
 SELECT COUNT(*) INTO converted FROM ds_pending;
 IF converted>0 THEN
   INSERT INTO ds_conversion_log(item_id,account_id,owner_id,vnum,`window`,pos,`count`,dust)
     SELECT item_id,account_id,owner_id,vnum,`window`,pos,`count`,dust FROM ds_pending;
   IF ROW_COUNT()<>converted THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='DS ledger row mismatch'; END IF;
   INSERT INTO retired_ds_item SELECT i.* FROM item i JOIN ds_pending d ON d.item_id=i.id;
   IF ROW_COUNT()<>converted THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='DS archive row mismatch'; END IF;
   -- The uint32 balance CHECK aborts the whole conversion instead of truncating a credit.
   INSERT INTO material_storage_balance(account_id,vnum,amount)
     SELECT account_id,59000,SUM(dust) FROM ds_pending GROUP BY account_id
     ON DUPLICATE KEY UPDATE amount=amount+VALUES(amount);
   DELETE i FROM item i JOIN ds_pending d ON d.item_id=i.id;
   IF ROW_COUNT()<>converted THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='DS source delete mismatch'; END IF;
 END IF;
 COMMIT;
 DROP TEMPORARY TABLE IF EXISTS ds_pending;
 SELECT converted AS converted_items;
END//
DELIMITER ;
CALL m2dev_convert_dragon_souls();
