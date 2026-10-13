-- Offline maintenance, verified backup, all game/auth/db writers stopped.
-- Install only; ENABLE_ACCOUNT_STORAGE defaults OFF. Do not drop vault/journal for rollback.
USE player;
CREATE TABLE account_storage_catalog(vnum INT UNSIGNED NOT NULL PRIMARY KEY,size TINYINT UNSIGNED NOT NULL,CHECK(size BETWEEN 1 AND 3)) ENGINE=InnoDB;
CREATE TABLE account_storage_item LIKE item;
ALTER TABLE account_storage_item MODIFY id INT UNSIGNED NOT NULL,
 ADD account_id INT UNSIGNED NOT NULL, ADD slot SMALLINT UNSIGNED NOT NULL, ADD size TINYINT UNSIGNED NOT NULL,
 ADD UNIQUE KEY uq_account_storage_slot(account_id,slot), ADD CHECK(account_id>0 AND slot<180 AND size BETWEEN 1 AND 3);
CREATE TABLE account_storage_operation LIKE item;
ALTER TABLE account_storage_operation MODIFY id INT UNSIGNED NOT NULL, DROP PRIMARY KEY,
 ADD account_id INT UNSIGNED NOT NULL, ADD nonce VARBINARY(16) NOT NULL, ADD actor_id INT UNSIGNED NOT NULL,
 ADD kind TINYINT UNSIGNED NOT NULL, ADD cell SMALLINT UNSIGNED NOT NULL, ADD slot SMALLINT UNSIGNED NOT NULL DEFAULT 0,
 ADD size TINYINT UNSIGNED NOT NULL, ADD status TINYINT UNSIGNED NOT NULL DEFAULT 3,
 ADD intent_vnum INT UNSIGNED NOT NULL, ADD intent_count INT UNSIGNED NOT NULL,
 ADD PRIMARY KEY(account_id,nonce), ADD KEY idx_account_operation_item(id),
 ADD CHECK(account_id>0 AND actor_id>0 AND OCTET_LENGTH(nonce)=16 AND kind IN(1,2) AND cell<180 AND size BETWEEN 1 AND 3 AND status<=7);
DELIMITER //
CREATE TRIGGER account_storage_insert BEFORE INSERT ON item FOR EACH ROW
BEGIN
 IF EXISTS(SELECT 1 FROM account_storage_item WHERE id=NEW.id) THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Item held in account storage'; END IF;
END//
CREATE TRIGGER account_storage_update BEFORE UPDATE ON item FOR EACH ROW
BEGIN
 IF EXISTS(SELECT 1 FROM account_storage_item WHERE id IN(OLD.id,NEW.id)) THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Item held in account storage'; END IF;
END//
CREATE PROCEDURE m2dev_account_transfer(IN aid INT UNSIGNED,IN pid INT UNSIGNED,IN token VARBINARY(16),IN operation TINYINT UNSIGNED,
 IN iid INT UNSIGNED,IN item_vnum INT UNSIGNED,IN quantity INT UNSIGNED,IN item_size TINYINT UNSIGNED,IN inventory_cell SMALLINT UNSIGNED)
