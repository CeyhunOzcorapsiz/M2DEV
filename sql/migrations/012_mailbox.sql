-- OFFLINE maintenance: verified backup, all game/auth/db writers stopped.
-- Install only; ENABLE_MAILBOX defaults OFF. Never drop mail or journal rows for rollback.
-- Mail rows keep the item's original ID, sockets and attributes until one atomic claim.
USE player;
CREATE TABLE mailbox_message LIKE item;
ALTER TABLE mailbox_message MODIFY id INT UNSIGNED NOT NULL,
 ADD kind TINYINT UNSIGNED NOT NULL, ADD created_at INT UNSIGNED NOT NULL,
 ADD KEY idx_mailbox_owner(owner_id,id),
 ADD CHECK(id>0 AND owner_id>0 AND vnum>0 AND `count` BETWEEN 1 AND 200 AND kind BETWEEN 1 AND 5);
CREATE TABLE mailbox_operation LIKE item;
ALTER TABLE mailbox_operation MODIFY id INT UNSIGNED NOT NULL, DROP PRIMARY KEY,
 ADD account_id INT UNSIGNED NOT NULL, ADD nonce VARBINARY(16) NOT NULL, ADD actor_id INT UNSIGNED NOT NULL,
 ADD cell SMALLINT UNSIGNED NOT NULL, ADD size TINYINT UNSIGNED NOT NULL,
 ADD kind TINYINT UNSIGNED NOT NULL DEFAULT 0, ADD created_at INT UNSIGNED NOT NULL DEFAULT 0,
 ADD status TINYINT UNSIGNED NOT NULL DEFAULT 3,
 ADD PRIMARY KEY(account_id,nonce), ADD KEY idx_mailbox_operation_item(id),
 ADD CHECK(account_id>0 AND actor_id>0 AND OCTET_LENGTH(nonce)=16 AND cell<180 AND size BETWEEN 1 AND 3 AND status<=7);
DELIMITER //
-- A stale cache save or replayed INSERT can never resurrect an item while it waits in a mailbox.
CREATE TRIGGER mailbox_item_insert BEFORE INSERT ON item FOR EACH ROW
BEGIN
 IF EXISTS(SELECT 1 FROM mailbox_message WHERE id=NEW.id) THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Item held in mailbox'; END IF;
END//
CREATE TRIGGER mailbox_item_update BEFORE UPDATE ON item FOR EACH ROW
BEGIN
 IF EXISTS(SELECT 1 FROM mailbox_message WHERE id IN(OLD.id,NEW.id)) THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Item held in mailbox'; END IF;
END//
CREATE PROCEDURE m2dev_mail_claim(IN aid INT UNSIGNED,IN pid INT UNSIGNED,IN token VARBINARY(16),
 IN mid INT UNSIGNED,IN item_size TINYINT UNSIGNED,IN inventory_cell SMALLINT UNSIGNED)
