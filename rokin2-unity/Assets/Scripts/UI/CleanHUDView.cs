using System;

namespace Rokin2.UI
{
    public class CleanHUDView : IHUDView
    {
        public UILayoutType LayoutType => UILayoutType.Clean;

        public string LeftOrbAnchor => "BottomLeft";
        public string RightActionAnchor => "BottomRight";
        public string TargetAnchor => "TopCenter";

        public float HPPercent { get; private set; }
        public float SPPercent { get; private set; }
        public bool ShowTargetBar { get; private set; }
        public string TargetName { get; private set; } = string.Empty;
        public uint DPSValue { get; private set; }

        public void UpdateHUD(HUDController controller, UIProfile profile, UITheme theme)
        {
            HPPercent = controller.MaxHP > 0 ? (float)controller.CurrentHP / controller.MaxHP : 0f;
            SPPercent = controller.MaxSP > 0 ? (float)controller.CurrentSP / controller.MaxSP : 0f;
            DPSValue = controller.CurrentDPS;

            ShowTargetBar = controller.TargetVID != 0;
            TargetName = controller.TargetName;
        }
    }
}
