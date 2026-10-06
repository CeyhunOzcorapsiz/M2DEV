-- M2DEV Migration 005: Star Map cleanup
-- Characters created before the blob-length fix could load uninitialised memory as unlocked nodes.
-- A character without mastery levels cannot legitimately own nodes, so their data is reset.
-- Characters with mastery levels are validated by CStarMapManager::Sanitize on login.

USE player;

UPDATE player.player SET starmap = '' WHERE mastery_level = 0;
