#!/usr/bin/env -S PYTHONPATH=../../../tools/extract-utils python3
#
# SPDX-FileCopyrightText: The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#

from extract_utils.fixups_blob import blob_fixup, blob_fixups_user_type
from extract_utils.fixups_lib import lib_fixup_remove, lib_fixups, lib_fixups_user_type
from extract_utils.main import ExtractUtils, ExtractUtilsModule
from extract_utils.tools import DEFAULT_PATCHELF_VERSION, patchelf_version_path_map
from extract_utils.utils import run_cmd


def set_soname(_ctx, _file, file_path, name, **_kwargs):
    run_cmd([
        patchelf_version_path_map[DEFAULT_PATCHELF_VERSION],
        '--set-soname',
        name,
        file_path,
    ])


# Keep the camera's stock 32-bit sensor stack distinct from the common
# vendor's 64-bit radio stack.
def camera_sensor_fixup(name, *deps):
    fixup = blob_fixup().call(set_soname, f'{name}_ali.so', need_tmp_dir=False)
    for dep in deps:
        fixup.replace_needed(f'{dep}.so', f'{dep}_ali.so')
    return fixup


ali_lib_fixups: lib_fixups_user_type = {
    **lib_fixups,
    'libgralloc1shim': lib_fixup_remove,
}

blob_fixups: blob_fixups_user_type = {
    'vendor/lib/hw/camera.msm8953.so': blob_fixup()
        .binary_regex_replace(rb'service\.bootanim\.exit', b'service.bootanim.hold')
        .remove_needed('android.frameworks.displayservice@1.0.so'),
    'vendor/lib/libgralloc1.so': blob_fixup()
        .replace_needed('libgrallocutils.so', 'libgralloc1shim.so'),
    'vendor/lib/libmot_gpu_mapper.so': blob_fixup()
        .replace_needed('libgui.so', 'libgui_shim_vendor.so')
        .add_needed('libgui_vendor.so')
        .add_needed('libcamera_graphicbuffer_shim.so')
        .binary_regex_replace(rb'(_ZNK?7android13)GraphicBuffer', rb'\1SandersBuffer'),
    'vendor/lib/libmmcamera_faceproc.so': blob_fixup()
        .clear_symbol_version('__aeabi_memcpy')
        .clear_symbol_version('__aeabi_memset')
        .clear_symbol_version('__gnu_Unwind_Find_exidx'),
    'vendor/lib/libmmcamera2_pproc_modules.so': blob_fixup()
        .binary_regex_replace(rb'ro\.product\.manufacturer', b'ro.product.nopefacturer'),
    'vendor/lib/libmmcamera_vstab_module.so': blob_fixup()
        .remove_needed('libwui.so')
        .remove_needed('libgui.so'),
    'vendor/lib/libmmcamera2_stats_modules.so': blob_fixup()
        .replace_needed('libsensor1.so', 'libsensor1_ali.so'),
    (
        'vendor/lib/libSonyDualPDLibrary.so',
        'vendor/lib/libSonyDualPDParam.so',
        'vendor/lib/libdualcameraddm.so',
        'vendor/lib/libmmcamera_hdr_gb_lib.so',
    ): blob_fixup().replace_needed('libstdc++.so', 'libstdc++_vendor.so'),
    'vendor/lib/libsensor1_ali.so': camera_sensor_fixup(
        'libsensor1', 'libqmi_cci', 'libqmi_common_so', 'libqmi_encdec',
    ),
    'vendor/lib/libqmi_cci_ali.so': camera_sensor_fixup(
        'libqmi_cci', 'libmdmdetect', 'libqmi_client_qmux', 'libqmi_encdec',
    ),
    'vendor/lib/libqmi_client_qmux_ali.so': camera_sensor_fixup(
        'libqmi_client_qmux', 'libdsutils', 'libidl', 'libqmiservices',
    ),
    'vendor/lib/libqmiservices_ali.so': camera_sensor_fixup('libqmiservices', 'libidl'),
    'vendor/lib/libdsutils_ali.so': camera_sensor_fixup('libdsutils', 'libmdmdetect'),
    'vendor/lib/libidl_ali.so': camera_sensor_fixup('libidl'),
    'vendor/lib/libmdmdetect_ali.so': camera_sensor_fixup('libmdmdetect'),
    'vendor/lib/libqmi_common_so_ali.so': camera_sensor_fixup('libqmi_common_so'),
    'vendor/lib/libqmi_encdec_ali.so': camera_sensor_fixup('libqmi_encdec'),
    'vendor/bin/hw/android.hardware.biometrics.fingerprint@2.1-fpcservice': blob_fixup()
        .binary_regex_replace(b'/firmware/image', b'/vendor/f/image')
        .binary_regex_replace(b'/sys/devices/soc\x00', b'/dev/fpc_sys_soc\x00')
        .replace_needed('libhidlbase.so', 'libhidlbase-v32.so'),
    'vendor/lib/com.fingerprints.extension@1.0.so': blob_fixup()
        .replace_needed('libhidlbase.so', 'libhidlbase-v32.so'),
}

module = ExtractUtilsModule(
    'ali',
    'motorola',
    blob_fixups=blob_fixups,
    lib_fixups=ali_lib_fixups,
    namespace_imports=[
        'device/motorola/ali',
        'device/motorola/msm8953-common',
        'hardware/motorola',
        'hardware/qcom-caf/msm8953',
        'vendor/motorola/msm8953-common',
        'vendor/qcom/opensource/commonsys/display',
        'vendor/qcom/opensource/display',
    ],
)

if __name__ == '__main__':
    ExtractUtils.device_with_common(module, 'msm8953-common', module.vendor).run()
