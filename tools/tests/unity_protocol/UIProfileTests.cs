using System;
using Rokin2.Game;
using Rokin2.Network;
using Rokin2.UI;
using Xunit;

namespace Rokin2.Protocol.Tests
{
    public class UIProfileTests
    {
        [Fact]
        public void UIProfileManager_DefaultProfile_HasCorrectDefaults()
        {
            var manager = new UIProfileManager();
            var profile = manager.CurrentProfile;

            Assert.Equal(UIProfile.CurrentVersion, profile.Version);
            Assert.Equal(UILayoutType.Classic, profile.SelectedLayout);
            Assert.Equal(1.0f, profile.UIScale);
            Assert.Equal(FontScaleMode.Standard, profile.FontScale);
            Assert.Equal(0.95f, profile.Opacity);
            Assert.False(profile.PinPanels);
            Assert.False(profile.HighContrast);
            Assert.Equal(ColorblindMode.None, profile.ColorblindMode);
            Assert.Equal("tr", profile.Language);
            Assert.Equal(0, profile.SafeAreaTop);
            Assert.Equal(0, profile.SafeAreaBottom);
            Assert.True(profile.ShowDamageNumbers);
            Assert.True(profile.CameraShake);
            Assert.False(profile.FirstTimeCompleted);
        }

        [Fact]
        public void UIProfileManager_SerializationRoundtrip()
        {
            var manager = new UIProfileManager();
            var original = new UIProfile
            {
                SelectedLayout = UILayoutType.TouchMobile,
                UIScale = 1.25f,
                FontScale = FontScaleMode.Large,
                Opacity = 0.85f,
                PinPanels = true,
                HighContrast = true,
                ColorblindMode = ColorblindMode.Deuteranopia,
                Language = "en",
                SafeAreaTop = 44,
                SafeAreaBottom = 34,
                SafeAreaLeft = 16,
                SafeAreaRight = 16,
                ShowDamageNumbers = true,
                CameraShake = false,
                FirstTimeCompleted = true
            };

            string json = manager.SerializeProfile(original);
            Assert.NotNull(json);

            var loaded = manager.DeserializeProfile(json);

            Assert.Equal(original.Version, loaded.Version);
            Assert.Equal(UILayoutType.TouchMobile, loaded.SelectedLayout);
            Assert.Equal(1.25f, loaded.UIScale);
            Assert.Equal(FontScaleMode.Large, loaded.FontScale);
            Assert.Equal(0.85f, loaded.Opacity);
            Assert.True(loaded.PinPanels);
            Assert.True(loaded.HighContrast);
            Assert.Equal(ColorblindMode.Deuteranopia, loaded.ColorblindMode);
            Assert.Equal("en", loaded.Language);
            Assert.Equal(44, loaded.SafeAreaTop);
            Assert.Equal(34, loaded.SafeAreaBottom);
            Assert.Equal(16, loaded.SafeAreaLeft);
            Assert.Equal(16, loaded.SafeAreaRight);
            Assert.True(loaded.ShowDamageNumbers);
            Assert.False(loaded.CameraShake);
            Assert.True(loaded.FirstTimeCompleted);
        }

        [Fact]
        public void UIProfileManager_CorruptOrEmptyJson_RecoversSafelyWithoutCrashing()
        {
            var manager = new UIProfileManager();

            // 1. Null / empty string
            var p1 = manager.DeserializeProfile(string.Empty);
            Assert.NotNull(p1);
            Assert.Equal(UILayoutType.Classic, p1.SelectedLayout);

            // 2. Corrupted JSON syntax
            var p2 = manager.DeserializeProfile("{ broken json: [true, null }");
            Assert.NotNull(p2);
            Assert.Equal(UILayoutType.Classic, p2.SelectedLayout);

            // 3. Out-of-bounds scale and opacity are clamped
            string clampedJson = "{\"UIScale\": 99.0, \"Opacity\": 0.05, \"Language\": \"invalid_lang\"}";
            var p3 = manager.DeserializeProfile(clampedJson);
            Assert.Equal(1.5f, p3.UIScale); // Max 1.5
            Assert.Equal(0.4f, p3.Opacity); // Min 0.4
            Assert.Equal("tr", p3.Language); // Falls back to tr
        }

        [Fact]
        public void UITheme_ColorblindModes_GeneratesAccessiblePalette()
        {
            var standardTheme = UITheme.Create(ColorblindMode.None);
            var deuteranopiaTheme = UITheme.Create(ColorblindMode.Deuteranopia);
            var protanopiaTheme = UITheme.Create(ColorblindMode.Protanopia);
            var tritanopiaTheme = UITheme.Create(ColorblindMode.Tritanopia);

            // Verify standard red vs deuteranopia rust-orange vs protanopia vibrant-orange
            Assert.NotEqual(standardTheme.HPBar.ToHex(), deuteranopiaTheme.HPBar.ToHex());
            Assert.NotEqual(standardTheme.HPBar.ToHex(), protanopiaTheme.HPBar.ToHex());
            Assert.NotEqual(deuteranopiaTheme.HPBar.ToHex(), protanopiaTheme.HPBar.ToHex());

            // Tritanopia uses teal SP bar instead of dark blue
            Assert.Equal((byte)40, tritanopiaTheme.SPBar.R);
            Assert.Equal((byte)200, tritanopiaTheme.SPBar.G);
            Assert.Equal((byte)180, tritanopiaTheme.SPBar.B);
        }

