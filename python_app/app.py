import io
import json
import os
from typing import Any, List

import streamlit as st
from PIL import Image

try:
    from .gemini_service import (
        validate_api_key,
        edit_image,
        generate_image,
        change_image_aspect_ratio,
        generate_video_prompt,
        generate_video_prompt_from_image,
        generate_video,
    )
    from .translations import t
except ImportError:
    # Fallback when executed as a script via `streamlit run python_app/app.py`
    from python_app.gemini_service import (
        validate_api_key,
        edit_image,
        generate_image,
        change_image_aspect_ratio,
        generate_video_prompt,
        generate_video_prompt_from_image,
        generate_video,
    )
    from python_app.translations import t


st.set_page_config(page_title="VEO Video Generator 3.0", layout="wide")

LANG = st.sidebar.selectbox("Language", ["id", "en"], index=0)

st.title("VEO Video Generator 3.0")
st.caption("Modified by.FYAN.IT")

with st.sidebar.expander("API Key"):
    api_key_present = bool(os.getenv("GEMINI_API_KEY"))
    if api_key_present:
        st.success(t("apiKeyValid", LANG))
    else:
        st.warning(t("apiKeyMissingError", LANG))
    if st.button("Test Key"):
        st.info(t("apiKeyTesting", LANG))
        if validate_api_key():
            st.success(t("apiKeyValid", LANG))
        else:
            st.error(t("apiKeyInvalid", LANG))

TAB = st.tabs([t("videoGeneratorTab", LANG), t("imageEditorTab", LANG), t("navVideoPrompt", LANG)])

# ---------------- Video Generator Tab ----------------
with TAB[0]:
    st.subheader(t("settingsTitle", LANG))

    veo_model = st.selectbox(
        t("veoModelLabel", LANG),
        ["veo-3.0-generate-preview", "veo-3.0-generate-001", "veo-3.0-fast-generate-001", "veo-2.0-generate-001"],
        index=0,
    )
    is_veo3 = veo_model.startswith("veo-3.0")

    aspect_ratio = st.selectbox(t("aspectRatioLabel", LANG), ["16:9", "9:16"], index=0)
    resolution = st.selectbox(t("resolutionLabel", LANG), ["1080p", "720p"], index=1)
    visual_style = st.selectbox(
        t("visualStyleLabel", LANG),
        ["Cinematic", "Realistic", "Anime", "Pixar3D", "Cyberpunk", "Retro 80's"],
        index=0,
    )
    enable_sound_default = False if veo_model == "veo-2.0-generate-001" else True
    enable_sound = st.checkbox(t("enableSoundLabel", LANG), value=enable_sound_default)
    character_voice = "none"
    if is_veo3:
        character_voice = st.selectbox(
            t("characterVoiceLabel", LANG), ["none", "english", "bahasa-indonesia"], index=0
        )

    st.write("\n")

    st.subheader(t("scenesTitle", LANG))
    num_scenes = st.number_input(t("sceneLabel", LANG) + " count", min_value=1, max_value=6, value=1, step=1)

    uploaded_image = st.file_uploader("Upload image (optional)", type=["png", "jpg", "jpeg", "webp"])
    use_previous_scene_flags: List[bool] = []

    prompts: List[Any] = []
    last_frame_base64 = None
    last_frame_mime = None

    for i in range(int(num_scenes)):
        st.markdown(f"### {t('sceneLabel', LANG)} {i+1}")
        prompt_input = st.text_area(
            "Prompt or JSON",
            placeholder=t("promptPlaceholder", LANG),
            key=f"prompt_{i}",
        )
        is_json = st.checkbox("Prompt JSON", value=False, key=f"is_json_{i}")
        use_prev = st.checkbox(t("usePreviousSceneLabel", LANG), value=False, key=f"use_prev_{i}") if i > 0 else False
        use_previous_scene_flags.append(use_prev)

        if is_json:
            try:
                prompts.append(json.loads(prompt_input))
            except Exception:
                st.error(f"Invalid JSON for scene {i+1}")
                prompts.append("")
        else:
            prompts.append(prompt_input)

    if st.button(t("generateVideoButton", LANG)):
        if not api_key_present:
            st.error(t("apiKeyMissingError", LANG))
        elif any((not str(p).strip()) for p in prompts):
            st.error(t("promptRequiredForSceneError", LANG))
        else:
            progress = st.progress(0, text=t("generating", LANG))
            video_bytes_list: List[bytes] = []

            image_b64 = None
            image_mime = None
            if uploaded_image is not None:
                image = Image.open(uploaded_image)
                buf = io.BytesIO()
                image.save(buf, format="PNG")
                import base64

                image_b64 = base64.b64encode(buf.getvalue()).decode("utf-8")
                image_mime = "image/png"

            try:
                for i, p in enumerate(prompts):
                    if i == 0:
                        use_image = uploaded_image is not None
                    else:
                        use_image = use_previous_scene_flags[i] and (last_frame_base64 is not None)

                    vid_bytes = generate_video(
                        prompt=p,
                        aspect_ratio=aspect_ratio,
                        enable_sound=enable_sound,
                        resolution=resolution,
                        character_voice=character_voice,
                        visual_style=visual_style,
                        model=veo_model,
                        image_base64=image_b64 if i == 0 else last_frame_base64 if use_image else None,
                        image_mime=image_mime if i == 0 else last_frame_mime if use_image else None,
                    )
                    video_bytes_list.append(vid_bytes)

                    # For demo, we won't extract last frame; placeholder keeps previous image
                    last_frame_base64 = image_b64 if i == 0 else last_frame_base64
                    last_frame_mime = image_mime if i == 0 else last_frame_mime

                    progress.progress((i + 1) / len(prompts), text=t("generatingSceneShort", LANG))

                st.success("Done")
                for idx, vb in enumerate(video_bytes_list):
                    st.video(vb)
                    st.download_button(
                        label=t("downloadVideoButton", LANG),
                        data=vb,
                        file_name=f"veo-scene-{idx+1}.mp4",
                        mime="video/mp4",
                    )
            except Exception as e:
                st.error(f"{t('generationFailedError', LANG)} {e}")


