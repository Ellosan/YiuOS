    libnl_2

# MTKRC
PRODUCT_DEFAULT_PROPERTY_OVERRIDES += \
    ro.mtkrc.path=/vendor/etc/init/hw/ \
    ro.adb.secure=0

# Net
PRODUCT_PACKAGES += \
    netutils-wrapper-1.0

# Use one NFC HAL owner only. The AOSP HIDL wrapper works with Sony's legacy