        [Fact]
        public void UIRoot_LayoutSwitching_PreservesHUDStateAndControllers()
        {
            var net = new MockNetworkClient();
            var engine = new GameEngine(net);
            var hud = new HUDController(engine)
            {
                CurrentHP = 8500,
                MaxHP = 10000,
                CurrentSP = 3200,
                MaxSP = 4000,
                TargetVID = 7001,
                TargetName = "Beran-Setaou"
            };

            var root = new UIRoot();

            // 1. Initial Classic Layout
            Assert.Equal(UILayoutType.Classic, root.CurrentLayout);
            Assert.IsType<ClassicHUDView>(root.ActiveView);

            root.UpdateHUD(hud);
            var classic = (ClassicHUDView)root.ActiveView;
            Assert.Equal(0.85f, classic.HPPercent);
            Assert.Equal(0.80f, classic.SPPercent);
            Assert.Contains("Beran-Setaou", classic.TargetText);

            // 2. Switch to Clean (Action) layout
            root.SetLayout(UILayoutType.Clean);
            Assert.Equal(UILayoutType.Clean, root.CurrentLayout);
            Assert.IsType<CleanHUDView>(root.ActiveView);

            root.UpdateHUD(hud);
            var clean = (CleanHUDView)root.ActiveView;
            Assert.Equal(0.85f, clean.HPPercent);
            Assert.Equal(0.80f, clean.SPPercent);
            Assert.True(clean.ShowTargetBar);
            Assert.Equal("Beran-Setaou", clean.TargetName);

            // 3. Switch to Touch Mobile layout
            root.SetLayout(UILayoutType.TouchMobile);
            Assert.Equal(UILayoutType.TouchMobile, root.CurrentLayout);
            Assert.IsType<TouchHUDView>(root.ActiveView);

            root.UpdateHUD(hud);
            var touch = (TouchHUDView)root.ActiveView;
            Assert.Equal(0.85f, touch.HPPercent);
            Assert.Equal(0.80f, touch.SPPercent);
            Assert.True(touch.HasTarget);
            Assert.Equal("Beran-Setaou", touch.TargetName);

            // Verify underlying controller data was not corrupted or lost across switches
            Assert.Equal(8500, hud.CurrentHP);
            Assert.Equal(10000, hud.MaxHP);
            Assert.Equal(3200, hud.CurrentSP);
            Assert.Equal(4000, hud.MaxSP);
            Assert.Equal((uint)7001, hud.TargetVID);
            Assert.Equal("Beran-Setaou", hud.TargetName);
        }

        [Fact]
        public void TouchHUDView_AppliesSafeAreaInsetsToThumbZones()
        {
            var net = new MockNetworkClient();
            var engine = new GameEngine(net);
            var hud = new HUDController(engine);
            var manager = new UIProfileManager();

            var profile = new UIProfile
            {
                SelectedLayout = UILayoutType.TouchMobile,
                SafeAreaTop = 48,
                SafeAreaBottom = 34,
                SafeAreaLeft = 25,
                SafeAreaRight = 25
            };
            manager.ApplyProfile(profile);

            var root = new UIRoot(manager);
            root.UpdateHUD(hud);

            var touch = root.TouchView;
            Assert.Equal(40 + 25, touch.JoystickMarginLeft);
            Assert.Equal(40 + 34, touch.JoystickMarginBottom);
            Assert.Equal(40 + 25, touch.ActionMarginRight);
            Assert.Equal(40 + 34, touch.ActionMarginBottom);
            Assert.Equal(20 + 48, touch.HeaderMarginTop);
        }

        [Fact]
        public void LayoutSelectorController_RecommendsPlatformAppropriateLayout()
        {
            var root = new UIRoot();

            // Mobile platform recommendation
            var mobileSelector = new LayoutSelectorController(root.ProfileManager, root, DeviceCategory.Mobile);
            Assert.Equal(UILayoutType.TouchMobile, mobileSelector.RecommendedLayout);

            // Desktop platform recommendation
            var desktopSelector = new LayoutSelectorController(root.ProfileManager, root, DeviceCategory.Desktop);
            Assert.Equal(UILayoutType.Classic, desktopSelector.RecommendedLayout);

            // Web browser platform recommendation
            var webSelector = new LayoutSelectorController(root.ProfileManager, root, DeviceCategory.WebBrowser);
            Assert.Equal(UILayoutType.Clean, webSelector.RecommendedLayout);

            // Confirming selection persists to root and profile
            mobileSelector.ConfirmSelection(UILayoutType.TouchMobile);
            Assert.Equal(UILayoutType.TouchMobile, root.CurrentLayout);
            Assert.True(root.ProfileManager.CurrentProfile.FirstTimeCompleted);
        }

        [Fact]
        public void UIProfile_SecurityRule_NeverContainsSensitivePasswordOrTokenData()
        {
            var manager = new UIProfileManager();
            string json = manager.SerializeProfile(manager.CurrentProfile);

            Assert.DoesNotContain("password", json, StringComparison.OrdinalIgnoreCase);
            Assert.DoesNotContain("token", json, StringComparison.OrdinalIgnoreCase);
            Assert.DoesNotContain("passwd", json, StringComparison.OrdinalIgnoreCase);
            Assert.DoesNotContain("secret", json, StringComparison.OrdinalIgnoreCase);
        }
    }
}
