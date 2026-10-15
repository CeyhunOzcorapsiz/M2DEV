using System;

namespace Rokin2.UI
{
    public interface IHUDView
    {
        UILayoutType LayoutType { get; }
        void UpdateHUD(HUDController controller, UIProfile profile, UITheme theme);
    }

    public class ClassicHUDView : IHUDView
    {
        public UILayoutType LayoutType => UILayoutType.Classic;

        public string PanelAnchor => "BottomCenter";
        public int Width { get; private set; } = 800;
        public int Height { get; private set; } = 70;

        // Visual elements state
        public float HPPercent { get; private set; }
        public float SPPercent { get; private set; }
        public float ExpPercent { get; private set; }
        public string HPText { get; private set; } = string.Empty;
        public string SPText { get; private set; } = string.Empty;
        public string TargetText { get; private set; } = string.Empty;

        public void UpdateHUD(HUDController controller, UIProfile profile, UITheme theme)
        {
            HPPercent = controller.MaxHP > 0 ? (float)controller.CurrentHP / controller.MaxHP : 0f;
            SPPercent = controller.MaxSP > 0 ? (float)controller.CurrentSP / controller.MaxSP : 0f;
            ExpPercent = 0.65f; // Sample exp progression

            HPText = $"{controller.CurrentHP} / {controller.MaxHP}";
            SPText = $"{controller.CurrentSP} / {controller.MaxSP}";

            TargetText = controller.TargetVID != 0
                ? $"{controller.TargetName} (VID: {controller.TargetVID})"
                : string.Empty;
        }
    }
}
