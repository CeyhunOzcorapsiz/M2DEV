using System;
using System.Runtime.Serialization;

namespace Rokin2.UI
{
    [Serializable, DataContract]
    public class UIProfile
    {
        public const int CurrentVersion = 1;

        [DataMember]
        public int Version { get; set; } = CurrentVersion;
        [DataMember]
        public UILayoutType SelectedLayout { get; set; } = UILayoutType.Classic;
        [DataMember]
        public float UIScale { get; set; } = 1.0f;
        [DataMember]
        public FontScaleMode FontScale { get; set; } = FontScaleMode.Standard;
        [DataMember]
        public float Opacity { get; set; } = 0.95f;
        [DataMember]
        public bool PinPanels { get; set; } = false;
        [DataMember]
        public bool HighContrast { get; set; } = false;
        [DataMember]
        public ColorblindMode ColorblindMode { get; set; } = ColorblindMode.None;
        [DataMember]
        public string Language { get; set; } = "tr";

        // Mobile / Tablet safe-area insets (pixels)
        [DataMember]
        public int SafeAreaTop { get; set; } = 0;
        [DataMember]
        public int SafeAreaBottom { get; set; } = 0;
        [DataMember]
        public int SafeAreaLeft { get; set; } = 0;
        [DataMember]
        public int SafeAreaRight { get; set; } = 0;

        // Visual & Comfort toggles
        [DataMember]
        public bool ShowDamageNumbers { get; set; } = true;
        [DataMember]
        public bool CameraShake { get; set; } = true;
        [DataMember]
        public bool FirstTimeCompleted { get; set; } = false;

        public void ValidateAndClamp()
        {
            if (!Enum.IsDefined(typeof(UILayoutType), SelectedLayout)) SelectedLayout = UILayoutType.Classic;
            if (!Enum.IsDefined(typeof(FontScaleMode), FontScale)) FontScale = FontScaleMode.Standard;
            if (!Enum.IsDefined(typeof(ColorblindMode), ColorblindMode)) ColorblindMode = ColorblindMode.None;
            if (float.IsNaN(UIScale) || float.IsInfinity(UIScale)) UIScale = 1;
            if (float.IsNaN(Opacity) || float.IsInfinity(Opacity)) Opacity = .95f;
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
        [OnDeserializing]
        private void BeforeLoad(StreamingContext _) { ResetToDefaults(); }

        public UIProfile Clone()
        {
            return (UIProfile)MemberwiseClone();
        }
    }
}
