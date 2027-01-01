import io
from html import escape
from ipaddress import ip_address
from urllib.parse import urlencode, urlsplit, urlunsplit

import segno
from streamlit.net_util import get_internal_ip

import streamlit as st


def _invite_url(subject_code):
    """Keep the active deployment path. Phones cannot open the teacher's localhost."""
    port = st.get_option("server.port")
    base = urlsplit(st.context.url or f"http://localhost:{port}/")
    local = base.hostname in {"localhost", "127.0.0.1", "::1"}
    if local and base.scheme == "http" and st.get_option("server.address") in (None, "", "0.0.0.0", "::"):
        address = ip_address(get_internal_ip() or "127.0.0.1")
        if address.is_private and not address.is_loopback:
            base = base._replace(netloc=f"{address}:{base.port or port}")

    return urlunsplit((base.scheme, base.netloc, base.path or "/",
                       urlencode({"join-code": subject_code}), ""))


@st.dialog("Share subject")
def share_subject_dialog(subject_name, subject_code):
    join_url = _invite_url(subject_code)
    destination = urlsplit(join_url)
    st.html(f'<div class="iq-subject-name">{escape(str(subject_name))}</div>')
    st.caption("Enter this code in the student portal, or scan to open the invitation.")
    st.code(str(subject_code), language="text")

    out = io.BytesIO()
    segno.make_qr(join_url).save(out, kind="png", scale=8, border=4)
    with st.container(horizontal_alignment="center"):
        st.image(out.getvalue(), width=224, caption="Scan to join")
    st.caption("Class link")
    st.code(join_url, language="text", wrap_lines=True)

    if destination.hostname in {"localhost", "127.0.0.1", "::1"}:
        st.info("This link works only on this computer. Share the subject code with other devices.")
    elif destination.scheme == "http":
        st.info("For local links, use the same Wi-Fi. Phone browsers require HTTPS for face sign-in. "
                "Students can also sign in on this computer and enter the code.")
