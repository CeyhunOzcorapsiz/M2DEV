namespace Rokin2.Protocol
{
    /// <summary>
    /// Client -> Game packet headers (16-bit unified headers)
    /// Wire format: [header:2] [length:2] [payload...]
    /// </summary>
    public static class CGHeaders
    {
        // Control & Ping
        public const ushort Pong             = 0x0006;
        public const ushort KeyResponse      = 0x000A;
        public const ushort ClientVersion    = 0x000D;
        public const ushort StateChecker     = 0x000F;
        public const ushort Text             = 0x0011;

        // Authentication
        public const ushort Login2           = 0x0101;
        public const ushort Login3           = 0x0102;
        public const ushort LoginSecure      = 0x0103;
        public const ushort Empire           = 0x010A;
        public const ushort ChangeName       = 0x010B;

        // Character Management
        public const ushort CharacterCreate  = 0x0201;
        public const ushort CharacterDelete  = 0x0202;
        public const ushort CharacterSelect  = 0x0203;
        public const ushort EnterGame        = 0x0204;

        // Movement
        public const ushort Move             = 0x0301;
        public const ushort SyncPosition     = 0x0303;
        public const ushort Warp             = 0x0305;

        // Combat
        public const ushort Attack           = 0x0401;
        public const ushort UseSkill         = 0x0402;
        public const ushort Shoot            = 0x0403;
        public const ushort FlyTargeting     = 0x0404;
        public const ushort Target           = 0x0A01;

        // Items & Inventory
        public const ushort ItemUse          = 0x0501;
        public const ushort ItemDrop         = 0x0502;
        public const ushort ItemDrop2        = 0x0503;
        public const ushort ItemMove         = 0x0504;
        public const ushort ItemPickup       = 0x0505;
        public const ushort ItemUseToItem    = 0x0506;

        // Chat
        public const ushort Chat             = 0x0601;
        public const ushort Whisper          = 0x0602;

        // Modern Overhaul Systems
        public const ushort MaterialStorage  = 0x0320;
        public const ushort AccountStorage   = 0x0330;
        public const ushort Mailbox          = 0x0340;
        public const ushort InventorySort    = 0x0350;
        public const ushort SealVault = SealVaultConstants.CGHeader;
        public const ushort EmblemInput = SealVaultConstants.EmblemInputHeader;
        public const ushort Achievements     = 0x03E0;
        public const ushort MarketHistory    = 0x03B0;
    }
}
