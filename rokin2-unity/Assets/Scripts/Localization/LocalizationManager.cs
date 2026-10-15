using System;
using System.Collections.Generic;

namespace Rokin2.Localization
{
    public enum Language
    {
        Turkish = 0,
        English = 1
    }

    public class LocalizationManager
    {
        private static LocalizationManager? _instance;
        public static LocalizationManager Instance => _instance ??= new LocalizationManager();

        public Language CurrentLanguage { get; private set; } = Language.Turkish;
        public event Action<Language>? OnLanguageChanged;

        private readonly Dictionary<string, Dictionary<Language, string>> _catalog = new(StringComparer.OrdinalIgnoreCase);

        public LocalizationManager()
        {
            RegisterCoreStrings();
        }

        public void SetLanguage(Language lang)
        {
            if (CurrentLanguage != lang)
            {
                CurrentLanguage = lang;
                OnLanguageChanged?.Invoke(lang);
            }
        }

        private static readonly System.Globalization.CultureInfo TurkishCulture = new("tr-TR");
        private static readonly System.Globalization.CultureInfo EnglishCulture = System.Globalization.CultureInfo.InvariantCulture;

        private System.Globalization.CultureInfo ActiveCulture => CurrentLanguage == Language.Turkish ? TurkishCulture : EnglishCulture;

        public void AddString(string key, string trText, string enText)
        {
            _catalog[key] = new Dictionary<Language, string>
            {
                [Language.Turkish] = trText,
                [Language.English] = enText
            };
        }

        public string Get(string key, params object[] args)
        {
            if (_catalog.TryGetValue(key, out var dict))
            {
                if (dict.TryGetValue(CurrentLanguage, out var text))
                {
                    return args.Length > 0 ? string.Format(ActiveCulture, text, args) : text;
                }
                if (dict.TryGetValue(Language.English, out var fallback))
                {
                    return args.Length > 0 ? string.Format(EnglishCulture, fallback, args) : fallback;
                }
            }

            return args.Length > 0 ? string.Format(ActiveCulture, key, args) : key;
        }

        private void RegisterCoreStrings()
        {
            // HUD & Navigation
            AddString("ui.hud.character", "Karakter", "Character");
            AddString("ui.hud.inventory", "Envanter", "Inventory");
            AddString("ui.hud.skills", "Beceriler", "Skills");
            AddString("ui.hud.quests", "Görevler", "Quests");
            AddString("ui.hud.settings", "Ayarlar", "Settings");

            // Currencies
            AddString("currency.yang", "{0:N0} Yang", "{0:N0} Yang");
            AddString("currency.won", "{0} Won", "{0} Won");

            // Storage & Inventory
            AddString("ui.storage.title", "Envanter ve Depolar", "Inventory & Storage");
            AddString("ui.storage.page", "Sayfa {0}", "Page {0}");
            AddString("ui.storage.tab.upgrade", "Yükseltme", "Upgrade");
            AddString("ui.storage.tab.book", "Kitap", "Book");
            AddString("ui.storage.tab.stone", "Ruh Taşı", "Stone");
            AddString("ui.storage.tab.general", "Genel", "General");

            // Mailbox
            AddString("ui.mailbox.title", "Posta Kutusu", "Mailbox");
            AddString("ui.mailbox.unread", "{0} Okunmamış", "{0} Unread");
            AddString("ui.mailbox.claim", "Eki Al", "Claim Attachment");
            AddString("ui.mailbox.claimed", "Alındı", "Claimed");

            // Craft Route
            AddString("ui.craft.title", "Zanaat Rotası", "Craft Route");
            AddString("ui.craft.pity", "İlerleme Puanı (Pity): %{0}", "Progress (Pity): {0}%");
            AddString("ui.craft.guaranteed", "BU DENEME %100 GARANTİLİDİR", "THIS ATTEMPT IS 100% GUARANTEED");
            AddString("ui.craft.button", "Yükselt", "Refine");

            // Seal Vault
            AddString("ui.seal.title", "Mühür Kasası", "Seal Vault");
            AddString("ui.seal.resonance", "Aktif Rezonans Güçleri", "Active Resonance Powers");
            AddString("ui.seal.dust", "Mühür Tozu: {0:N0}", "Seal Dust: {0:N0}");

            // Dungeon Flow
            AddString("ui.dungeon.floor", "{0}. Kat", "Floor {0}");
            AddString("ui.dungeon.time_left", "Kalan Süre: {0}:{1:D2}", "Time Left: {0}:{1:D2}");
            AddString("ui.dungeon.cleared", "KAT TAMAMLANDI!", "STAGE CLEARED!");

            // Settings
            AddString("ui.settings.graphics", "Grafik Ayarları", "Graphics Settings");
            AddString("ui.settings.audio", "Ses Ayarları", "Audio Settings");
            AddString("ui.settings.language", "Dil Seçimi", "Language");
            AddString("ui.settings.apply", "Uygula", "Apply");
        }
    }
}
