using System;
using System.IO;
using System.Text.Json;

namespace Rokin2.UI
{
    public class UIProfileManager
    {
        private static readonly JsonSerializerOptions JsonOptions = new()
        {
            WriteIndented = true,
            PropertyNameCaseInsensitive = true
        };

        public UIProfile CurrentProfile { get; private set; }
        public UITheme CurrentTheme { get; private set; }

        public event Action<UIProfile>? OnProfileChanged;
        public event Action<UITheme>? OnThemeChanged;

        public UIProfileManager()
        {
            CurrentProfile = new UIProfile();
            CurrentTheme = UITheme.Create(CurrentProfile.ColorblindMode, CurrentProfile.HighContrast, CurrentProfile.Opacity);
        }

        public void ApplyProfile(UIProfile profile)
        {
            profile.ValidateAndClamp();
            CurrentProfile = profile;
            CurrentTheme = UITheme.Create(profile.ColorblindMode, profile.HighContrast, profile.Opacity);

            OnProfileChanged?.Invoke(CurrentProfile);
            OnThemeChanged?.Invoke(CurrentTheme);
        }

        public string SerializeProfile(UIProfile profile)
        {
            profile.ValidateAndClamp();
            return JsonSerializer.Serialize(profile, JsonOptions);
        }

        public UIProfile DeserializeProfile(string json)
        {
            if (string.IsNullOrWhiteSpace(json))
            {
                var fallback = new UIProfile();
                return fallback;
            }

            try
            {
                var profile = JsonSerializer.Deserialize<UIProfile>(json, JsonOptions);
                if (profile == null)
                {
                    return new UIProfile();
                }

                profile.ValidateAndClamp();
                return profile;
            }
            catch (Exception)
            {
                // Robustness: Corrupt file gracefully falls back to default profile
                return new UIProfile();
            }
        }

        public void LoadFromJson(string json)
        {
            var profile = DeserializeProfile(json);
            ApplyProfile(profile);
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

            ApplyProfile(new UIProfile());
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

                string json = SerializeProfile(CurrentProfile);
                File.WriteAllText(filePath, json);
            }
            catch (Exception)
            {
                // Log or handle IO error
            }
        }
    }
}
