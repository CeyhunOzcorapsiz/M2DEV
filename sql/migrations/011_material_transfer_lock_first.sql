-- OFFLINE maintenance: verified backup, all game/auth/db writers stopped.
-- Replaces only the procedure; existing balances, items, journals and triggers stay intact.
-- Lock the account before any consistent read (MariaDB snapshot isolation).
USE player;
DROP PROCEDURE IF EXISTS m2dev_material_transfer;
DELIMITER //
CREATE PROCEDURE m2dev_material_transfer(IN aid INT UNSIGNED, IN pid INT UNSIGNED,
 IN token VARBINARY(16), IN operation TINYINT UNSIGNED, IN iid INT UNSIGNED,
 IN material INT UNSIGNED, IN quantity SMALLINT UNSIGNED, IN inventory_cell SMALLINT UNSIGNED)
SQL SECURITY INVOKER
transfer: BEGIN
 DECLARE result_code INT DEFAULT 0;
 DECLARE current_balance BIGINT UNSIGNED DEFAULT 0;
 DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;
 IF aid IS NULL OR pid IS NULL OR token IS NULL OR operation IS NULL OR iid IS NULL OR material IS NULL OR quantity IS NULL OR inventory_cell IS NULL
    OR aid=0 OR pid=0 OR OCTET_LENGTH(token)<>16 OR operation NOT IN (1,2)
    OR iid=0 OR material=0 OR quantity NOT BETWEEN 1 AND 200 OR inventory_cell>=180 THEN
   SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Invalid material request';
 END IF;
 START TRANSACTION;
 INSERT INTO material_storage_account VALUES(aid) ON DUPLICATE KEY UPDATE account_id=aid;
 IF NOT EXISTS(SELECT 1 FROM player WHERE id=pid AND account_id=aid) OR
    NOT EXISTS(SELECT 1 FROM inventory_layout WHERE id=1 AND pages=4) THEN
   ROLLBACK; SELECT 3 AS status,0 AS balance; LEAVE transfer;
 END IF;
 IF EXISTS(SELECT 1 FROM material_storage_operation WHERE account_id=aid AND nonce=token) THEN
   IF EXISTS(SELECT 1 FROM material_storage_operation WHERE account_id=aid AND nonce=token
      AND player_id=pid AND kind=operation AND item_id=iid AND vnum=material AND amount=quantity AND cell=inventory_cell) THEN
     COMMIT;
     SELECT status,balance FROM material_storage_operation WHERE account_id=aid AND nonce=token;
   ELSE
     ROLLBACK; SELECT 2 AS status,0 AS balance;
   END IF;
   LEAVE transfer;
 END IF;
 IF NOT EXISTS(SELECT 1 FROM material_storage_catalog WHERE vnum=material) THEN
   SET result_code=3;
 ELSE
   INSERT INTO material_storage_balance VALUES(aid,material,0) ON DUPLICATE KEY UPDATE vnum=material;
   SELECT amount INTO current_balance FROM material_storage_balance WHERE account_id=aid AND vnum=material FOR UPDATE;
   IF operation=1 THEN
     IF NOT EXISTS(SELECT 1 FROM item WHERE id=iid AND owner_id=pid AND `window`='INVENTORY'
        AND pos=inventory_cell AND vnum=material AND count=quantity
        AND socket0=0 AND socket1=0 AND socket2=0 AND socket3=0 AND socket4=0 AND socket5=0
        AND attrtype0=0 AND attrvalue0=0 AND attrtype1=0 AND attrvalue1=0 AND attrtype2=0 AND attrvalue2=0
        AND attrtype3=0 AND attrvalue3=0 AND attrtype4=0 AND attrvalue4=0 AND attrtype5=0 AND attrvalue5=0 AND attrtype6=0 AND attrvalue6=0) THEN
       SET result_code=3;
     ELSEIF current_balance>4294967295-quantity OR (current_balance=0 AND
        (SELECT COUNT(*) FROM material_storage_balance WHERE account_id=aid AND amount>0)>=512) THEN
       SET result_code=4;
     ELSE
       DELETE FROM item WHERE id=iid AND owner_id=pid AND `window`='INVENTORY' AND pos=inventory_cell AND count=quantity AND vnum=material
        AND socket0=0 AND socket1=0 AND socket2=0 AND socket3=0 AND socket4=0 AND socket5=0
        AND attrtype0=0 AND attrvalue0=0 AND attrtype1=0 AND attrvalue1=0 AND attrtype2=0 AND attrvalue2=0
        AND attrtype3=0 AND attrvalue3=0 AND attrtype4=0 AND attrvalue4=0 AND attrtype5=0 AND attrvalue5=0 AND attrtype6=0 AND attrvalue6=0;
       IF ROW_COUNT()<>1 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Deposit affected row mismatch'; END IF;
       INSERT INTO material_retired_item VALUES(iid,aid,pid,material,quantity,token);
       UPDATE material_storage_balance SET amount=amount+quantity WHERE account_id=aid AND vnum=material AND amount<=4294967295-quantity;
       IF ROW_COUNT()<>1 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Material credit lost'; END IF;
       SET current_balance=current_balance+quantity;
     END IF;
   ELSE
     IF current_balance<quantity THEN SET result_code=5;
     ELSEIF EXISTS(SELECT 1 FROM item WHERE id=iid) OR EXISTS(SELECT 1 FROM material_retired_item WHERE item_id=iid) THEN SET result_code=3;
     ELSEIF EXISTS(SELECT 1 FROM item i LEFT JOIN item_proto p ON p.vnum=i.vnum
        WHERE i.owner_id=pid AND i.`window`='INVENTORY' AND
        (i.pos=inventory_cell OR (i.pos<inventory_cell AND MOD(inventory_cell-i.pos,5)=0
          AND FLOOR(i.pos/45)=FLOOR(inventory_cell/45) AND inventory_cell-i.pos<COALESCE(p.size,9)*5))) THEN SET result_code=4;
     ELSE
       INSERT INTO item(id,owner_id,`window`,pos,count,vnum) VALUES(iid,pid,'INVENTORY',inventory_cell,quantity,material);
       IF ROW_COUNT()<>1 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Withdrawal insert lost'; END IF;
       UPDATE material_storage_balance SET amount=amount-quantity WHERE account_id=aid AND vnum=material AND amount>=quantity;
       IF ROW_COUNT()<>1 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Material debit lost'; END IF;
       SET current_balance=current_balance-quantity;
     END IF;
   END IF;
 END IF;
 INSERT INTO material_storage_operation VALUES(aid,token,pid,operation,iid,material,quantity,inventory_cell,result_code,current_balance);
 IF ROW_COUNT()<>1 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Material journal lost'; END IF;
 COMMIT;
 SELECT result_code AS status,current_balance AS balance;
END//
DELIMITER ;
