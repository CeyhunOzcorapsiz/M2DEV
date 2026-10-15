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
        public void PatchDelivery_ManifestDeltaCalculation()
        {
            byte[] file1Bytes = Encoding.UTF8.GetBytes("Rokin2 Core Asset 1");
            byte[] file2Bytes = Encoding.UTF8.GetBytes("Rokin2 Core Asset 2");
            byte[] file2ModifiedBytes = Encoding.UTF8.GetBytes("Rokin2 Core Asset 2 Modified");

            string hash1 = PatchDeliveryManager.ComputeSha256(file1Bytes);
            string hash2 = PatchDeliveryManager.ComputeSha256(file2Bytes);
            string hash2Mod = PatchDeliveryManager.ComputeSha256(file2ModifiedBytes);

            var localManifest = new PatchManifest
            {
                Version = "1.0.0",
                Files = new()
                {
                    new PatchFileEntry { RelativePath = "asset1.pak", SizeBytes = file1Bytes.Length, Sha256 = hash1 },
                    new PatchFileEntry { RelativePath = "asset2.pak", SizeBytes = file2Bytes.Length, Sha256 = hash2 }
                }
            };

            var remoteManifest = new PatchManifest
            {
                Version = "1.0.1",
                Files = new()
                {
                    new PatchFileEntry { RelativePath = "asset1.pak", SizeBytes = file1Bytes.Length, Sha256 = hash1 }, // Identical
                    new PatchFileEntry { RelativePath = "asset2.pak", SizeBytes = file2ModifiedBytes.Length, Sha256 = hash2Mod }, // Modified
                    new PatchFileEntry { RelativePath = "asset3.pak", SizeBytes = 100, Sha256 = "dummyhash" } // New
                }
            };

            var delta = PatchDeliveryManager.CalculateDelta(localManifest, remoteManifest);
            Assert.Equal(2, delta.Count);
            Assert.Contains(delta, f => f.RelativePath == "asset2.pak");
            Assert.Contains(delta, f => f.RelativePath == "asset3.pak");

            // Integrity verification
            var targetEntry = new PatchFileEntry { RelativePath = "asset1.pak", SizeBytes = file1Bytes.Length, Sha256 = hash1 };
            Assert.True(PatchDeliveryManager.VerifyFileIntegrity(file1Bytes, targetEntry));
            Assert.False(PatchDeliveryManager.VerifyFileIntegrity(file2Bytes, targetEntry)); // Mismatched hash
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

            resilience.EnqueuePacket(packet1);
            resilience.EnqueuePacket(packet2);
            Assert.Equal(2, resilience.BufferedPacketCount);

            var drained = resilience.DrainPendingBuffer();
            Assert.Equal(2, drained.Count);
            Assert.Equal(0, resilience.BufferedPacketCount);
        }
    }
}
