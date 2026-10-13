-- Apply with all game/db processes stopped and a verified backup.
-- Installation stays at two pages; conversion is an explicit offline operation.
USE player;
-- Deleted characters must also participate in rollback, not write through Aria.
ALTER TABLE player_deleted ENGINE=InnoDB;
CREATE TABLE IF NOT EXISTS inventory_layout (
  id TINYINT UNSIGNED NOT NULL PRIMARY KEY,
  pages TINYINT UNSIGNED NOT NULL,
  CHECK (id=1), CHECK (pages IN (2,4))
) ENGINE=InnoDB;
INSERT IGNORE INTO inventory_layout VALUES (1,2);

DELIMITER //
CREATE FUNCTION m2dev_convert_quickslots(source_blob BLOB, from_pages INT, to_pages INT)
RETURNS BLOB DETERMINISTIC NO SQL SQL SECURITY INVOKER
BEGIN
  DECLARE result_blob BLOB DEFAULT '';
  DECLARE stride INT;
  DECLARE i INT DEFAULT 0;
  DECLARE kind INT;
  DECLARE cell INT;
  IF source_blob IS NULL OR OCTET_LENGTH(source_blob)=0 THEN RETURN source_blob; END IF;
  IF from_pages IS NULL OR to_pages IS NULL OR from_pages NOT IN (2,4) OR to_pages NOT IN (2,4) THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Invalid inventory layout';
  END IF;
  SET stride=IF(from_pages=2,2,3);
  IF OCTET_LENGTH(source_blob)<>36*stride THEN
    SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Invalid quickslot blob length';
  END IF;
  WHILE i<36 DO
    SET kind=ORD(SUBSTRING(source_blob,i*stride+1,1));
    SET cell=ORD(SUBSTRING(source_blob,i*stride+2,1));
    IF stride=3 THEN SET cell=cell+256*ORD(SUBSTRING(source_blob,i*stride+3,1)); END IF;
    IF kind=1 AND from_pages=2 AND cell BETWEEN 152 AND 167 THEN
      SET cell=cell+90;
    ELSEIF kind=1 AND from_pages=4 AND cell BETWEEN 242 AND 257 THEN
      SET cell=cell-90;
    ELSEIF kind=1 AND cell>=IF(from_pages=2,90,180) THEN
      SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Invalid item quickslot position';
    END IF;
    IF kind=1 AND cell>=IF(to_pages=2,90,180) AND NOT cell BETWEEN IF(to_pages=2,152,242) AND IF(to_pages=2,167,257) THEN
      SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Expanded quickslot prevents rollback';
    END IF;
    IF cell>IF(to_pages=2,255,65535) THEN
      SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Quickslot cannot fit target layout';
    END IF;
    SET result_blob=CONCAT(result_blob,CHAR(kind USING binary),CHAR(MOD(cell,256) USING binary));
    IF to_pages=4 THEN SET result_blob=CONCAT(result_blob,CHAR(FLOOR(cell/256) USING binary)); END IF;
    SET i=i+1;
  END WHILE;
  RETURN result_blob;
END//
CREATE PROCEDURE m2dev_set_inventory_pages(IN target_pages INT)
SQL SECURITY INVOKER
BEGIN
  DECLARE current_pages INT;
  DECLARE expected_rows BIGINT;
  DECLARE changed_rows BIGINT;
  DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;
  IF target_pages IS NULL OR target_pages NOT IN (2,4) THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Target must be 2 or 4 pages'; END IF;
  START TRANSACTION;
  SELECT pages INTO current_pages FROM inventory_layout WHERE id=1 FOR UPDATE;
  IF current_pages IS NULL THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Inventory layout metadata missing'; END IF;
  IF current_pages<>target_pages THEN
    -- EQUIPMENT.pos is already a relative wear index; NEVER add 90 to it.
    -- Legacy BELT_INVENTORY rows were never handled by ItemLoad; require a manual audit.
    IF EXISTS(SELECT 1 FROM item WHERE `window`='BELT_INVENTORY') OR
       EXISTS(SELECT 1 FROM item WHERE `window`='INVENTORY' AND
         pos>=IF(current_pages=2,90,180) AND NOT pos BETWEEN IF(current_pages=2,152,242) AND IF(current_pages=2,167,257)) OR
       (target_pages=2 AND EXISTS(SELECT 1 FROM item WHERE `window`='INVENTORY' AND pos BETWEEN 90 AND 179)) THEN
      SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Inventory rows require audit or prevent rollback';
    END IF;
    UPDATE player SET quickslot=m2dev_convert_quickslots(quickslot,current_pages,target_pages);
    UPDATE player_deleted SET quickslot=m2dev_convert_quickslots(quickslot,current_pages,target_pages);
    SELECT COUNT(*) INTO expected_rows FROM item WHERE `window`='INVENTORY'
      AND pos BETWEEN IF(current_pages=2,152,242) AND IF(current_pages=2,167,257);
    UPDATE item SET pos=pos+IF(target_pages=4,90,-90) WHERE `window`='INVENTORY'
      AND pos BETWEEN IF(current_pages=2,152,242) AND IF(current_pages=2,167,257);
    SET changed_rows=ROW_COUNT();
    IF changed_rows<>expected_rows THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Inventory affected row mismatch'; END IF;
    UPDATE inventory_layout SET pages=target_pages WHERE id=1 AND pages=current_pages;
    IF ROW_COUNT()<>1 THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Layout update lost'; END IF;
  END IF;
  COMMIT;
END//
DELIMITER ;
