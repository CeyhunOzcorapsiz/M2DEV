-- Temizlik-2: apply while ALL old game/db/auth processes are stopped.
-- Archive rather than DROP: preserve marriage, lottery and monarch records.
-- RENAME fails if an archive name already exists: investigate, never overwrite it.
RENAME TABLE
    player.marriage TO player.retired_007_marriage,
    player.lotto_list TO player.retired_007_lotto_list,
    player.monarch TO player.retired_007_monarch,
    player.monarch_candidacy TO player.retired_007_monarch_candidacy,
    player.monarch_election TO player.retired_007_monarch_election;

-- Auth still sends a zero in the reserved premium slot; do not shrink its packet.
ALTER TABLE account.account RENAME COLUMN marriage_fast_expire TO retired_007_marriage_fast_expire;

-- No item, item_proto, player, reward or yang rows are deleted here.
-- Rollback (offline only): rename these tables/column back, then deploy old binaries.
