using System;

namespace Rokin2.Settings
{
    public enum ShadowQualityLevel
    {
        Off = 0,
        Low = 1,
        Medium = 2,
        High = 3
    }

    public enum TextureQualityLevel
    {
        Full = 0,
        Half = 1,
        Quarter = 2
    }

    public enum VFXBudgetMode
    {
        Minimal = 0,   // Only self + boss telegraphs
        PartyOnly = 1, // Self + party + boss telegraphs
        All = 2        // Everything
    }

    public enum DamageNumberDisplay
    {
        Full = 0,
        Compact = 1,
        Off = 2
    }

    public enum AntiAliasingMode
    {
        None = 0,
        FXAA = 1,
        SMAA = 2
    }

    [Serializable]
    public class GraphicsSettings
    {
        public float RenderScale { get; set; } = 1.0f;
        public ShadowQualityLevel Shadows { get; set; } = ShadowQualityLevel.Medium;
        public float ShadowDistance { get; set; } = 60.0f;
        public TextureQualityLevel Textures { get; set; } = TextureQualityLevel.Full;
        public VFXBudgetMode VFXBudget { get; set; } = VFXBudgetMode.All;
        public int TargetFPS { get; set; } = 60;
        public bool VSync { get; set; } = false;
        public AntiAliasingMode AntiAliasing { get; set; } = AntiAliasingMode.FXAA;

        public bool CameraShake { get; set; } = true;
        public bool HitStop { get; set; } = true;
        public DamageNumberDisplay DamageNumbers { get; set; } = DamageNumberDisplay.Full;

        /// <summary>
        /// Absolute rule: Boss danger markers (red telegraph circles, cones, meteors)
        /// are NEVER culled, even under Minimal VFX budget.
        /// </summary>
        public bool ShouldRenderEffect(bool isBossTelegraph, bool isLocalPlayer, bool isPartyMember)
        {
            if (isBossTelegraph)
                return true;

            return VFXBudget switch
            {
                VFXBudgetMode.Minimal => isLocalPlayer,
                VFXBudgetMode.PartyOnly => isLocalPlayer || isPartyMember,
                _ => true
            };
        }

        public void ValidateAndClamp()
        {
            RenderScale = Math.Clamp(RenderScale, 0.5f, 1.5f);
            ShadowDistance = Math.Clamp(ShadowDistance, 20.0f, 150.0f);

            if (TargetFPS != 30 && TargetFPS != 60 && TargetFPS != 120 && TargetFPS != 0)
            {
                TargetFPS = 60;
            }
        }

        public void ResetToDefaults()
        {
            RenderScale = 1.0f;
            Shadows = ShadowQualityLevel.Medium;
            ShadowDistance = 60.0f;
            Textures = TextureQualityLevel.Full;
            VFXBudget = VFXBudgetMode.All;
            TargetFPS = 60;
            VSync = false;
            AntiAliasing = AntiAliasingMode.FXAA;
            CameraShake = true;
            HitStop = true;
            DamageNumbers = DamageNumberDisplay.Full;
        }

        public GraphicsSettings Clone() => (GraphicsSettings)MemberwiseClone();
    }
}