SQL SECURITY INVOKER
claim: BEGIN
 DECLARE locked_id INT UNSIGNED DEFAULT 0;
 DECLARE layout_pages INT DEFAULT 0;
 DECLARE result_code INT DEFAULT 3;
 DECLARE CONTINUE HANDLER FOR NOT FOUND SET locked_id=0;
 DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;
 IF aid IS NULL OR pid IS NULL OR token IS NULL OR mid IS NULL OR item_size IS NULL OR inventory_cell IS NULL
    OR aid=0 OR pid=0 OR OCTET_LENGTH(token)<>16 OR mid=0 OR item_size NOT BETWEEN 1 AND 3
    OR inventory_cell>=180 OR FLOOR(inventory_cell/45)<>FLOOR((inventory_cell+(item_size-1)*5)/45) THEN
   SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Invalid mailbox request';
 END IF;
 START TRANSACTION;
 -- Account lock first: no consistent read may precede it (snapshot isolation, see 011).
 INSERT INTO material_storage_account VALUES(aid) ON DUPLICATE KEY UPDATE account_id=aid;
 IF EXISTS(SELECT 1 FROM mailbox_operation WHERE account_id=aid AND nonce=token) THEN
   IF EXISTS(SELECT 1 FROM mailbox_operation WHERE account_id=aid AND nonce=token AND actor_id=pid AND id=mid AND size=item_size AND cell=inventory_cell) THEN
     COMMIT;
     SELECT status,id,vnum,`count`,size,kind,created_at,socket0,socket1,socket2,attrtype0,attrvalue0,attrtype1,attrvalue1,attrtype2,attrvalue2,attrtype3,attrvalue3,attrtype4,attrvalue4,attrtype5,attrvalue5,attrtype6,attrvalue6 FROM mailbox_operation WHERE account_id=aid AND nonce=token;
   ELSE
     ROLLBACK;
     SELECT 2 AS status,0 AS id,0 AS vnum,0 AS `count`,0 AS size,0 AS kind,0 AS created_at,0 AS socket0,0 AS socket1,0 AS socket2,0 AS attrtype0,0 AS attrvalue0,0 AS attrtype1,0 AS attrvalue1,0 AS attrtype2,0 AS attrvalue2,0 AS attrtype3,0 AS attrvalue3,0 AS attrtype4,0 AS attrvalue4,0 AS attrtype5,0 AS attrvalue5,0 AS attrtype6,0 AS attrvalue6;
   END IF;
   LEAVE claim;
 END IF;
 INSERT INTO mailbox_operation(id,account_id,nonce,actor_id,cell,size) VALUES(mid,aid,token,pid,inventory_cell,item_size);
 IF ROW_COUNT()<>1 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Mailbox journal insert lost'; END IF;
 IF EXISTS(SELECT 1 FROM player WHERE id=pid AND account_id=aid) THEN
   SELECT pages INTO layout_pages FROM inventory_layout WHERE id=1;
   SET locked_id=0;
   SELECT id INTO locked_id FROM mailbox_message WHERE id=mid AND owner_id=pid FOR UPDATE;
   IF locked_id=0 THEN SET result_code=5;
   ELSEIF layout_pages NOT IN(2,4) OR inventory_cell>=layout_pages*45 THEN SET result_code=3;
   ELSEIF NOT EXISTS(SELECT 1 FROM mailbox_message m JOIN item_proto p ON p.vnum=m.vnum WHERE m.id=mid AND p.size=item_size) THEN SET result_code=3;
   ELSEIF EXISTS(SELECT 1 FROM item WHERE id=mid) THEN SET result_code=3;
   ELSEIF EXISTS(SELECT 1 FROM item i LEFT JOIN item_proto p ON p.vnum=i.vnum WHERE i.owner_id=pid AND i.`window`='INVENTORY'
       AND FLOOR(i.pos/45)=FLOOR(inventory_cell/45) AND MOD(i.pos,5)=MOD(inventory_cell,5)
       AND i.pos<=inventory_cell+(item_size-1)*5 AND inventory_cell<=i.pos+(COALESCE(p.size,9)-1)*5) THEN SET result_code=4;
   ELSE SET result_code=0;
   END IF;
 END IF;
 IF result_code=0 THEN
   -- Immutable full receipt first; retries replay it and never read a later item state.
   UPDATE mailbox_operation j JOIN mailbox_message m ON m.id=mid AND m.owner_id=pid
     SET j.`owner_id`=m.`owner_id`,j.`window`=m.`window`,j.`pos`=m.`pos`,j.`count`=m.`count`,j.`vnum`=m.`vnum`,
       j.`socket0`=m.`socket0`,j.`socket1`=m.`socket1`,j.`socket2`=m.`socket2`,j.`socket3`=m.`socket3`,j.`socket4`=m.`socket4`,j.`socket5`=m.`socket5`,
       j.`attrtype0`=m.`attrtype0`,j.`attrvalue0`=m.`attrvalue0`,j.`attrtype1`=m.`attrtype1`,j.`attrvalue1`=m.`attrvalue1`,
       j.`attrtype2`=m.`attrtype2`,j.`attrvalue2`=m.`attrvalue2`,j.`attrtype3`=m.`attrtype3`,j.`attrvalue3`=m.`attrvalue3`,
       j.`attrtype4`=m.`attrtype4`,j.`attrvalue4`=m.`attrvalue4`,j.`attrtype5`=m.`attrtype5`,j.`attrvalue5`=m.`attrvalue5`,
       j.`attrtype6`=m.`attrtype6`,j.`attrvalue6`=m.`attrvalue6`,j.`ownership_revision`=m.`ownership_revision`,
       j.kind=m.kind,j.created_at=m.created_at
     WHERE j.account_id=aid AND j.nonce=token;
   IF ROW_COUNT()<>1 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Mailbox receipt copy lost'; END IF;
   DELETE FROM mailbox_message WHERE id=mid AND owner_id=pid;
   IF ROW_COUNT()<>1 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Mailbox debit lost'; END IF;
   INSERT INTO item(`id`,`owner_id`,`window`,`pos`,`count`,`vnum`,`socket0`,`socket1`,`socket2`,`socket3`,`socket4`,`socket5`,
     `attrtype0`,`attrvalue0`,`attrtype1`,`attrvalue1`,`attrtype2`,`attrvalue2`,`attrtype3`,`attrvalue3`,`attrtype4`,`attrvalue4`,
     `attrtype5`,`attrvalue5`,`attrtype6`,`attrvalue6`,`ownership_revision`)
   SELECT j.`id`,pid,'INVENTORY',inventory_cell,j.`count`,j.`vnum`,j.`socket0`,j.`socket1`,j.`socket2`,j.`socket3`,j.`socket4`,j.`socket5`,
     j.`attrtype0`,j.`attrvalue0`,j.`attrtype1`,j.`attrvalue1`,j.`attrtype2`,j.`attrvalue2`,j.`attrtype3`,j.`attrvalue3`,j.`attrtype4`,j.`attrvalue4`,
     j.`attrtype5`,j.`attrvalue5`,j.`attrtype6`,j.`attrvalue6`,j.`ownership_revision`+1
   FROM mailbox_operation j WHERE j.account_id=aid AND j.nonce=token;
   IF ROW_COUNT()<>1 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Mailbox delivery lost'; END IF;
 END IF;
 UPDATE mailbox_operation SET status=result_code WHERE account_id=aid AND nonce=token;
 COMMIT;
 SELECT status,id,vnum,`count`,size,kind,created_at,socket0,socket1,socket2,attrtype0,attrvalue0,attrtype1,attrvalue1,attrtype2,attrvalue2,attrtype3,attrvalue3,attrtype4,attrvalue4,attrtype5,attrvalue5,attrtype6,attrvalue6 FROM mailbox_operation WHERE account_id=aid AND nonce=token;
END//
DELIMITER ;
