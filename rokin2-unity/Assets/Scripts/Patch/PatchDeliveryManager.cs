using System;
using System.Collections.Generic;
using System.Collections.ObjectModel;
using System.IO;
using System.Linq;
using System.Runtime.Serialization;
using System.Runtime.Serialization.Json;
using System.Security.Cryptography;
using System.Text;

namespace Rokin2.Patch
{
    [DataContract]
    public sealed class PatchFileEntry
    {
        [DataMember(Name="path",IsRequired=true)] public string RelativePath { get; set; } = string.Empty;
        [DataMember(Name="size",IsRequired=true)] public long SizeBytes { get; set; }
        [DataMember(Name="sha256",IsRequired=true)] public string Sha256 { get; set; } = string.Empty;
    }
    [DataContract]
    public sealed class PatchManifest
    {
        [DataMember(Name="version",IsRequired=true)] public string Version { get; set; } = "1.0.0";
        [DataMember(Name="files",IsRequired=true)] public List<PatchFileEntry> Files { get; set; } = new();
    }
    public sealed class VerifiedPatchFile
    {
        public string RelativePath { get; }
        public long SizeBytes { get; }
        public string Sha256 { get; }
        internal VerifiedPatchFile(string path,long size,string hash) { RelativePath=path;SizeBytes=size;Sha256=hash; }
    }
    public sealed class VerifiedPatchManifest
    {
        public string Version { get; }
        public IReadOnlyList<VerifiedPatchFile> Files { get; }
        public string InstallRoot { get; }
        internal VerifiedPatchManifest(string version,string root,List<VerifiedPatchFile> files)
        { Version=version;InstallRoot=root;Files=new ReadOnlyCollection<VerifiedPatchFile>(files); }
    }
    public static class PatchDeliveryManager
    {
        // P-256 SubjectPublicKeyInfo. Private signing key is never shipped or committed.
        private const string ReleasePublicKey="MFkwEwYHKoZIzj0CAQYIKoZIzj0DAQcDQgAEJbRp133oEhGA5rRlLY8UqhTp91dQoE3yk9mIS/M/imSyBXCFsD/iZdXqLsjrW5QO+eQfTYV7pAS3n5Ebr93tTg==";
        public const int MaxManifestBytes=1024*1024;
        public static byte[] SerializeManifest(PatchManifest manifest)
        {
            using var stream=new MemoryStream();
            new DataContractJsonSerializer(typeof(PatchManifest)).WriteObject(stream,manifest);
            return stream.ToArray();
        }
        public static VerifiedPatchManifest VerifySignedManifest(byte[] payload,byte[] signature,string installRoot,Version minimumVersion)
            => VerifyWithKey(payload,signature,Convert.FromBase64String(ReleasePublicKey),installRoot,minimumVersion);
        // Test assembly uses ephemeral keys. The production entry point has no caller-selected trust key.
        internal static VerifiedPatchManifest VerifyWithKey(byte[] payload,byte[] signature,byte[] publicKey,string installRoot,Version minimumVersion)
        {
            if(payload==null || payload.Length==0 || payload.Length>MaxManifestBytes || signature==null || signature.Length!=64)
                throw new InvalidDataException("Manifest or signature size invalid");
            var snapshot=(byte[])payload.Clone();
            using var key=ECDsa.Create();
            key.ImportSubjectPublicKeyInfo(publicKey,out int read);
            if(read!=publicKey.Length || key.KeySize!=256 || !key.VerifyData(snapshot,signature,HashAlgorithmName.SHA256))
                throw new CryptographicException("Patch manifest signature rejected");
            using var stream=new MemoryStream(snapshot,false);
            var serializer=new DataContractJsonSerializer(typeof(PatchManifest),new DataContractJsonSerializerSettings { MaxItemsInObjectGraph=100000 });
            var manifest=(PatchManifest?)serializer.ReadObject(stream);
            if(manifest==null || !Version.TryParse(manifest.Version,out var version) || minimumVersion==null || version<minimumVersion || manifest.Files==null || manifest.Files.Count>4096)
                throw new InvalidDataException("Manifest version or file count invalid");
            var root=Path.GetFullPath(installRoot);
            if(!Directory.Exists(root)) throw new DirectoryNotFoundException(root);
            var paths=new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            var files=new List<VerifiedPatchFile>();
            long total=0;
            foreach(var entry in manifest.Files) {
                if(entry==null || entry.SizeBytes<0 || entry.SizeBytes>16L*1024*1024*1024 || !ValidHash(entry.Sha256))
                    throw new InvalidDataException("Manifest entry invalid");
                string path=NormalizeRelativePath(entry.RelativePath);
                ResolveInstallPath(root,path);
                if(!paths.Add(path)) throw new InvalidDataException("Duplicate patch path");
                total=checked(total+entry.SizeBytes);
                files.Add(new VerifiedPatchFile(path,entry.SizeBytes,entry.Sha256.ToLowerInvariant()));
            }
            // A manifest cannot treat a file as the parent directory of another file.
            foreach(var path in paths) {
                int slash=path.IndexOf('/');
                while(slash>=0) { if(paths.Contains(path.Substring(0,slash))) throw new InvalidDataException("Conflicting patch paths"); slash=path.IndexOf('/',slash+1); }
            }
            return new VerifiedPatchManifest(manifest.Version,root,files);
        }
        private static bool ValidHash(string hash) => hash!=null && hash.Length==64 && hash.All(c=>(c>='0'&&c<='9')||(c>='a'&&c<='f')||(c>='A'&&c<='F'));
        private static string NormalizeRelativePath(string path)
        {
            if(string.IsNullOrWhiteSpace(path) || path.Length>240 || Path.IsPathRooted(path)) throw new InvalidDataException("Relative patch path required");
            path=path.Replace('\\','/').Normalize(NormalizationForm.FormC);
            foreach(char c in path) if(char.IsControl(c) || ":*?\"<>|%".IndexOf(c)>=0) throw new InvalidDataException("Invalid patch path character");
            foreach(string part in path.Split('/')) {
                if(part.Length==0 || part=="." || part==".." || part.EndsWith(".",StringComparison.Ordinal) || part.EndsWith(" ",StringComparison.Ordinal))
                    throw new InvalidDataException("Ambiguous patch path");
                string device=part.Split('.')[0].ToUpperInvariant();
                if(device=="CON" || device=="PRN" || device=="AUX" || device=="NUL" ||
                   (device.Length==4 && (device.StartsWith("COM",StringComparison.Ordinal)||device.StartsWith("LPT",StringComparison.Ordinal)) && device[3]>='1' && device[3]<='9'))
                    throw new InvalidDataException("Reserved patch path");
            }
            return path;
        }
        public static string ResolveInstallPath(string installRoot,string relativePath)
        {
            string root=Path.GetFullPath(installRoot);
            string path=NormalizeRelativePath(relativePath);
            string prefix=root.TrimEnd(Path.DirectorySeparatorChar,Path.AltDirectorySeparatorChar)+Path.DirectorySeparatorChar;
            string full=Path.GetFullPath(Path.Combine(prefix,path.Replace('/',Path.DirectorySeparatorChar)));
            var comparison=Path.DirectorySeparatorChar=='\\'?StringComparison.OrdinalIgnoreCase:StringComparison.Ordinal;
            if(!full.StartsWith(prefix,comparison)) throw new InvalidDataException("Patch path escaped install root");
            // Reject symlinks/junctions, including ancestors of the installation itself.
            string current=Path.GetPathRoot(full)!;
            foreach(string part in full.Substring(current.Length).Split(Path.DirectorySeparatorChar)) {
                current=Path.Combine(current,part);
                try { if((File.GetAttributes(current)&FileAttributes.ReparsePoint)!=0) throw new InvalidDataException("Patch path contains a link"); }
                catch(FileNotFoundException) { }
                catch(DirectoryNotFoundException) { }
            }
            return full;
        }
        public static string ComputeSha256(byte[] data)
        {
            using var sha=SHA256.Create();
            return BitConverter.ToString(sha.ComputeHash(data)).Replace("-","").ToLowerInvariant();
        }
        // Only a verified immutable remote manifest can create a download plan.
        public static List<VerifiedPatchFile> CalculateDelta(PatchManifest local,VerifiedPatchManifest remote)
        {
            if(remote==null) throw new ArgumentNullException(nameof(remote));
            var localFiles=new Dictionary<string,PatchFileEntry>(StringComparer.OrdinalIgnoreCase);
            var ambiguous=new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            if(local?.Files!=null) foreach(var entry in local.Files) {
                if(entry==null) continue;
                string path;
                try {path=NormalizeRelativePath(entry.RelativePath);} catch(InvalidDataException){continue;}
                if(localFiles.ContainsKey(path)) {localFiles.Remove(path);ambiguous.Add(path);}
                else if(!ambiguous.Contains(path)) localFiles.Add(path,entry);
            }
            var delta=new List<VerifiedPatchFile>();
            foreach(var entry in remote.Files) {
                ResolveInstallPath(remote.InstallRoot,entry.RelativePath); // recheck links at planning time
                if(!localFiles.TryGetValue(entry.RelativePath,out var existing) || existing.SizeBytes!=entry.SizeBytes || !string.Equals(existing.Sha256,entry.Sha256,StringComparison.OrdinalIgnoreCase)) delta.Add(entry);
            }
            return delta;
        }
        public static bool VerifyFileIntegrity(byte[] bytes,VerifiedPatchFile expected) => bytes!=null && expected!=null && bytes.LongLength==expected.SizeBytes && string.Equals(ComputeSha256(bytes),expected.Sha256,StringComparison.OrdinalIgnoreCase);
        public static float CalculateProgress(long downloadedBytes,long totalBytes) => totalBytes<=0?1f:Math.Clamp((float)downloadedBytes/totalBytes,0f,1f);
    }
}
