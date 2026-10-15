-- OFFLINE installation: all game/auth/db writers stopped, verified backup.
-- ENABLE_STARTER_FLOW defaults OFF and requires material storage.
USE player;
CREATE TABLE account_starter_reward (
 account_id INT UNSIGNED NOT NULL PRIMARY KEY,
 player_id INT UNSIGNED NOT NULL DEFAULT 0,
 yang INT UNSIGNED NOT NULL DEFAULT 0,
 dust SMALLINT UNSIGNED NOT NULL DEFAULT 0,
 claimed_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
 CHECK(account_id>0)
) ENGINE=InnoDB;
-- Existing accounts are not eligible for the new first-account reward.
INSERT INTO account_starter_reward(account_id) SELECT id FROM account.account;
-- Retire the new tutorial for existing characters, including level-one alts.
INSERT INTO quest(dwPID,szName,szState,lValue)
 SELECT id,'new_player_guide','guide_done',1 FROM player
 ON DUPLICATE KEY UPDATE lValue=1;
DELIMITER $$
CREATE PROCEDURE m2dev_claim_starter(IN aid INT UNSIGNED, IN pid INT UNSIGNED)
claim: BEGIN
 DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;
 -- Invalid identity is a normal ineligible request, never a login error.
 IF aid IS NULL OR aid=0 THEN SELECT 0 AS granted; LEAVE claim; END IF;
 START TRANSACTION;
 -- Account first; no snapshot read may precede this shared storage lock.
 INSERT INTO material_storage_account VALUES(aid) ON DUPLICATE KEY UPDATE account_id=aid;
 IF EXISTS(SELECT 1 FROM account_starter_reward WHERE account_id=aid) THEN
  COMMIT; SELECT 0 AS granted; LEAVE claim;
 END IF;
 -- Retire the entitlement before eligibility checks, including imported/GM-levelled
 -- characters. An ineligible first login must remain loadable and never pay an alt.
 INSERT INTO account_starter_reward(account_id) VALUES(aid);
 IF ROW_COUNT()<>1 THEN COMMIT; SELECT 0 AS granted; LEAVE claim; END IF;
 IF pid IS NULL OR pid=0 OR NOT EXISTS(SELECT 1 FROM account.account WHERE id=aid)
    OR NOT EXISTS(SELECT 1 FROM player WHERE id=pid AND account_id=aid AND level=1 AND playtime=0) THEN
  COMMIT; SELECT 0 AS granted; LEAVE claim;
 END IF;
 UPDATE player SET gold=gold+700000
  WHERE id=pid AND account_id=aid AND level=1 AND playtime=0 AND gold<=1999300000;
 IF ROW_COUNT()<>1 THEN COMMIT; SELECT 0 AS granted; LEAVE claim; END IF;
 UPDATE account_starter_reward SET player_id=pid,yang=700000,dust=150 WHERE account_id=aid;
 IF ROW_COUNT()<>1 THEN ROLLBACK; SELECT 0 AS granted; LEAVE claim; END IF;
 INSERT INTO material_storage_balance(account_id,vnum,amount) VALUES(aid,59000,150)
 ON DUPLICATE KEY UPDATE amount=amount+150;
 COMMIT;
 SELECT 1 AS granted;
END$$
DELIMITER ;
