using System;
using System.Text;
using Rokin2.Localization;
using Rokin2.Network;
using Rokin2.Patch;
using Xunit;

namespace Rokin2.Protocol.Tests
{
    public class GlobalReadinessTests
    {
        [Fact]
        public void LocalizationManager_TR_EN_TranslationAndFallback()
        {
            var loc = new LocalizationManager();

            // Default language: Turkish
            loc.SetLanguage(Language.Turkish);
            Assert.Equal("Envanter", loc.Get("ui.hud.inventory"));
            Assert.Equal("150.000.000 Yang", loc.Get("currency.yang", 150_000_000L));

            // Switch to English
            Language? updatedLang = null;
            loc.OnLanguageChanged += lang => updatedLang = lang;

            loc.SetLanguage(Language.English);
            Assert.Equal(Language.English, updatedLang);
            Assert.Equal("Inventory", loc.Get("ui.hud.inventory"));
            Assert.Equal("150,000,000 Yang", loc.Get("currency.yang", 150_000_000L));

            // Unknown key returns key itself
            Assert.Equal("unknown.key", loc.Get("unknown.key"));
        }

        [Fact]
        public void NetworkResilience_ExponentialBackoffAndBuffer()
        {
            var resilience = new NetworkResilience();

            // Verify backoff progression
            Assert.Equal(1000, resilience.GetNextReconnectDelayMs());
            Assert.Equal(2000, resilience.GetNextReconnectDelayMs());
            Assert.Equal(4000, resilience.GetNextReconnectDelayMs());
            Assert.Equal(8000, resilience.GetNextReconnectDelayMs());
            Assert.Equal(16000, resilience.GetNextReconnectDelayMs());
            Assert.Equal(16000, resilience.GetNextReconnectDelayMs()); // Capped at MaxDelayMs

            resilience.ResetReconnectAttempts();
            Assert.Equal(1000, resilience.GetNextReconnectDelayMs());

            // Verify buffer
            byte[] packet1 = new byte[] { 1, 2, 3 };
            byte[] packet2 = new byte[] { 4, 5, 6 };

            Assert.False(resilience.EnqueuePacket(packet1));
            Assert.False(resilience.EnqueuePacket(packet2));
            Assert.Equal(0, resilience.BufferedPacketCount);

            var drained = resilience.DrainPendingBuffer();
            Assert.Empty(drained);
            Assert.Equal(0, resilience.BufferedPacketCount);
        }
    }
}
