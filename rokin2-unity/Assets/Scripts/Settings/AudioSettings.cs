using System;
using System.Runtime.Serialization;

namespace Rokin2.Settings
{
    [Serializable, DataContract]
    public class AudioSettings
    {
        [DataMember]
        public int MasterVolume { get; set; } = 80;
        [DataMember]
        public int MusicVolume { get; set; } = 60;
        [DataMember]
        public int SFXVolume { get; set; } = 75;
        [DataMember]
        public int VoiceVolume { get; set; } = 80;
        [DataMember]
        public int UIVolume { get; set; } = 70;
        [DataMember]
        public bool MuteInBackground { get; set; } = true;

        public void ValidateAndClamp()
        {
            MasterVolume = Math.Clamp(MasterVolume, 0, 100);
            MusicVolume = Math.Clamp(MusicVolume, 0, 100);
            SFXVolume = Math.Clamp(SFXVolume, 0, 100);
            VoiceVolume = Math.Clamp(VoiceVolume, 0, 100);
            UIVolume = Math.Clamp(UIVolume, 0, 100);
        }

        public void ResetToDefaults()
        {
            MasterVolume = 80;
            MusicVolume = 60;
            SFXVolume = 75;
            VoiceVolume = 80;
            UIVolume = 70;
            MuteInBackground = true;
        }

        public AudioSettings Clone() => (AudioSettings)MemberwiseClone();
        [OnDeserializing] private void BeforeLoad(StreamingContext _) { ResetToDefaults(); }
    }
}
