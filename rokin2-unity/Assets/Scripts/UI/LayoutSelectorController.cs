using System;

namespace Rokin2.UI
{
    public enum DeviceCategory
    {
        Desktop,
        Mobile,
        WebBrowser
    }

    public class LayoutSelectorController
    {
        private readonly UIProfileManager _profileManager;
        private readonly UIRoot _uiRoot;

        public UILayoutType PreviewLayout { get; private set; }
        public DeviceCategory DetectedPlatform { get; private set; }
        public UILayoutType RecommendedLayout { get; private set; }

        public event Action<UILayoutType>? OnPreviewChanged;

        public LayoutSelectorController(UIProfileManager profileManager, UIRoot uiRoot, DeviceCategory detectedPlatform)
        {
            _profileManager = profileManager;
            _uiRoot = uiRoot;
            DetectedPlatform = detectedPlatform;

            RecommendedLayout = detectedPlatform switch
            {
                DeviceCategory.Mobile => UILayoutType.TouchMobile,
                DeviceCategory.WebBrowser => UILayoutType.Clean,
                _ => UILayoutType.Classic
            };

            PreviewLayout = _profileManager.CurrentProfile.FirstTimeCompleted
                ? _profileManager.CurrentProfile.SelectedLayout
                : RecommendedLayout;
        }

        public void SetPreview(UILayoutType layout)
        {
            PreviewLayout = layout;
            OnPreviewChanged?.Invoke(PreviewLayout);
        }

        public void ConfirmSelection(UILayoutType chosenLayout)
        {
            var profile = _profileManager.CurrentProfile.Clone();
            profile.SelectedLayout = chosenLayout;
            profile.FirstTimeCompleted = true;

            _profileManager.ApplyProfile(profile);
            _uiRoot.SetLayout(chosenLayout);
        }
    }
}
