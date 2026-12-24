LOCAL_PATH := vendor/yiuos/legacy/hinoki

ifeq ($(WITH_GMS),true)
    $(error YiuOS does not include Google apps. Unset WITH_GMS)
endif

# overlay/ holds the privacy settings. generated/ is written by
# tools/hinoki/prepare-assets.sh before the Android build starts.
PRODUCT_PACKAGE_OVERLAYS += \
    $(LOCAL_PATH)/overlay \
    $(LOCAL_PATH)/generated/overlay

# Android looks here before the base system's own boot animation.
PRODUCT_COPY_FILES += \
    $(LOCAL_PATH)/generated/bootanimation.zip:$(TARGET_COPY_OUT_PRODUCT)/media/bootanimation.zip

PRODUCT_PROPERTY_OVERRIDES += \
    ro.yiuos.version=0.4-hinoki \
    ro.yiuos.build.version=17.1 \
    ro.yiuos.releasetype=UNOFFICIAL \
    ro.yiuos.device=hinoki