SQL SECURITY INVOKER
transfer: BEGIN
 DECLARE locked_id INT UNSIGNED DEFAULT 0;
 DECLARE target_slot SMALLINT UNSIGNED DEFAULT 0;
 DECLARE result_code INT DEFAULT 3;
 DECLARE CONTINUE HANDLER FOR NOT FOUND SET locked_id=0;
 DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;
 IF aid IS NULL OR pid IS NULL OR token IS NULL OR operation IS NULL OR iid IS NULL OR item_vnum IS NULL OR quantity IS NULL OR item_size IS NULL OR inventory_cell IS NULL
    OR aid=0 OR pid=0 OR OCTET_LENGTH(token)<>16 OR operation NOT IN(1,2) OR iid=0 OR item_vnum=0 OR quantity NOT BETWEEN 1 AND 200 OR item_size NOT BETWEEN 1 AND 3
    OR inventory_cell>=180 OR FLOOR(inventory_cell/45)<>FLOOR((inventory_cell+(item_size-1)*5)/45) THEN
   SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Invalid account storage request';
 END IF;
 START TRANSACTION;
 INSERT INTO material_storage_account VALUES(aid) ON DUPLICATE KEY UPDATE account_id=aid;
 IF EXISTS(SELECT 1 FROM account_storage_operation WHERE account_id=aid AND nonce=token) THEN
   IF EXISTS(SELECT 1 FROM account_storage_operation WHERE account_id=aid AND nonce=token AND actor_id=pid AND kind=operation AND id=iid AND intent_vnum=item_vnum AND intent_count=quantity AND size=item_size AND cell=inventory_cell) THEN
     COMMIT; SELECT status,id,vnum,count,slot,size,socket0,socket1,socket2,attrtype0,attrvalue0,attrtype1,attrvalue1,attrtype2,attrvalue2,attrtype3,attrvalue3,attrtype4,attrvalue4,attrtype5,attrvalue5,attrtype6,attrvalue6 FROM account_storage_operation WHERE account_id=aid AND nonce=token;
   ELSE
     ROLLBACK; SELECT 2 AS status,0 AS id,0 AS vnum,0 AS count,0 AS slot,0 AS size,0 AS socket0,0 AS socket1,0 AS socket2,0 AS attrtype0,0 AS attrvalue0,0 AS attrtype1,0 AS attrvalue1,0 AS attrtype2,0 AS attrvalue2,0 AS attrtype3,0 AS attrvalue3,0 AS attrtype4,0 AS attrvalue4,0 AS attrtype5,0 AS attrvalue5,0 AS attrtype6,0 AS attrvalue6;
   END IF; LEAVE transfer;
 END IF;
 INSERT INTO account_storage_operation(id,account_id,nonce,actor_id,kind,cell,size,intent_vnum,intent_count,vnum,count)
 VALUES(iid,aid,token,pid,operation,inventory_cell,item_size,item_vnum,quantity,item_vnum,quantity);
 IF ROW_COUNT()<>1 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Account journal insert lost'; END IF;
 IF EXISTS(SELECT 1 FROM player WHERE id=pid AND account_id=aid) AND EXISTS(SELECT 1 FROM inventory_layout WHERE id=1 AND pages=4)
    AND EXISTS(SELECT 1 FROM account_storage_catalog WHERE vnum=item_vnum AND size=item_size) THEN
   IF operation=1 THEN
     SELECT id INTO locked_id FROM item WHERE id=iid AND owner_id=pid AND window='INVENTORY' AND pos=inventory_cell AND vnum=item_vnum AND count=quantity FOR UPDATE;
     IF locked_id>0 THEN
       -- Find contiguous vertical cells without crossing a 45-cell page.
       SET target_slot=0;
       slot_search: WHILE target_slot<180 DO
         IF FLOOR(target_slot/45)=FLOOR((target_slot+(item_size-1)*5)/45)
           AND NOT EXISTS(SELECT 1 FROM account_storage_item WHERE account_id=aid AND FLOOR(slot/45)=FLOOR(target_slot/45) AND MOD(slot,5)=MOD(target_slot,5)
             AND slot<=target_slot+(item_size-1)*5 AND target_slot<=slot+(size-1)*5) THEN LEAVE slot_search; END IF;
         SET target_slot=target_slot+1;
       END WHILE;
       IF target_slot>=180 THEN SET result_code=4;
       ELSE
         INSERT INTO account_storage_item(`id`,`owner_id`,`window`,`pos`,`count`,`vnum`,`socket0`,`socket1`,`socket2`,`socket3`,`socket4`,`socket5`,`attrtype0`,`attrvalue0`,`attrtype1`,`attrvalue1`,`attrtype2`,`attrvalue2`,`attrtype3`,`attrvalue3`,`attrtype4`,`attrvalue4`,`attrtype5`,`attrvalue5`,`attrtype6`,`attrvalue6`,`ownership_revision`,account_id,slot,size) SELECT i.`id`,i.`owner_id`,i.`window`,i.`pos`,i.`count`,i.`vnum`,i.`socket0`,i.`socket1`,i.`socket2`,i.`socket3`,i.`socket4`,i.`socket5`,i.`attrtype0`,i.`attrvalue0`,i.`attrtype1`,i.`attrvalue1`,i.`attrtype2`,i.`attrvalue2`,i.`attrtype3`,i.`attrvalue3`,i.`attrtype4`,i.`attrvalue4`,i.`attrtype5`,i.`attrvalue5`,i.`attrtype6`,i.`attrvalue6`,i.`ownership_revision`,aid,target_slot,item_size FROM item i WHERE i.id=iid;
         IF ROW_COUNT()<>1 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Account escrow insert lost'; END IF;
         DELETE FROM item WHERE id=iid AND owner_id=pid AND window='INVENTORY' AND pos=inventory_cell AND count=quantity AND vnum=item_vnum;
         IF ROW_COUNT()<>1 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Account source delete lost'; END IF;
         UPDATE account_storage_item SET ownership_revision=ownership_revision+1 WHERE id=iid;
         SET result_code=0;
       END IF;
     END IF;
   ELSE
     SELECT id INTO locked_id FROM account_storage_item WHERE id=iid AND account_id=aid AND vnum=item_vnum AND count=quantity AND size=item_size FOR UPDATE;
     IF locked_id>0 THEN
       IF EXISTS(SELECT 1 FROM item WHERE id=iid) THEN SET result_code=3;
       ELSEIF EXISTS(SELECT 1 FROM item i LEFT JOIN item_proto p ON p.vnum=i.vnum WHERE i.owner_id=pid AND i.window='INVENTORY' AND FLOOR(i.pos/45)=FLOOR(inventory_cell/45) AND MOD(i.pos,5)=MOD(inventory_cell,5)
         AND i.pos<=inventory_cell+(item_size-1)*5 AND inventory_cell<=i.pos+(COALESCE(p.size,9)-1)*5) THEN SET result_code=4;
       ELSE SET result_code=0; END IF;
     END IF;
   END IF;
 END IF;
 IF result_code=0 THEN
   -- Immutable full receipt; retries never read a later changed/deleted live item.
   UPDATE account_storage_operation j JOIN account_storage_item v ON v.id=iid AND v.account_id=aid SET j.`owner_id`=v.`owner_id`,j.`window`=v.`window`,j.`pos`=v.`pos`,j.`count`=v.`count`,j.`vnum`=v.`vnum`,j.`socket0`=v.`socket0`,j.`socket1`=v.`socket1`,j.`socket2`=v.`socket2`,j.`socket3`=v.`socket3`,j.`socket4`=v.`socket4`,j.`socket5`=v.`socket5`,j.`attrtype0`=v.`attrtype0`,j.`attrvalue0`=v.`attrvalue0`,j.`attrtype1`=v.`attrtype1`,j.`attrvalue1`=v.`attrvalue1`,j.`attrtype2`=v.`attrtype2`,j.`attrvalue2`=v.`attrvalue2`,j.`attrtype3`=v.`attrtype3`,j.`attrvalue3`=v.`attrvalue3`,j.`attrtype4`=v.`attrtype4`,j.`attrvalue4`=v.`attrvalue4`,j.`attrtype5`=v.`attrtype5`,j.`attrvalue5`=v.`attrvalue5`,j.`attrtype6`=v.`attrtype6`,j.`attrvalue6`=v.`attrvalue6`,j.`ownership_revision`=v.`ownership_revision`,j.slot=IF(operation=1,v.slot,inventory_cell)
     WHERE j.account_id=aid AND j.nonce=token;
   IF ROW_COUNT()<>1 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Account receipt copy lost'; END IF;
   IF operation=2 THEN
     DELETE FROM account_storage_item WHERE id=iid AND account_id=aid;
     IF ROW_COUNT()<>1 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Account debit lost'; END IF;
     INSERT INTO item(`id`,`owner_id`,`window`,`pos`,`count`,`vnum`,`socket0`,`socket1`,`socket2`,`socket3`,`socket4`,`socket5`,`attrtype0`,`attrvalue0`,`attrtype1`,`attrvalue1`,`attrtype2`,`attrvalue2`,`attrtype3`,`attrvalue3`,`attrtype4`,`attrvalue4`,`attrtype5`,`attrvalue5`,`attrtype6`,`attrvalue6`,`ownership_revision`) SELECT j.`id`,pid,'INVENTORY',inventory_cell,j.`count`,j.`vnum`,j.`socket0`,j.`socket1`,j.`socket2`,j.`socket3`,j.`socket4`,j.`socket5`,j.`attrtype0`,j.`attrvalue0`,j.`attrtype1`,j.`attrvalue1`,j.`attrtype2`,j.`attrvalue2`,j.`attrtype3`,j.`attrvalue3`,j.`attrtype4`,j.`attrvalue4`,j.`attrtype5`,j.`attrvalue5`,j.`attrtype6`,j.`attrvalue6`,j.ownership_revision+1 FROM account_storage_operation j WHERE j.account_id=aid AND j.nonce=token;
     IF ROW_COUNT()<>1 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Account delivery lost'; END IF;
   END IF;
 END IF;
 UPDATE account_storage_operation SET status=result_code WHERE account_id=aid AND nonce=token;
 -- Rejected=3 may be unchanged; the journal INSERT was already checked.
 COMMIT;
 SELECT status,id,vnum,count,slot,size,socket0,socket1,socket2,attrtype0,attrvalue0,attrtype1,attrvalue1,attrtype2,attrvalue2,attrtype3,attrvalue3,attrtype4,attrvalue4,attrtype5,attrvalue5,attrtype6,attrvalue6 FROM account_storage_operation WHERE account_id=aid AND nonce=token;
END//
DELIMITER ;
