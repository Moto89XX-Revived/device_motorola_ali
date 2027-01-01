# Copyright (C) 2020 The LineageOS Project
# Copyright (C) 2020 The PixelExperience Project
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
# http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

$(call inherit-product, $(SRC_TARGET_DIR)/product/core_64_bit_only.mk)
$(call inherit-product, vendor/lineage/config/common_full_phone.mk)
$(call inherit-product, $(SRC_TARGET_DIR)/product/full_base_telephony.mk)
$(call inherit-product, $(LOCAL_PATH)/device.mk)

WITH_ADB_INSECURE := true

# Boot animation
TARGET_SCREEN_WIDTH := 1080
TARGET_SCREEN_HEIGHT := 2160
TARGET_BOOTANIMATION_HALF_RES := true

PRODUCT_BRAND := motorola
PRODUCT_DEVICE := ali
PRODUCT_MANUFACTURER := motorola
PRODUCT_MODEL := Moto G (6)
PRODUCT_NAME := lineage_ali

PRODUCT_BUILD_PROP_OVERRIDES += \
    BuildFingerprint="motorola/ali/ali:9/PPS29.118-11/aa435:user/release-keys" \
    BuildDesc="ali-user 9 PPS29.118-15-11-16 3afd9 release-keys" \
    DeviceName=ali
