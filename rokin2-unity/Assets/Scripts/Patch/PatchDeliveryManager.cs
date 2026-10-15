using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using System.Text;

namespace Rokin2.Patch
{
    public class PatchFileEntry
    {
        public string RelativePath { get; set; } = string.Empty;
        public long SizeBytes { get; set; }
        public string Sha256 { get; set; } = string.Empty;
    }

    public class PatchManifest
    {
        public string Version { get; set; } = "1.0.0";
        public List<PatchFileEntry> Files { get; set; } = new();

        public long TotalSizeBytes => Files.Sum(f => f.SizeBytes);
    }

    public class PatchDeliveryManager
    {
        public static string ComputeSha256(byte[] data)
        {
            using var sha = SHA256.Create();
            byte[] hash = sha.ComputeHash(data);
            var sb = new StringBuilder(hash.Length * 2);
            foreach (byte b in hash)
                sb.AppendFormat("{0:x2}", b);
            return sb.ToString();
        }

        public static List<PatchFileEntry> CalculateDelta(PatchManifest localManifest, PatchManifest remoteManifest)
        {
            var delta = new List<PatchFileEntry>();
            var localDict = localManifest.Files.ToDictionary(f => f.RelativePath, f => f, StringComparer.OrdinalIgnoreCase);

            foreach (var remoteFile in remoteManifest.Files)
            {
                if (!localDict.TryGetValue(remoteFile.RelativePath, out var localFile))
                {
                    // Missing locally -> must download
                    delta.Add(remoteFile);
                }
                else if (localFile.SizeBytes != remoteFile.SizeBytes ||
                         !string.Equals(localFile.Sha256, remoteFile.Sha256, StringComparison.OrdinalIgnoreCase))
                {
                    // Size or hash differs -> must download
                    delta.Add(remoteFile);
                }
            }

            return delta;
        }

        public static bool VerifyFileIntegrity(byte[] downloadedBytes, PatchFileEntry expected)
        {
            if (downloadedBytes.LongLength != expected.SizeBytes)
                return false;

            string computedHash = ComputeSha256(downloadedBytes);
            return string.Equals(computedHash, expected.Sha256, StringComparison.OrdinalIgnoreCase);
        }

        public static float CalculateProgress(long downloadedBytes, long totalBytes)
        {
            if (totalBytes <= 0) return 1.0f;
            return Math.Clamp((float)downloadedBytes / totalBytes, 0.0f, 1.0f);
        }
    }
}
