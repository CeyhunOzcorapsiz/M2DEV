using System.IO;
using System.Runtime.Serialization.Json;
using System.Text;
namespace Rokin2 {
    // BCL serializer available on .NET Standard 2.1; no net9-only Unity dependency.
    public static class ProfileJson {
        public static string Serialize<T>(T value) {
            using var stream=new MemoryStream();
            new DataContractJsonSerializer(typeof(T)).WriteObject(stream,value);
            return Encoding.UTF8.GetString(stream.ToArray());
        }
        public static T? Deserialize<T>(string json) where T:class {
            using var stream=new MemoryStream(Encoding.UTF8.GetBytes(json));
            return new DataContractJsonSerializer(typeof(T)).ReadObject(stream) as T;
        }
    }
}
