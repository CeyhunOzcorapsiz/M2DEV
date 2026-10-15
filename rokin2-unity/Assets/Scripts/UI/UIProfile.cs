using System;

namespace Rokin2.UI
{
    [Serializable]
    public class UIProfile
    {
        public const int CurrentVersion = 1;

        public int Version { get; set; } = CurrentVersion;
        public UILayoutType SelectedLayout { get; set; } = UILayoutType.Classic;
        public float UIScale { get; set; } = 1.0f;
        public FontScaleMode FontScale { get; set; } = FontScaleMode.Standard;
        public float Opacity { get; set; } = 0.95f;
        public bool PinPanels { get; set; } = false;
        public bool HighContrast { get; set; } = false;
        public ColorblindMode ColorblindMode { get; set; } = ColorblindMode.None;
        public string Language { get; set; } = "tr";

        // Mobile / Tablet safe-area insets (pixels)
        public int SafeAreaTop { get; set; } = 0;
        public int SafeAreaBottom { get; set; } = 0;
        public int SafeAreaLeft { get; set; } = 0;
        public int SafeAreaRight { get; set; } = 0;

        // Visual & Comfort toggles
        public bool ShowDamageNumbers { get; set; } = true;
        public bool CameraShake { get; set; } = true;
        public bool FirstTimeCompleted { get; set; } = false;

        public void ValidateAndClamp()
        {
            if (Version != CurrentVersion)
            {
                Version = CurrentVersion;
            }

            UIScale = Math.Clamp(UIScale, 0.75f, 1.5f);
            Opacity = Math.Clamp(Opacity, 0.4f, 1.0f);

            if (Language != "tr" && Language != "en")
            {
                Language = "tr";
            }

            SafeAreaTop = Math.Max(0, SafeAreaTop);
            SafeAreaBottom = Math.Max(0, SafeAreaBottom);
            SafeAreaLeft = Math.Max(0, SafeAreaLeft);
            SafeAreaRight = Math.Max(0, SafeAreaRight);
        }

        public void ResetToDefaults()
        {
            Version = CurrentVersion;
            SelectedLayout = UILayoutType.Classic;
            UIScale = 1.0f;
            FontScale = FontScaleMode.Standard;
            Opacity = 0.95f;
            PinPanels = false;
            HighContrast = false;
            ColorblindMode = ColorblindMode.None;
            Language = "tr";
            SafeAreaTop = 0;
            SafeAreaBottom = 0;
            SafeAreaLeft = 0;
            SafeAreaRight = 0;
            ShowDamageNumbers = true;
            CameraShake = true;
            FirstTimeCompleted = false;
        }

        public UIProfile Clone()
        {
            return (UIProfile)MemberwiseClone();
        }
    }
}
