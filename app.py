import streamlit as st
import json
import os
from datetime import datetime
from pathlib import Path

# ── Config ──────────────────────────────────────────────────────────────────
WORKSPACE = Path.home() / ".nanobot" / "workspace"
NOTES_DIR = WORKSPACE / "notes"
NOTES_FILE = NOTES_DIR / "notes.json"

st.set_page_config(
    page_title="Nanobot Dashboard",
    page_icon="🐱",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700;800;900&family=JetBrains+Mono:wght@400;500&display=swap');

    html, body, [class*="css"] {
        font-family: 'Nunito', sans-serif;
    }

    /* Background */
    .stApp {
        background: #FFF8F2;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #FF8C00 0%, #E05C00 100%);
        border-right: none;
    }
    [data-testid="stSidebar"] * {
        color: #fff !important;
    }
    [data-testid="stSidebar"] .stRadio label {
        background: rgba(255,255,255,0.15);
        border-radius: 12px;
        padding: 10px 16px;
        margin: 4px 0;
        display: block;
        cursor: pointer;
        font-weight: 700;
        font-size: 15px;
        transition: background 0.2s;
    }
    [data-testid="stSidebar"] .stRadio label:hover {
        background: rgba(255,255,255,0.28);
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        font-size: 12px;
        opacity: 0.75;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin: 20px 0 6px 0;
    }

    /* Header */
    .nano-header {
        display: flex;
        align-items: center;
        gap: 16px;
        padding: 24px 0 8px 0;
        border-bottom: 3px solid #FF8C00;
        margin-bottom: 28px;
    }
    .nano-header h1 {
        color: #CC5500;
        font-size: 2rem;
        font-weight: 900;
        margin: 0;
        line-height: 1;
    }
    .nano-header span {
        color: #FF8C00;
    }

    /* Cards */
    .note-card {
        background: #fff;
        border-radius: 16px;
        padding: 20px 24px;
        margin-bottom: 16px;
        border-left: 5px solid #FF8C00;
        box-shadow: 0 2px 12px rgba(255,140,0,0.10);
        position: relative;
    }
    .note-card h4 {
        color: #CC5500;
        font-weight: 800;
        font-size: 16px;
        margin: 0 0 8px 0;
    }
    .note-card p {
        color: #555;
        margin: 0;
        font-size: 14px;
        line-height: 1.6;
        white-space: pre-wrap;
    }
    .note-meta {
        font-size: 11px;
        color: #aaa;
        margin-top: 10px;
        font-family: 'JetBrains Mono', monospace;
    }
    .note-tag {
        background: #FFF0E0;
        color: #CC5500;
        border-radius: 20px;
        padding: 2px 10px;
        font-size: 11px;
        font-weight: 700;
        margin-right: 4px;
    }

    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #FF8C00, #E05C00);
        color: white;
        border: none;
        border-radius: 10px;
        font-family: 'Nunito', sans-serif;
        font-weight: 700;
        padding: 8px 22px;
        transition: all 0.2s;
    }
    .stButton > button:hover {
        background: linear-gradient(135deg, #E05C00, #C04000);
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(224,92,0,0.35);
    }

    /* Inputs */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea,
    .stSelectbox > div > div {
        border-radius: 10px !important;
        border: 2px solid #FFD0A0 !important;
        font-family: 'Nunito', sans-serif !important;
        background: #fff !important;
    }
    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus {
        border-color: #FF8C00 !important;
        box-shadow: 0 0 0 3px rgba(255,140,0,0.15) !important;
    }

    /* Empty state */
    .empty-state {
        text-align: center;
        padding: 60px 20px;
        color: #cca070;
    }
    .empty-state .cat-icon {
        font-size: 64px;
        margin-bottom: 12px;
    }
    .empty-state h3 {
        font-weight: 800;
        color: #CC8050;
    }

    /* Expander */
    .streamlit-expanderHeader {
        background: #FFF0E0;
        border-radius: 12px;
        font-weight: 700;
        color: #CC5500;
    }

    /* Divider */
    hr { border-color: #FFD0A0; }

    /* Section title */
    .section-title {
        font-size: 1.1rem;
        font-weight: 900;
        color: #CC5500;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-bottom: 16px;
    }
</style>
""", unsafe_allow_html=True)

# ── Helpers ──────────────────────────────────────────────────────────────────
def ensure_workspace():
    NOTES_DIR.mkdir(parents=True, exist_ok=True)
    if not NOTES_FILE.exists():
        NOTES_FILE.write_text(json.dumps([], ensure_ascii=False, indent=2))

def load_notes() -> list:
    ensure_workspace()
    try:
        return json.loads(NOTES_FILE.read_text())
    except Exception:
        return []

def save_notes(notes: list):
    ensure_workspace()
    NOTES_FILE.write_text(json.dumps(notes, ensure_ascii=False, indent=2))

def add_note(title: str, content: str, tags: list[str]) -> dict:
    note = {
        "id": datetime.now().strftime("%Y%m%d%H%M%S%f"),
        "title": title,
        "content": content,
        "tags": tags,
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat(),
    }
    notes = load_notes()
    notes.insert(0, note)
    save_notes(notes)
    return note

def delete_note(note_id: str):
    notes = [n for n in load_notes() if n["id"] != note_id]
    save_notes(notes)

def update_note(note_id: str, title: str, content: str, tags: list[str]):
    notes = load_notes()
    for n in notes:
        if n["id"] == note_id:
            n["title"] = title
            n["content"] = content
            n["tags"] = tags
            n["updated_at"] = datetime.now().isoformat()
            break
    save_notes(notes)

# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    logo_path = Path(__file__).parent / "nanobot_logo.png"
    if logo_path.exists():
        st.image(str(logo_path), use_container_width=True)
    else:
        st.markdown("## 🐱 Nanobot")

    st.markdown("**Menu**")
    page = st.radio(
        "",
        ["📝 Anotações", "✅ Tarefas", "🔔 Lembretes", "⚙️ Configurações"],
        label_visibility="collapsed",
    )

    st.markdown("**Workspace**")
    st.markdown(
        f"<span style='font-family:JetBrains Mono,monospace;font-size:11px;word-break:break-all'>{WORKSPACE}</span>",
        unsafe_allow_html=True,
    )

    notes_count = len(load_notes())
    st.markdown(f"**{notes_count}** anotação{'s' if notes_count != 1 else ''} salva{'s' if notes_count != 1 else ''}")

# ── Header ───────────────────────────────────────────────────────────────────
st.markdown("""
<div class="nano-header">
    <span style="font-size:2.4rem">🐱</span>
    <h1>nano<span>bot</span> dashboard</h1>
</div>
""", unsafe_allow_html=True)

# ── Pages ─────────────────────────────────────────────────────────────────────

# ── ANOTAÇÕES ────────────────────────────────────────────────────────────────
if page == "📝 Anotações":
    col_main, col_form = st.columns([3, 2], gap="large")

    with col_form:
        st.markdown('<div class="section-title">✏️ Nova Anotação</div>', unsafe_allow_html=True)

        with st.container():
            new_title = st.text_input("Título", placeholder="Ex: Ideia incrível...")
            new_content = st.text_area("Conteúdo", placeholder="Escreva sua anotação aqui...", height=180)
            new_tags_raw = st.text_input("Tags", placeholder="trabalho, ideia, pessoal (separadas por vírgula)")

            if st.button("💾 Salvar Anotação", use_container_width=True):
                if new_title.strip() and new_content.strip():
                    tags = [t.strip() for t in new_tags_raw.split(",") if t.strip()]
                    add_note(new_title.strip(), new_content.strip(), tags)
                    st.success("Anotação salva! O Nanobot já pode acessá-la 🐱")
                    st.rerun()
                else:
                    st.warning("Preencha o título e o conteúdo.")

    with col_main:
        notes = load_notes()

        if not notes:
            st.markdown("""
            <div class="empty-state">
                <div class="cat-icon">🐱</div>
                <h3>Nenhuma anotação ainda</h3>
                <p>Crie sua primeira anotação ao lado e o Nanobot poderá acessá-la pelo Telegram!</p>
            </div>
            """, unsafe_allow_html=True)
        else:
            search = st.text_input("🔍 Buscar anotações", placeholder="Pesquisar por título, conteúdo ou tag...")
            if search:
                s = search.lower()
                notes = [n for n in notes if s in n["title"].lower() or s in n["content"].lower()
                         or any(s in t.lower() for t in n.get("tags", []))]

            st.markdown(f'<div class="section-title">📚 {len(notes)} Anotação{"ões" if len(notes) != 1 else ""}</div>', unsafe_allow_html=True)

            for note in notes:
                tags_html = "".join(f'<span class="note-tag">#{t}</span>' for t in note.get("tags", []))
                dt = datetime.fromisoformat(note["created_at"]).strftime("%d/%m/%Y %H:%M")

                with st.expander(f"📌 {note['title']}", expanded=False):
                    st.markdown(f"""
                    <div>
                        <div style="color:#555;line-height:1.7;white-space:pre-wrap;font-size:14px">{note['content']}</div>
                        <div style="margin-top:12px">{tags_html}</div>
                        <div class="note-meta">Criado em {dt}</div>
                    </div>
                    """, unsafe_allow_html=True)

                    edit_col, del_col = st.columns([1, 1])

                    with edit_col:
                        with st.popover("✏️ Editar"):
                            e_title = st.text_input("Título", value=note["title"], key=f"et_{note['id']}")
                            e_content = st.text_area("Conteúdo", value=note["content"], key=f"ec_{note['id']}", height=150)
                            e_tags = st.text_input("Tags", value=", ".join(note.get("tags", [])), key=f"etg_{note['id']}")
                            if st.button("Salvar edição", key=f"esave_{note['id']}"):
                                tags = [t.strip() for t in e_tags.split(",") if t.strip()]
                                update_note(note["id"], e_title, e_content, tags)
                                st.rerun()

                    with del_col:
                        if st.button("🗑️ Deletar", key=f"del_{note['id']}"):
                            delete_note(note["id"])
                            st.rerun()

# ── COMING SOON PAGES ────────────────────────────────────────────────────────
elif page in ["✅ Tarefas", "🔔 Lembretes", "⚙️ Configurações"]:
    icon_map = {"✅ Tarefas": "✅", "🔔 Lembretes": "🔔", "⚙️ Configurações": "⚙️"}
    name = page.split(" ", 1)[1]
    st.markdown(f"""
    <div class="empty-state" style="padding-top:80px">
        <div class="cat-icon">{icon_map[page]}</div>
        <h3>{name} em breve!</h3>
        <p style="color:#aaa;max-width:380px;margin:0 auto">
            Esta seção está sendo preparada. Por enquanto, use as Anotações — 
            o Nanobot já consegue ler tudo pelo Telegram! 🐱
        </p>
    </div>
    """, unsafe_allow_html=True)