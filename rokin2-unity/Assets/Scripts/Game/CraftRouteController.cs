using System;
using System.Collections.Generic;
using Rokin2.Network;

namespace Rokin2.Game
{
    public class CraftMaterialRequirement
    {
        public uint Vnum { get; set; }
        public uint RequiredCount { get; set; }
        public string Name { get; set; } = string.Empty;
    }

    public class CraftRecipe
    {
        public uint RecipeId { get; set; }
        public uint TargetVnum { get; set; }
        public uint SourceVnum { get; set; }
        public byte RefineStep { get; set; } // 0..9 (+1 to +9)
        public int SuccessChancePercent { get; set; }
        public long RequiredYang { get; set; }
        public List<CraftMaterialRequirement> Materials { get; set; } = new();
    }

    public class CraftRouteController
    {
        private readonly INetworkClient _network;
        public const int PityFull = 100;
        public const byte MaxStep = 10;

        // Pity points per refine step (0..9)
        private readonly int[] _pityProgress = new int[MaxStep];

        public event Action? OnCraftUpdated;

        public CraftRouteController(INetworkClient network)
        {
            _network = network;
        }

        public static int CalculatePityGain(int successPercent)
        {
            if (successPercent < 1) return 1;
            if (successPercent > PityFull) return PityFull;
            return successPercent;
        }

        public static bool IsGuaranteed(int pity)
        {
            return pity >= PityFull;
        }

        public static int AfterFailure(int currentPity, int successPercent)
        {
            int next = Math.Max(0, currentPity) + CalculatePityGain(successPercent);
            return Math.Min(PityFull, next);
        }

        public static int CalculateWorstCaseAttempts(int successPercent)
        {
            int pity = 0;
            int n = 0;
            while (!IsGuaranteed(pity))
            {
                pity = AfterFailure(pity, successPercent);
                n++;
            }
            return n + 1; // plus the guaranteed one
        }

        public int GetPityForStep(byte step)
        {
            if (step >= MaxStep) return 0;
            return _pityProgress[step];
        }

        private readonly bool[] _hasServerPity=new bool[MaxStep];
        public bool HasServerPity(byte step) => step<MaxStep && _hasServerPity[step];
        // Called only by the authoritative server-state adapter, never by outcome prediction.
        // Production typed pity transport is still pending; unknown values stay unknown.
        public bool ApplyServerPity(byte step, int pity)
        {
            if(step>=MaxStep || pity<0 || pity>PityFull) return false;
            _pityProgress[step]=pity;
            _hasServerPity[step]=true;
            OnCraftUpdated?.Invoke();
            return true;
        }

        public bool CanAttemptCraft(CraftRecipe recipe, StorageController storage)
        {
            if (storage.Yang < recipe.RequiredYang)
                return false;

            // In Craft Route, if pity is 100, next attempt is 100% guaranteed
            return true;
        }
    }
}
