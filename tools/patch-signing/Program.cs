using System.Security.Cryptography;
// Offline release tool. It never logs, uploads or commits the private key.
if(args.Length==2 && args[0]=="create-key") {
    using var key=ECDsa.Create(ECCurve.NamedCurves.nistP256);
    using(var file=new FileStream(args[1],FileMode.CreateNew,FileAccess.Write,FileShare.None)) {
        if(!OperatingSystem.IsWindows()) File.SetUnixFileMode(args[1],UnixFileMode.UserRead|UnixFileMode.UserWrite);
        var exported=key.ExportPkcs8PrivateKey();
        try {file.Write(exported);} finally {CryptographicOperations.ZeroMemory(exported);}
    }
    Console.WriteLine(Convert.ToBase64String(key.ExportSubjectPublicKeyInfo()));
} else if(args.Length==4 && args[0]=="sign") {
    var payload=File.ReadAllBytes(args[2]);
    if(payload.Length==0 || payload.Length>1024*1024) throw new InvalidDataException("Manifest size invalid");
    using var key=ECDsa.Create(); var privateKey=File.ReadAllBytes(args[1]);
    try {key.ImportPkcs8PrivateKey(privateKey,out int read);if(read!=privateKey.Length || key.KeySize!=256) throw new CryptographicException("P-256 key required");}
    finally {CryptographicOperations.ZeroMemory(privateKey);}
    File.WriteAllBytes(args[3],key.SignData(payload,HashAlgorithmName.SHA256));
    Console.WriteLine("Detached manifest signature written");
} else if(args.Length==5 && args[0]=="verify") {
    var manifest=Rokin2.Patch.PatchDeliveryManager.VerifySignedManifest(File.ReadAllBytes(args[1]),File.ReadAllBytes(args[2]),args[3],Version.Parse(args[4]));
    Console.WriteLine($"Release signature verified: {manifest.Version}, {manifest.Files.Count} files");
} else {Console.Error.WriteLine("create-key <private.pkcs8> | sign <private.pkcs8> <manifest.json> <manifest.sig> | verify <manifest.json> <manifest.sig> <install-root> <minimum-version>");return 2;}
return 0;
