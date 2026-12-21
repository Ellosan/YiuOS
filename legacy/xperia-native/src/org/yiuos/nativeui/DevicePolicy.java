// SPDX-License-Identifier: Apache-2.0
package org.yiuos.nativeui;

import java.util.Locale;

final class DevicePolicy {
    private DevicePolicy() {}
    static boolean supported(int sdk, String device, String model) {
        return sdk == 29 && ("hinoki".equalsIgnoreCase(device) ||
                "G3112".equalsIgnoreCase(model));
    }
    static boolean inScope(String pkg) {
        return "com.android.systemui".equals(pkg) || "com.android.settings".equals(pkg) ||
                "com.android.launcher3".equals(pkg);
    }
    // Local diagnostic data only; never transmitted by the module.
    static String report(int sdk, String device, String model, String release,
                         String fingerprint, String abi) {
        return String.format(Locale.ROOT,
            "Android: %s (API %d)\nDevice: %s\nModel: %s\nABI: %s\nBuild: %s\nTarget check: %s",
            release, sdk, device, model, abi, fingerprint,
            supported(sdk, device, model) ? "matches preview target (not hardware validated)" :
            "unsupported; hooks will not run");
    }
}
