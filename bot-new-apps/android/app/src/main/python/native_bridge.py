class NativeBridge:
    def _activity(self):
        from java import jclass

        activity = jclass("com.aqw.console.MainActivity").getInstance()
        if activity is None:
            raise RuntimeError("MainActivity is not available")
        return activity

    def permissions(self):
        activity = self._activity()
        return {
            "notifications": bool(activity.hasNotificationPermission()),
            "battery": bool(activity.isIgnoringBatteryOptimizations()),
            "oem": bool(activity.isBackgroundAllowed()),
        }

    def request_permission(self, kind):
        activity = self._activity()
        if kind == "notifications":
            activity.requestNotificationPermission()
        elif kind == "battery":
            activity.openBatterySettings()
        elif kind == "oem":
            activity.openAppSettings()
        else:
            raise ValueError("Unknown permission kind")

    def notify(self, title, text):
        activity = self._activity()
        activity.showNotification(str(title), str(text))


_bridge = None


def get_bridge():
    global _bridge
    if _bridge is None:
        _bridge = NativeBridge()
    return _bridge
