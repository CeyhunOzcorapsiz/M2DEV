using System;
using Rokin2.Game;
using Rokin2.Protocol;

namespace Rokin2.UI
{
    public class StorageWindowView
    {
        private readonly StorageController _controller;
        public bool IsVisible { get; set; } = false;

        public StorageWindowView(StorageController controller)
        {
            _controller = controller;
        }

        public void SwitchInventoryPage(byte page) => _controller.SetActiveInventoryPage(page);
        public void SwitchMaterialCategory(MaterialCategory cat) => _controller.SetActiveMaterialCategory(cat);

        public string GetCurrencyDisplayText() => $"Yang: {_controller.Yang:N0} | Won: {_controller.Cheque}";
    }

    public class MailboxWindowView
    {
        private readonly MailboxController _controller;
        public bool IsVisible { get; set; } = false;

        public MailboxWindowView(MailboxController controller)
        {
            _controller = controller;
        }

        public int UnreadCount => _controller.UnreadCount;
        public void RequestRefresh() => _controller.RefreshList();
        public void ClaimAttachment(uint mailId) => _controller.ClaimAttachment(mailId);
    }

    public class CraftRouteWindowView
    {
        private readonly CraftRouteController _controller;
        public bool IsVisible { get; set; } = false;

        public CraftRouteWindowView(CraftRouteController controller)
        {
            _controller = controller;
        }

        public int? GetPityPercent(byte step) => _controller.HasServerPity(step) ? _controller.GetPityForStep(step) : (int?)null;
        public bool IsNextAttemptGuaranteed(byte step) => CraftRouteController.IsGuaranteed(_controller.GetPityForStep(step));
    }

    public class SealVaultWindowView
    {
        private readonly SealVaultSystem _vault;
        public bool IsVisible { get; set; } = false;

        public SealVaultWindowView(SealVaultSystem vault)
        {
            _vault = vault;
        }

        public SealInstance? GetSlot(byte slot) => _vault.GetSlot(slot);
        public SealResonanceBonuses GetResonance() => _vault.CalculateResonance();
    }

    public class DungeonHUDView
    {
        private readonly DungeonFlowController _flow;
        public bool IsVisible => _flow.ActiveStage != null;

        public DungeonHUDView(DungeonFlowController flow)
        {
            _flow = flow;
        }

        public string GetObjectiveText() => _flow.ActiveStage?.GoalDescription ?? string.Empty;
        public float GetProgressRatio() => _flow.ActiveStage?.ProgressPercent ?? 0f;
        public int GetRemainingSeconds() => _flow.ActiveStage?.RemainingSec ?? 0;
    }

    public class MarketWindowView
    {
        private readonly MarketController _controller;
        public bool IsVisible { get; set; } = false;

        public MarketWindowView(MarketController controller)
        {
            _controller = controller;
        }

        public long UnclaimedYang => _controller.UnclaimedYang;
        public bool CanClaimEarnings => false;
        public void ClaimEarnings() { if(CanClaimEarnings) _controller.ClaimAllEarnings(); }
    }
}