# ---------------- Image Editor Tab ----------------
with TAB[1]:
    st.subheader(t("imageEditorWIPTitle", LANG))
    st.caption(t("imageEditorWIPSubtitle", LANG))

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### " + t("editImageSubTab", LANG))
        img_file = st.file_uploader("Upload image", type=["png", "jpg", "jpeg", "webp"], key="edit_img")
        prompt = st.text_input(t("editInstructionLabel", LANG), value="")
        if st.button(t("createEditButton", LANG)) and img_file is not None and prompt:
            image = Image.open(img_file).convert("RGBA")
            buf = io.BytesIO()
            image.save(buf, format="PNG")
            import base64

            image_b64 = base64.b64encode(buf.getvalue()).decode("utf-8")
            try:
                out_b64, out_mime = edit_image(image_b64, "image/png", prompt)
                st.image(io.BytesIO(base64.b64decode(out_b64)), caption=t("editedTitle", LANG))
            except Exception as e:
                st.error(str(e))

    with col2:
        st.markdown("#### " + t("aspectRatioSubTab", LANG))
        main_img = st.file_uploader("Upload main image", type=["png", "jpg", "jpeg", "webp"], key="main_img")
        ref_img = st.file_uploader("Upload reference image (defines aspect ratio)", type=["png", "jpg", "jpeg", "webp"], key="ref_img")
        if st.button(t("changeAspectRatioButton", LANG)) and main_img and ref_img:
            main = Image.open(main_img).convert("RGBA")
            ref = Image.open(ref_img).convert("RGBA")
            main_buf, ref_buf = io.BytesIO(), io.BytesIO()
            main.save(main_buf, format="PNG")
            ref.save(ref_buf, format="PNG")
            import base64

            main_b64 = base64.b64encode(main_buf.getvalue()).decode("utf-8")
            ref_b64 = base64.b64encode(ref_buf.getvalue()).decode("utf-8")
            try:
                out_b64, out_mime = change_image_aspect_ratio(main_b64, "image/png", ref_b64, "image/png")
                st.image(io.BytesIO(base64.b64decode(out_b64)), caption=t("generatedImageAlt", LANG))
            except Exception as e:
                st.error(str(e))


# ---------------- Video Prompt Generator Tab ----------------
with TAB[2]:
    st.subheader(t("videoPromptGeneratorTitle", LANG))

    subtab = st.radio("Mode", [t("fromText", LANG), t("fromImage", LANG)], horizontal=True)

    if subtab == t("fromText", LANG):
        description = st.text_area(
            t("videoSimpleDescription", LANG), placeholder=t("videoDescriptionPlaceholder", LANG)
        )
        if st.button(t("generatePromptButton", LANG)):
            try:
                prompt = generate_video_prompt(description)
                st.code(prompt, language="json")
                st.download_button("Copy JSON", data=prompt, file_name="prompt.json")
            except Exception as e:
                st.error(str(e))
    else:
        portrait = st.file_uploader(t("uploadPortraitLabel", LANG), type=["png", "jpg", "jpeg", "webp"], key="portrait")
        landscape = st.file_uploader(t("uploadLandscapeLabel", LANG), type=["png", "jpg", "jpeg", "webp"], key="landscape")

        aspect_ratio = "9:16" if portrait else "16:9"

        image_file = portrait or landscape
        if st.button(t("generatePromptButton", LANG)) and image_file is not None:
            image = Image.open(image_file).convert("RGBA")
            buf = io.BytesIO()
            image.save(buf, format="PNG")
            import base64

            img_b64 = base64.b64encode(buf.getvalue()).decode("utf-8")
            try:
                prompt = generate_video_prompt_from_image(img_b64, "image/png", aspect_ratio)
                st.code(prompt, language="json")
                st.download_button("Copy JSON", data=prompt, file_name="prompt.json")
            except Exception as e:
                st.error(str(e))
