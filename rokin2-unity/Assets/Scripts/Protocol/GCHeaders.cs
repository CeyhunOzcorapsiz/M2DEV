namespace Rokin2.Protocol
{
    /// <summary>
    /// Game -> Client packet headers (16-bit unified headers)
    /// Wire format: [header:2] [length:2] [payload...]
    /// </summary>
    public static class GCHeaders
    {
        // Control & Ping
        public const ushort Ping             = 0x0007;
        public const ushort Phase            = 0x0008;
        public const ushort KeyChallenge     = 0x000B;
        public const ushort KeyComplete      = 0x000C;

        // Authentication & Account
        public const ushort LoginSuccess3    = 0x0104;
        public const ushort LoginSuccess4    = 0x0105;
        public const ushort LoginFailure     = 0x0106;
        public const ushort LoginKey         = 0x0107;
        public const ushort AuthSuccess      = 0x0108;
        public const ushort Empire           = 0x0109;

        // Character Management & Spawning
        public const ushort CharacterAdd     = 0x0205;
        public const ushort CharacterAdd2    = 0x0206;
        public const ushort CharAdditionalInfo = 0x0207;
        public const ushort CharacterDel     = 0x0208;
        public const ushort CharacterUpdate  = 0x0209;
        public const ushort MainCharacter    = 0x0210;
        public const ushort PlayerPoints     = 0x0214;
        public const ushort PlayerPointChange = 0x0215;
        public const ushort Stun             = 0x0216;
        public const ushort Dead             = 0x0217;
        public const ushort ChangeSpeed      = 0x0218;

        // Movement
        public const ushort Move             = 0x0302;
        public const ushort SyncPosition     = 0x0304;
        public const ushort Warp             = 0x0306;

        // Combat
        public const ushort DamageInfo       = 0x0410;
        public const ushort FlyTargeting     = 0x0411;

        // Items & Inventory
        public const ushort ItemDel          = 0x0510;
        public const ushort ItemSet          = 0x0511;
        public const ushort ItemUse          = 0x0512;
        public const ushort ItemDrop         = 0x0513;
        public const ushort ItemUpdate       = 0x0514;
        public const ushort ItemGroundAdd    = 0x0515;
        public const ushort ItemGroundDel    = 0x0516;
        public const ushort ItemOwnership    = 0x0517;

        // Chat
        public const ushort Chat             = 0x0603;
        public const ushort Whisper          = 0x0604;

        // Modern Overhaul Systems
        public const ushort MaterialStorage  = 0x0321;
        public const ushort AccountStorage   = 0x0331;
        public const ushort Mailbox          = 0x0341;
        public const ushort SealVault = SealVaultConstants.GCHeader;
        public const ushort EmblemState = SealVaultConstants.EmblemStateHeader;
        public const ushort Achievements     = 0x03E1;
        public const ushort MarketHistory    = 0x03B1;
        public const ushort DungeonFlow      = 0x03A0;
    }
}
