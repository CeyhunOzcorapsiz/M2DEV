using System.Security.Cryptography;
using System.Diagnostics;
using System.Text;
using Rokin2.Patch;
using Xunit;

namespace Rokin2.Protocol.Tests;

public sealed class PatchSecurityTests
{
    private sealed class TestRoot:IDisposable
    {
        public string Path {get;}=System.IO.Path.Combine(System.IO.Path.GetTempPath(),"rokin2-patch-test-"+Guid.NewGuid().ToString("N"));
        public TestRoot(){Directory.CreateDirectory(Path);}
        public void Dispose(){Directory.Delete(Path,true);}
    }
    private static PatchFileEntry Entry(string path="assets/core.pak") => new()
        { RelativePath=path,SizeBytes=4,Sha256=PatchDeliveryManager.ComputeSha256(Encoding.UTF8.GetBytes("data")) };
    private static VerifiedPatchManifest Signed(TestRoot root,params PatchFileEntry[] files)
    {
        using var key=ECDsa.Create(ECCurve.NamedCurves.nistP256);
        var manifest=new PatchManifest { Version="1.0.1",Files=files.ToList() };
        var payload=PatchDeliveryManager.SerializeManifest(manifest);
        return PatchDeliveryManager.VerifyWithKey(payload,key.SignData(payload,HashAlgorithmName.SHA256),key.ExportSubjectPublicKeyInfo(),root.Path,new Version(1,0,0));
    }
    [Fact]
    public void SignedManifest_VerifiesAndCannotBeChangedByMutableDto()
    {
        using var root=new TestRoot();var entry=Entry();var verified=Signed(root,entry);
        entry.RelativePath="../escape";entry.SizeBytes=999;
        var delta=PatchDeliveryManager.CalculateDelta(new PatchManifest(),verified);
        Assert.Single(delta);Assert.Equal("assets/core.pak",delta[0].RelativePath);
        Assert.True(PatchDeliveryManager.VerifyFileIntegrity(Encoding.UTF8.GetBytes("data"),delta[0]));
        Assert.False(PatchDeliveryManager.VerifyFileIntegrity(Encoding.UTF8.GetBytes("evil"),delta[0]));
    }
    [Fact]
    public void Signature_TamperingWrongKeyAndDowngradeAreRejected()
    {
        using var root=new TestRoot();using var key=ECDsa.Create(ECCurve.NamedCurves.nistP256);
        var payload=PatchDeliveryManager.SerializeManifest(new PatchManifest { Version="1.0.1",Files=new(){Entry()} });
        var signature=key.SignData(payload,HashAlgorithmName.SHA256);
        // The public production entry point never trusts a key chosen by the manifest sender.
        Assert.Throws<CryptographicException>(()=>PatchDeliveryManager.VerifySignedManifest(payload,signature,root.Path,new Version(1,0,0)));
        var changed=(byte[])payload.Clone();changed[^2]^=1;
        Assert.Throws<CryptographicException>(()=>PatchDeliveryManager.VerifyWithKey(changed,signature,key.ExportSubjectPublicKeyInfo(),root.Path,new Version(1,0,0)));
        Assert.Throws<InvalidDataException>(()=>PatchDeliveryManager.VerifyWithKey(payload,signature,key.ExportSubjectPublicKeyInfo(),root.Path,new Version(2,0,0)));
        Assert.Throws<InvalidDataException>(()=>PatchDeliveryManager.VerifyWithKey(payload,signature[..63],key.ExportSubjectPublicKeyInfo(),root.Path,new Version(1,0,0)));
    }
    [Theory]
    [InlineData("../escape.pak")]
    [InlineData("..\\escape.pak")]
    [InlineData("/root.pak")]
    [InlineData("C:\\escape.pak")]
    [InlineData("\\\\host\\share\\file.pak")]
    [InlineData("assets/../file.pak")]
    [InlineData("assets//file.pak")]
    [InlineData("file.pak:stream")]
    [InlineData("assets/CON.txt")]
    [InlineData("assets/LPT1")]
    [InlineData("assets/file.")]
    [InlineData("assets/file ")]
    [InlineData("assets/%2e%2e/file")]
    public void SignedManifest_RejectsUnsafePaths(string path)
    {
        using var root=new TestRoot();Assert.Throws<InvalidDataException>(()=>Signed(root,Entry(path)));
    }
    [Fact]
    public void RemoteDuplicateAndFileDirectoryConflictsAreRejected()
    {
        using var root=new TestRoot();
        Assert.Throws<InvalidDataException>(()=>Signed(root,Entry("Assets/a.pak"),Entry("assets/A.pak")));
        Assert.Throws<InvalidDataException>(()=>Signed(root,Entry("assets"),Entry("assets/a.pak")));
    }
    [Fact]
    public void LocalCaseDuplicatesAreRedownloadedWithoutDictionaryException()
    {
        using var root=new TestRoot();var remote=Signed(root,Entry());
        var local=new PatchManifest {Files=new(){Entry("ASSETS/core.pak"),Entry("assets/CORE.pak")}};
        Assert.Single(PatchDeliveryManager.CalculateDelta(local,remote));
        local.Files=new(){Entry()};Assert.Empty(PatchDeliveryManager.CalculateDelta(local,remote));
    }
    [Fact]
    public void ExistingLinkAndLinkIntroducedAfterVerificationAreRejected()
    {
        using var root=new TestRoot();using var outside=new TestRoot();
        var remote=Signed(root,Entry());var link=System.IO.Path.Combine(root.Path,"assets");
        if(OperatingSystem.IsWindows()){
            var start=new ProcessStartInfo("cmd.exe") {Arguments=$"/c mklink /J \"{link}\" \"{outside.Path}\"",UseShellExecute=false,CreateNoWindow=true,RedirectStandardOutput=true,RedirectStandardError=true};
            using var process=Process.Start(start)!;process.WaitForExit();Assert.Equal(0,process.ExitCode);
        }else Directory.CreateSymbolicLink(link,outside.Path);
        Assert.Throws<InvalidDataException>(()=>PatchDeliveryManager.CalculateDelta(new PatchManifest(),remote));
        Assert.Throws<InvalidDataException>(()=>Signed(root,Entry()));
        Directory.Delete(link); // remove the link itself, never the target
    }
}
