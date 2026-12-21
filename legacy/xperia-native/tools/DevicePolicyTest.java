// SPDX-License-Identifier: Apache-2.0
package org.yiuos.nativeui;

public final class DevicePolicyTest {
    private static void require(boolean condition) {
        if (!condition) throw new AssertionError("Device policy regression");
    }
    public static void main(String[] args) {
        require(DevicePolicy.supported(29, "hinoki", "G3112"));
        require(DevicePolicy.supported(29, "HINOKI", "generic"));
        require(DevicePolicy.supported(29, "generic", "G3112"));
        require(!DevicePolicy.supported(28, "hinoki", "G3112"));
        require(!DevicePolicy.supported(30, "hinoki", "G3112"));
        require(!DevicePolicy.supported(29, "j5y17lte", "SM-J530F"));
        require(!DevicePolicy.supported(29, null, null));
        require(DevicePolicy.inScope("com.android.systemui"));
        require(DevicePolicy.inScope("com.android.settings"));
        require(DevicePolicy.inScope("com.android.launcher3"));
        require(!DevicePolicy.inScope("android"));
        require(!DevicePolicy.inScope("com.android.phone"));
        require(!DevicePolicy.inScope("com.example.thirdparty"));
        require(DevicePolicy.report(29,"hinoki","G3112","10","test","arm64-v8a")
                .contains("not hardware validated"));
        System.out.println("14 device and scope checks passed");
    }
}
