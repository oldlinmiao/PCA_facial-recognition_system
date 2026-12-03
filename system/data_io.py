from __future__ import annotations

# Keep this module as a compatibility entry.
# ORL-specific logic is physically separated to:
#   system/test_datasets/ORL_dataset/orl_data.py
from test_datasets.ORL_dataset.orl_data import (
    FaceSample,
    resolve_orl_root,
    list_subject_dirs,
    list_subject_image_paths,
    load_subject_images,
    get_subject_images,
    get_face_sample,
    build_orl_sample_table,
    get_orl_sample_row,
    build_fixed_split,
    get_dataset_summary,
    build_orl_data_by_person,
    get_orl_face_image,
)

# Backward-compatible aliases for old call sites.
build_data_by_person = build_orl_data_by_person
get_face_image = get_orl_face_image
