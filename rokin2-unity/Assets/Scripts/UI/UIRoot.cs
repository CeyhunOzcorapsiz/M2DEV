namespace Rokin2.UI
{
    public enum UILayoutType
    {
        Classic,
        Clean,
        TouchMobile
    }

    public class UIRoot
    {
        public UILayoutType CurrentLayout { get; private set; } = UILayoutType.Classic;
        public float UIScale { get; set; } = 1.0f;
        public bool IsTouchMode => CurrentLayout == UILayoutType.TouchMobile;

        public event System.Action<UILayoutType>? OnLayoutChanged;

        public void SetLayout(UILayoutType layout)
        {
            if (CurrentLayout != layout)
            {
                CurrentLayout = layout;
                OnLayoutChanged?.Invoke(CurrentLayout);
            }
        }
    }
}
