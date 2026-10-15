namespace Rokin2.UI
{
    public enum ColorblindMode
    {
        None = 0,
        Protanopia = 1,   // Red-weak: shifts red to vibrant magenta/orange
        Deuteranopia = 2, // Green-weak: shifts green to clear cyan/blue
        Tritanopia = 3    // Blue-weak: shifts blue to teal/cyan
    }

    public enum FontScaleMode
    {
        Standard = 0,
        Large = 1,
        ExtraLarge = 2
    }

    public struct UIColor
    {
        public byte R, G, B, A;

        public UIColor(byte r, byte g, byte b, byte a = 255)
        {
            R = r;
            G = g;
            B = b;
            A = a;
        }

        public string ToHex() => $"#{R:X2}{G:X2}{B:X2}{A:X2}";
    }

    public class UITheme
    {
        public UIColor HPBar { get; private set; }
        public UIColor SPBar { get; private set; }
        public UIColor ExpBar { get; private set; }
        public UIColor BossHPBar { get; private set; }
        public UIColor PanelBackground { get; private set; }
        public UIColor BorderColor { get; private set; }
        public UIColor TextPrimary { get; private set; }
        public UIColor TextSecondary { get; private set; }

        public static UITheme Create(ColorblindMode mode = ColorblindMode.None, bool highContrast = false, float opacity = 1.0f)
        {
            var theme = new UITheme();
            byte bgAlpha = (byte)(255 * System.Math.Clamp(opacity, 0.4f, 1.0f));

            if (highContrast)
            {
                theme.PanelBackground = new UIColor(10, 10, 15, bgAlpha);
                theme.BorderColor = new UIColor(255, 255, 255, 255);
                theme.TextPrimary = new UIColor(255, 255, 255, 255);
                theme.TextSecondary = new UIColor(220, 220, 220, 255);
            }
            else
            {
                theme.PanelBackground = new UIColor(24, 26, 32, bgAlpha);
                theme.BorderColor = new UIColor(160, 140, 90, 200); // Classic bronze/gold border
                theme.TextPrimary = new UIColor(240, 240, 245, 255);
                theme.TextSecondary = new UIColor(180, 185, 195, 255);
            }

            // Health bar & Combat colors adapted for accessibility
            switch (mode)
            {
                case ColorblindMode.Protanopia:
                    theme.HPBar = new UIColor(235, 110, 30);      // High-contrast vibrant orange
                    theme.SPBar = new UIColor(30, 145, 235);      // Cyan-blue
                    theme.ExpBar = new UIColor(245, 220, 40);     // Bright yellow
                    theme.BossHPBar = new UIColor(250, 70, 160);   // Magenta
                    break;

                case ColorblindMode.Deuteranopia:
                    theme.HPBar = new UIColor(210, 80, 40);       // Rust red-orange
                    theme.SPBar = new UIColor(0, 160, 220);       // Cerulean blue
                    theme.ExpBar = new UIColor(255, 200, 50);     // Warm gold
                    theme.BossHPBar = new UIColor(180, 50, 220);  // Vivid purple
                    break;

                case ColorblindMode.Tritanopia:
                    theme.HPBar = new UIColor(230, 40, 40);       // Rich red
                    theme.SPBar = new UIColor(40, 200, 180);      // Teal
                    theme.ExpBar = new UIColor(255, 140, 30);     // Orange
                    theme.BossHPBar = new UIColor(255, 60, 60);   // Crimson
                    break;

                default: // Standard mode
                    theme.HPBar = highContrast ? new UIColor(255, 30, 30) : new UIColor(200, 40, 40);
                    theme.SPBar = highContrast ? new UIColor(30, 120, 255) : new UIColor(40, 95, 210);
                    theme.ExpBar = highContrast ? new UIColor(255, 230, 30) : new UIColor(220, 180, 45);
                    theme.BossHPBar = new UIColor(220, 30, 50);
                    break;
            }

            return theme;
        }
    }
}
