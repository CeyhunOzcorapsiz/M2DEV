using Rokin2.Settings;
using Xunit;

namespace Rokin2.Protocol.Tests
{
    public class GraphicsSettingsTests
    {
        [Fact]
        public void GraphicsSettings_DefaultValues_AdhereToSpecification()
        {
            var g = new GraphicsSettings();
            Assert.Equal(1.0f, g.RenderScale);
            Assert.Equal(ShadowQualityLevel.Medium, g.Shadows);
            Assert.Equal(60.0f, g.ShadowDistance);
            Assert.Equal(TextureQualityLevel.Full, g.Textures);
            Assert.Equal(VFXBudgetMode.All, g.VFXBudget);
            Assert.Equal(60, g.TargetFPS);
            Assert.False(g.VSync);
            Assert.Equal(AntiAliasingMode.FXAA, g.AntiAliasing);
            Assert.True(g.CameraShake);
            Assert.True(g.HitStop);
            Assert.Equal(DamageNumberDisplay.Full, g.DamageNumbers);
        }

        [Fact]
        public void AudioSettings_DefaultValues_AdhereToSpecification()
        {
            var a = new AudioSettings();
            Assert.Equal(80, a.MasterVolume);
            Assert.Equal(60, a.MusicVolume);
            Assert.Equal(75, a.SFXVolume);
            Assert.Equal(80, a.VoiceVolume);
            Assert.Equal(70, a.UIVolume);
            Assert.True(a.MuteInBackground);
        }

        [Fact]
        public void SettingsProfileManager_SerializationRoundtrip()
        {
            var manager = new SettingsProfileManager();

            var customG = new GraphicsSettings
            {
                RenderScale = 0.75f,
                Shadows = ShadowQualityLevel.High,
                ShadowDistance = 120.0f,
                Textures = TextureQualityLevel.Half,
                VFXBudget = VFXBudgetMode.PartyOnly,
                TargetFPS = 120,
                VSync = true,
                AntiAliasing = AntiAliasingMode.SMAA,
                CameraShake = false,
                HitStop = false,
                DamageNumbers = DamageNumberDisplay.Compact
            };

            var customA = new AudioSettings
            {
                MasterVolume = 50,
                MusicVolume = 30,
                SFXVolume = 90,
                VoiceVolume = 60,
                UIVolume = 40,
                MuteInBackground = false
            };

            manager.ApplyGraphics(customG);
            manager.ApplyAudio(customA);

            string json = manager.SerializeSettings();
            Assert.NotNull(json);

            var newManager = new SettingsProfileManager();
            newManager.LoadFromJson(json);

            Assert.Equal(0.75f, newManager.Graphics.RenderScale);
            Assert.Equal(ShadowQualityLevel.High, newManager.Graphics.Shadows);
            Assert.Equal(120.0f, newManager.Graphics.ShadowDistance);
            Assert.Equal(TextureQualityLevel.Half, newManager.Graphics.Textures);
            Assert.Equal(VFXBudgetMode.PartyOnly, newManager.Graphics.VFXBudget);
            Assert.Equal(120, newManager.Graphics.TargetFPS);
            Assert.True(newManager.Graphics.VSync);
            Assert.Equal(AntiAliasingMode.SMAA, newManager.Graphics.AntiAliasing);
            Assert.False(newManager.Graphics.CameraShake);
            Assert.False(newManager.Graphics.HitStop);
            Assert.Equal(DamageNumberDisplay.Compact, newManager.Graphics.DamageNumbers);

            Assert.Equal(50, newManager.Audio.MasterVolume);
            Assert.Equal(30, newManager.Audio.MusicVolume);
            Assert.Equal(90, newManager.Audio.SFXVolume);
            Assert.Equal(60, newManager.Audio.VoiceVolume);
            Assert.Equal(40, newManager.Audio.UIVolume);
            Assert.False(newManager.Audio.MuteInBackground);
        }

