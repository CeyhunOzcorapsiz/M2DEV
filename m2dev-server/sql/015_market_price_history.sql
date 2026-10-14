-- Pazar Aynası+ price history (Revizyon 10, K21 §5). Install only; ENABLE_MARKET_HISTORY defaults OFF.
-- One row per completed offline shop sale; the game writes it after the listing was claimed and paid.
USE player;
CREATE TABLE IF NOT EXISTS market_price_history (
 id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
 vnum INT UNSIGNED NOT NULL,
 `count` SMALLINT UNSIGNED NOT NULL,
 price BIGINT NOT NULL,
 sold_at INT UNSIGNED NOT NULL,
 KEY idx_market_price_history_vnum(vnum,sold_at),
 KEY idx_market_price_history_time(sold_at),
 CONSTRAINT market_price_history_valid CHECK(vnum>0 AND `count` BETWEEN 1 AND 200 AND price>0)
) ENGINE=InnoDB;
