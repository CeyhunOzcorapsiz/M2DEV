using System;
using System.Runtime.Serialization;
using System.IO;

namespace Rokin2.Settings
{
    [Serializable, DataContract]
    public class SettingsContainer
    {
        [DataMember]
        public int Version { get; set; } = 1;
        [DataMember]
        public GraphicsSettings Graphics { get; set; } = new();
        [DataMember]
        public AudioSettings Audio { get; set; } = new();
    }

    public class SettingsProfileManager
    {

        public GraphicsSettings Graphics { get; private set; } = new();
        public AudioSettings Audio { get; private set; } = new();

        public event Action<GraphicsSettings>? OnGraphicsChanged;
        public event Action<AudioSettings>? OnAudioChanged;

        public SettingsProfileManager()
        {
            Graphics.ResetToDefaults();
            Audio.ResetToDefaults();
        }

        public void ApplyGraphics(GraphicsSettings graphics)
        {
            graphics.ValidateAndClamp();
            Graphics = graphics;
            OnGraphicsChanged?.Invoke(Graphics);
        }

        public void ApplyAudio(AudioSettings audio)
        {
            audio.ValidateAndClamp();
            Audio = audio;
            OnAudioChanged?.Invoke(Audio);
        }

        public string SerializeSettings()
        {
            Graphics.ValidateAndClamp();
            Audio.ValidateAndClamp();

            var container = new SettingsContainer
            {
                Version = 1,
                Graphics = Graphics,
                Audio = Audio
            };

            return ProfileJson.Serialize(container);
        }

        public void LoadFromJson(string json)
        {
            if (string.IsNullOrWhiteSpace(json))
            {
                ApplyGraphics(new GraphicsSettings());
                ApplyAudio(new AudioSettings());
                return;
            }

            try
            {
                var container = ProfileJson.Deserialize<SettingsContainer>(json);
                if (container != null)
                {
                    ApplyGraphics(container.Graphics ?? new GraphicsSettings());
                    ApplyAudio(container.Audio ?? new AudioSettings());
                    return;
                }
            }
            catch (Exception)
            {
                // Fall back to clean defaults
            }

            ApplyGraphics(new GraphicsSettings());
            ApplyAudio(new AudioSettings());
        }

        public void LoadFromFile(string filePath)
        {
            try
            {
                if (File.Exists(filePath))
                {
                    string json = File.ReadAllText(filePath);
                    LoadFromJson(json);
                    return;
                }
            }
            catch (Exception)
            {
                // Fall back safely
            }

            ApplyGraphics(new GraphicsSettings());
            ApplyAudio(new AudioSettings());
        }

        public void SaveToFile(string filePath)
        {
            try
            {
                string? dir = Path.GetDirectoryName(filePath);
                if (!string.IsNullOrEmpty(dir) && !Directory.Exists(dir))
                {
                    Directory.CreateDirectory(dir);
                }

                string json = SerializeSettings();
                File.WriteAllText(filePath, json);
            }
            catch (Exception)
            {
                // Ignore IO errors
            }
        }
    }
}
