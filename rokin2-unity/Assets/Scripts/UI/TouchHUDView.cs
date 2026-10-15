using System;

namespace Rokin2.UI
{
    public class TouchHUDView : IHUDView
    {
        public UILayoutType LayoutType => UILayoutType.TouchMobile;

        // Virtual joystick touch zone on left
        public int JoystickDiameter { get; } = 160;
        public int JoystickMarginLeft { get; private set; } = 40;
        public int JoystickMarginBottom { get; private set; } = 40;

        // Primary attack & radial skill cluster on right
        public int PrimaryAttackDiameter { get; } = 90; // Large 90dp thumb target
        public int SkillButtonDiameter { get; } = 56;
        public int ActionMarginRight { get; private set; } = 40;
        public int ActionMarginBottom { get; private set; } = 40;

        // Top info header
        public int HeaderMarginTop { get; private set; } = 20;

        // State
        public float HPPercent { get; private set; }
        public float SPPercent { get; private set; }
        public string TargetName { get; private set; } = string.Empty;
        public bool HasTarget => !string.IsNullOrEmpty(TargetName);

        public void UpdateHUD(HUDController controller, UIProfile profile, UITheme theme)
        {
            HPPercent = controller.MaxHP > 0 ? (float)controller.CurrentHP / controller.MaxHP : 0f;
            SPPercent = controller.MaxSP > 0 ? (float)controller.CurrentSP / controller.MaxSP : 0f;
            TargetName = controller.TargetName;

            // Apply device safe-area insets dynamically so buttons never clip screen notches
            JoystickMarginLeft = 40 + profile.SafeAreaLeft;
            JoystickMarginBottom = 40 + profile.SafeAreaBottom;

            ActionMarginRight = 40 + profile.SafeAreaRight;
            ActionMarginBottom = 40 + profile.SafeAreaBottom;

            HeaderMarginTop = 20 + profile.SafeAreaTop;
        }
    }
}
