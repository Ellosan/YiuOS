# YiuOS for Sony Xperia XA1 (hinoki), on LineageOS 17.1 (Android 10).
#
# The build fingerprint comes from the inherited product: Sony's proprietary
# files expect the stock one.

$(call inherit-product, device/sony/hinoki/lineage_hinoki.mk)
$(call inherit-product, vendor/yiuos/legacy/hinoki/product.mk)

PRODUCT_NAME := yiuos_hinoki
PRODUCT_DEVICE := hinoki
PRODUCT_BRAND := YiuOS
PRODUCT_MODEL := Xperia XA1
PRODUCT_MANUFACTURER := Sony
