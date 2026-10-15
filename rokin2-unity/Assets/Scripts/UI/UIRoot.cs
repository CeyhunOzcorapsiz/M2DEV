using System;

namespace Rokin2.UI
{
    public enum UILayoutType
    {
        Classic = 0,
        Clean = 1,
        TouchMobile = 2
    }

    public class UIRoot
    {
        public UIProfileManager ProfileManager { get; }
        public UILayoutType CurrentLayout => ProfileManager.CurrentProfile.SelectedLayout;
        public float UIScale => ProfileManager.CurrentProfile.UIScale;
        public bool IsTouchMode => CurrentLayout == UILayoutType.TouchMobile;

        public ClassicHUDView ClassicView { get; } = new();
        public CleanHUDView CleanView { get; } = new();
        public TouchHUDView TouchView { get; } = new();

        public IHUDView ActiveView => CurrentLayout switch
        {
            UILayoutType.Clean => CleanView,
            UILayoutType.TouchMobile => TouchView,
            _ => ClassicView
        };

        public event Action<UILayoutType>? OnLayoutChanged;

        public UIRoot(UIProfileManager? profileManager = null)
        {
            ProfileManager = profileManager ?? new UIProfileManager();
            ProfileManager.OnProfileChanged += HandleProfileChanged;
        }

        private void HandleProfileChanged(UIProfile profile)
        {
            OnLayoutChanged?.Invoke(profile.SelectedLayout);
        }

        public void SetLayout(UILayoutType layout)
        {
            if (CurrentLayout != layout)
            {
                var profile = ProfileManager.CurrentProfile.Clone();
                profile.SelectedLayout = layout;
                ProfileManager.ApplyProfile(profile);
            }
        }

        public void UpdateHUD(HUDController controller)
        {
            ActiveView.UpdateHUD(controller, ProfileManager.CurrentProfile, ProfileManager.CurrentTheme);
        }
    }
}
