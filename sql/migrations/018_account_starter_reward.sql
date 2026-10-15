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
 IF aid IS NULL OR pid IS NULL OR aid=0 OR pid=0 THEN
  SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Invalid starter identity';
 END IF;
 START TRANSACTION;
 -- Account first; no snapshot read may precede this shared storage lock.
 INSERT INTO material_storage_account VALUES(aid) ON DUPLICATE KEY UPDATE account_id=aid;
 IF EXISTS(SELECT 1 FROM account_starter_reward WHERE account_id=aid) THEN
  COMMIT; SELECT 0 AS granted; LEAVE claim;
 END IF;
 IF NOT EXISTS(SELECT 1 FROM account.account WHERE id=aid)
    OR NOT EXISTS(SELECT 1 FROM player WHERE id=pid AND account_id=aid AND level=1 AND playtime=0) THEN
  SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Starter ownership or first login rejected';
 END IF;
 INSERT INTO account_starter_reward(account_id,player_id,yang,dust) VALUES(aid,pid,700000,150);
 IF ROW_COUNT()<>1 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Starter reservation failed'; END IF;
 UPDATE player SET gold=gold+700000 WHERE id=pid AND account_id=aid AND gold<=1999300000;
 IF ROW_COUNT()<>1 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Starter gold update failed'; END IF;
 INSERT INTO material_storage_balance(account_id,vnum,amount) VALUES(aid,59000,150)
 ON DUPLICATE KEY UPDATE amount=amount+150;
 COMMIT;
 SELECT 1 AS granted;
END$$
DELIMITER ;
