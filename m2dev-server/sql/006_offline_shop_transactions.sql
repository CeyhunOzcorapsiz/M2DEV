-- OFFLINE maintenance only: stop every game/db writer and back up player DB.
-- This prepares schema; it does NOT enable the V2 transaction feature.
-- Legacy cache REPLACE/save paths must be fenced before V2 is activated.
USE player;

ALTER TABLE player ENGINE=InnoDB,
    ADD COLUMN economy_revision BIGINT UNSIGNED NOT NULL DEFAULT 0;
ALTER TABLE item ENGINE=InnoDB,
    ADD COLUMN ownership_revision BIGINT UNSIGNED NOT NULL DEFAULT 0;
ALTER TABLE offline_shop
    ADD COLUMN ledger_revision BIGINT UNSIGNED NOT NULL DEFAULT 0;
ALTER TABLE offline_shop_item
    ADD COLUMN source_item_id INT UNSIGNED NULL DEFAULT NULL,
    ADD COLUMN source_item_revision BIGINT UNSIGNED NULL DEFAULT NULL,
    ADD UNIQUE KEY uq_offline_shop_source_item (source_item_id),
    ADD CONSTRAINT ck_offline_shop_source_pair CHECK
        ((source_item_id IS NULL AND source_item_revision IS NULL) OR
         (source_item_id IS NOT NULL AND source_item_id > 0 AND source_item_revision IS NOT NULL));

-- IDs and request hashes are minted/validated by trusted server code.
-- A completed/rejected result is committed alongside the business operation.
-- No durable "pending" row implies a completed payment. Missing journal result
-- must be resolved before any retry/refund following a lost COMMIT response.
CREATE TABLE offline_shop_operation (
    actor_id INT UNSIGNED NOT NULL,
    operation_id BIGINT UNSIGNED NOT NULL,
    request_kind TINYINT UNSIGNED NOT NULL,
    request_hash VARBINARY(32) NOT NULL,
    status TINYINT UNSIGNED NOT NULL,
    result_code SMALLINT UNSIGNED NOT NULL DEFAULT 0,
    listing_id INT UNSIGNED NOT NULL DEFAULT 0,
    seller_id INT UNSIGNED NOT NULL DEFAULT 0,
    amount BIGINT NOT NULL DEFAULT 0,
    resulting_gold BIGINT NOT NULL DEFAULT 0,
    resulting_revision BIGINT UNSIGNED NOT NULL DEFAULT 0,
    created_at BIGINT UNSIGNED NOT NULL,
    PRIMARY KEY (actor_id, operation_id),
    KEY idx_offline_shop_operation_created (created_at),
    CONSTRAINT ck_offline_shop_operation_identity CHECK (actor_id > 0 AND operation_id > 0),
    CONSTRAINT ck_offline_shop_operation_kind CHECK (request_kind BETWEEN 1 AND 4),
    CONSTRAINT ck_offline_shop_operation_hash CHECK (OCTET_LENGTH(request_hash) = 32),
    CONSTRAINT ck_offline_shop_operation_status CHECK (status IN (1, 2)),
    CONSTRAINT ck_offline_shop_operation_money CHECK (amount >= 0 AND resulting_gold >= 0)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- The original item row/ID is retained by V2; this is an ownership reservation,
-- not a second serialized copy from which another item may be generated.
CREATE TABLE offline_shop_escrow (
    item_id INT UNSIGNED NOT NULL PRIMARY KEY,
    owner_id INT UNSIGNED NOT NULL,
    item_revision BIGINT UNSIGNED NOT NULL,
    original_window TINYINT UNSIGNED NOT NULL,
    original_pos SMALLINT UNSIGNED NOT NULL,
    listing_id INT UNSIGNED NOT NULL,
    actor_id INT UNSIGNED NOT NULL,
    operation_id BIGINT UNSIGNED NOT NULL,
    UNIQUE KEY uq_offline_shop_escrow_listing (listing_id),
    CONSTRAINT fk_offline_shop_escrow_operation FOREIGN KEY (actor_id, operation_id)
        REFERENCES offline_shop_operation (actor_id, operation_id),
    CONSTRAINT ck_offline_shop_escrow_identity CHECK
        (item_id > 0 AND owner_id > 0 AND listing_id > 0 AND actor_id = owner_id AND operation_id > 0)
) ENGINE=InnoDB DEFAULT CHARSET=latin1;

-- Delivery records remain historical even if an item is consumed/deleted later.
-- A later legitimate resale may deliver the same item at a NEW revision.
CREATE TABLE offline_shop_delivery (
    actor_id INT UNSIGNED NOT NULL,
    operation_id BIGINT UNSIGNED NOT NULL,
    item_id INT UNSIGNED NOT NULL,
    item_revision BIGINT UNSIGNED NOT NULL,
    status TINYINT UNSIGNED NOT NULL DEFAULT 0,
    created_at BIGINT UNSIGNED NOT NULL,
    PRIMARY KEY (actor_id, operation_id, item_id),
    UNIQUE KEY uq_offline_shop_delivery_revision (item_id, item_revision),
    CONSTRAINT fk_offline_shop_delivery_operation FOREIGN KEY (actor_id, operation_id)
        REFERENCES offline_shop_operation (actor_id, operation_id),
    CONSTRAINT ck_offline_shop_delivery_identity CHECK (actor_id > 0 AND operation_id > 0 AND item_id > 0),
    CONSTRAINT ck_offline_shop_delivery_status CHECK (status IN (0, 1))
) ENGINE=InnoDB DEFAULT CHARSET=latin1;
