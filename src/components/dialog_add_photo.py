from PIL import Image, ImageOps

import streamlit as st


def _load_photo(source):
    with Image.open(source, formats=("JPEG", "PNG")) as image:
        if image.width * image.height > 24_000_000:
            raise ValueError("Photo exceeds 24 megapixels")
        image.thumbnail((1920, 1920))
        return ImageOps.exif_transpose(image).convert("RGB")


def _add_photos(files):
    if len(files) + len(st.session_state.attendance_images) > 8:
        st.warning("Use up to eight photos per class. Clear the gallery to start again.")
        return
    try:
        photos = [_load_photo(file) for file in files]
    except (OSError, ValueError, Image.DecompressionBombError):
        st.error("Use a valid JPG or PNG up to 24 megapixels. Check each file and try again.")
        return
    st.session_state.attendance_images.extend(photos)
    st.toast("Photos added." if len(photos) > 1 else "Photo added.")
    st.rerun()


@st.dialog("Add classroom photos")
def add_photos_dialog():
    st.caption("Take or upload up to eight classroom photos. Review them before analysis.")
    if "photo_tab" not in st.session_state:
        st.session_state.photo_tab = "camera"
    sources = (
        ("camera", "Camera", ":material/photo_camera:"),
        ("upload", "Upload photos", ":material/upload:"),
    )
    for column, (source, label, icon) in zip(st.columns(2), sources):
        column.button(
            label,
            icon=icon,
            width="stretch",
            type="primary" if st.session_state.photo_tab == source else "tertiary",
            on_click=st.session_state.update,
            kwargs={"photo_tab": source},
        )

    if st.session_state.photo_tab == "camera":
        photo = st.camera_input("Keep students’ faces visible in the frame", key="dialog_cam")
        if photo:
            _add_photos([photo])
    else:
        photos = st.file_uploader(
            "Select JPG or PNG files",
            type=["jpg", "png", "jpeg"],
            accept_multiple_files=True,
            key="dialog_upload",
        )
        if photos:
            _add_photos(photos)

    st.divider()
    if st.button("Done", type="primary", width="stretch"):
        st.rerun()
