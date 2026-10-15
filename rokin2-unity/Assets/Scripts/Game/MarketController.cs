using System;
using System.Collections.Generic;
using System.Linq;
using Rokin2.Network;

namespace Rokin2.Game
{
    public class MarketListing
    {
        public uint ListingId { get; set; }
        public string SellerName { get; set; } = string.Empty;
        public ItemInstance Item { get; set; } = new();
        public string ItemName { get; set; } = string.Empty;
        public long PriceYang { get; set; }
        public int PriceCheque { get; set; }
        public uint ListedTime { get; set; }
    }

    public class MarketSaleLog
    {
        public uint LogId { get; set; }
        public string ItemName { get; set; } = string.Empty;
        public long EarnedYang { get; set; }
        public int EarnedCheque { get; set; }
        public uint SoldTime { get; set; }
        public bool IsClaimed { get; set; }
    }

    public class MarketController
    {
        private readonly INetworkClient _network;
        private readonly List<MarketListing> _activeListings = new();
        private readonly List<MarketSaleLog> _salesHistory = new();

        public IReadOnlyList<MarketListing> ActiveListings => _activeListings;
        public IReadOnlyList<MarketSaleLog> SalesHistory => _salesHistory;

        public long UnclaimedYang => _salesHistory.Where(s => !s.IsClaimed).Sum(s => s.EarnedYang);
        public int UnclaimedCheque => _salesHistory.Where(s => !s.IsClaimed).Sum(s => s.EarnedCheque);

        public event Action? OnMarketUpdated;

        public MarketController(INetworkClient network)
        {
            _network = network;
        }

        public void SetListings(IEnumerable<MarketListing> listings)
        {
            _activeListings.Clear();
            _activeListings.AddRange(listings);
            OnMarketUpdated?.Invoke();
        }

        public IEnumerable<MarketListing> FilterListings(string? nameFilter, long maxPriceYang = 0)
        {
            var query = _activeListings.AsEnumerable();

            if (!string.IsNullOrWhiteSpace(nameFilter))
            {
                query = query.Where(l => l.ItemName.Contains(nameFilter, StringComparison.OrdinalIgnoreCase));
            }

            if (maxPriceYang > 0)
            {
                query = query.Where(l => l.PriceYang <= maxPriceYang);
            }

            return query.OrderBy(l => l.PriceYang);
        }

        public bool CanPurchase(MarketListing listing, StorageController playerStorage)
        {
            if (playerStorage.Yang < listing.PriceYang)
                return false;

            if (playerStorage.Cheque < listing.PriceCheque)
                return false;

            if (playerStorage.GetFirstEmptyInventoryCell() == -1)
                return false;

            return true;
        }

        public void AddSaleLog(MarketSaleLog log)
        {
            _salesHistory.Add(log);
            OnMarketUpdated?.Invoke();
        }

        public (long yang, int cheque) ClaimAllEarnings()
        {
            long yang = UnclaimedYang;
            int cheque = UnclaimedCheque;

            foreach (var log in _salesHistory)
            {
                log.IsClaimed = true;
            }

            OnMarketUpdated?.Invoke();
            return (yang, cheque);
        }
    }
}