        [Fact]
        public void SettingsProfileManager_CorruptOrEmptyJson_RecoversCleanDefaults()
        {
            var manager = new SettingsProfileManager();

            // Empty input
            manager.LoadFromJson(string.Empty);
            Assert.Equal(1.0f, manager.Graphics.RenderScale);
            Assert.Equal(80, manager.Audio.MasterVolume);

            // Corrupt JSON syntax
            manager.LoadFromJson("{ this is: invalid [ JSON }");
            Assert.Equal(1.0f, manager.Graphics.RenderScale);
            Assert.Equal(80, manager.Audio.MasterVolume);

            // Clamping out-of-bounds numbers
            string outOfBounds = @"{
                ""Graphics"": { ""RenderScale"": 5.0, ""ShadowDistance"": 500.0, ""TargetFPS"": 999 },
                ""Audio"": { ""MasterVolume"": 250, ""MusicVolume"": -50 }
            }";
            manager.LoadFromJson(outOfBounds);

            Assert.Equal(1.5f, manager.Graphics.RenderScale);      // Clamped to 1.5
            Assert.Equal(150.0f, manager.Graphics.ShadowDistance); // Clamped to 150
            Assert.Equal(60, manager.Graphics.TargetFPS);          // Clamped to default 60
            Assert.Equal(100, manager.Audio.MasterVolume);         // Clamped to 100
            Assert.Equal(0, manager.Audio.MusicVolume);            // Clamped to 0
        }

        [Fact]
        public void VFXBudget_BossTelegraphInvariant_NeverFiltered()
        {
            var g = new GraphicsSettings();

            // 1. Minimal VFX Budget
            g.VFXBudget = VFXBudgetMode.Minimal;
            // Boss danger marker must ALWAYS render
            Assert.True(g.ShouldRenderEffect(isBossTelegraph: true, isLocalPlayer: false, isPartyMember: false));
            // Self effect renders
            Assert.True(g.ShouldRenderEffect(isBossTelegraph: false, isLocalPlayer: true, isPartyMember: false));
            // Party effect does NOT render
            Assert.False(g.ShouldRenderEffect(isBossTelegraph: false, isLocalPlayer: false, isPartyMember: true));
            // Other entity effect does NOT render
            Assert.False(g.ShouldRenderEffect(isBossTelegraph: false, isLocalPlayer: false, isPartyMember: false));

            // 2. PartyOnly VFX Budget
            g.VFXBudget = VFXBudgetMode.PartyOnly;
            Assert.True(g.ShouldRenderEffect(isBossTelegraph: true, isLocalPlayer: false, isPartyMember: false));
            Assert.True(g.ShouldRenderEffect(isBossTelegraph: false, isLocalPlayer: true, isPartyMember: false));
            Assert.True(g.ShouldRenderEffect(isBossTelegraph: false, isLocalPlayer: false, isPartyMember: true));
            Assert.False(g.ShouldRenderEffect(isBossTelegraph: false, isLocalPlayer: false, isPartyMember: false));

            // 3. All VFX Budget
            g.VFXBudget = VFXBudgetMode.All;
            Assert.True(g.ShouldRenderEffect(isBossTelegraph: false, isLocalPlayer: false, isPartyMember: false));
        }

        [Fact]
        public void SettingsProfileManager_EventDispatch_NotifiesSubscribers()
        {
            var manager = new SettingsProfileManager();
            bool graphicsNotified = false;
            bool audioNotified = false;

            manager.OnGraphicsChanged += _ => graphicsNotified = true;
            manager.OnAudioChanged += _ => audioNotified = true;

            manager.ApplyGraphics(new GraphicsSettings { TargetFPS = 30 });
            Assert.True(graphicsNotified);
            Assert.Equal(30, manager.Graphics.TargetFPS);

            manager.ApplyAudio(new AudioSettings { MasterVolume = 25 });
            Assert.True(audioNotified);
            Assert.Equal(25, manager.Audio.MasterVolume);
        }
    }
}
