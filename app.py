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

    /* Background - Dark theme */
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
        background: #1C1C1E !important;
    }
    .stApp > header {
        background: #1C1C1E !important;
    }
    /* Toolbar / top bar */
    [data-testid="stToolbar"], [data-testid="stDecoration"] {
        background: #1C1C1E !important;
    }
    /* General text in main area */
    .main p, .main span:not([data-testid="stSidebar"] *),
    .main div:not([data-testid="stSidebar"] *),
    .main label {
        color: #E0E0E0 !important;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #FF8C00 0%, #E05C00 100%);
        border-right: none;
    }
    [data-testid="stSidebar"] * {
        color: #fff !important;
    }

    /* Sidebar section labels */
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        font-size: 11px !important;
        opacity: 0.80;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        margin: 20px 0 8px 0;
    }

    /* Nav buttons in sidebar */
    [data-testid="stSidebar"] .stButton {
        width: 100%;
        margin: 3px 0;
    }
    [data-testid="stSidebar"] .stButton > button {
        width: 100% !important;
        background: rgba(255,255,255,0.15) !important;
        color: #fff !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 12px 16px !important;
        font-size: 15px !important;
        font-weight: 700 !important;
        text-align: left !important;
        justify-content: flex-start !important;
        box-shadow: none !important;
        transition: background 0.2s !important;
    }
    [data-testid="stSidebar"] .stButton > button:hover {
        background: rgba(255,255,255,0.28) !important;
        transform: none !important;
        box-shadow: none !important;
    }
    [data-testid="stSidebar"] .stButton > button[kind="primary"],
    [data-testid="stSidebar"] .stButton > button.nav-active {
        background: rgba(255,255,255,0.32) !important;
        border-left: 4px solid #fff !important;
    }

    /* Sidebar info text */
    [data-testid="stSidebar"] code,
    [data-testid="stSidebar"] small {
        color: rgba(255,255,255,0.85) !important;
        background: rgba(0,0,0,0.15) !important;
        border-radius: 6px;
        padding: 2px 6px;
        font-size: 11px;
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
        background: #2C2C2E;
        border-radius: 16px;
        padding: 20px 24px;
        margin-bottom: 16px;
        border-left: 5px solid #FF8C00;
        box-shadow: 0 2px 16px rgba(0,0,0,0.4);
        position: relative;
    }
    .note-card h4 {
        color: #FF8C00;
        font-weight: 800;
        font-size: 16px;
        margin: 0 0 8px 0;
    }
    .note-card p {
        color: #ccc;
        margin: 0;
        font-size: 14px;
        line-height: 1.6;
        white-space: pre-wrap;
    }
    .note-meta {
        font-size: 11px;
        color: #666;
        margin-top: 10px;
        font-family: 'JetBrains Mono', monospace;
    }
    .note-tag {
        background: #3A2800;
        color: #FF8C00;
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
        border: 2px solid #3A3A3C !important;
        font-family: 'Nunito', sans-serif !important;
        background: #2C2C2E !important;
        color: #E0E0E0 !important;
    }
    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus {
        border-color: #FF8C00 !important;
        box-shadow: 0 0 0 3px rgba(255,140,0,0.20) !important;
        color: #E0E0E0 !important;
    }
    /* Labels dos inputs */
    .stTextInput label,
    .stTextArea label,
    .stSelectbox label {
        color: #aaa !important;
        font-weight: 700 !important;
    }

    /* Empty state */
    .empty-state {
        text-align: center;
        padding: 60px 20px;
        color: #666;
    }
    .empty-state .cat-icon {
        font-size: 64px;
        margin-bottom: 12px;
    }
    .empty-state h3 {
        font-weight: 800;
        color: #FF8C00;
    }
    .empty-state p { color: #666; }

    /* Inputs global fix */
    input, textarea {
        color: #E0E0E0 !important;
    }
    input::placeholder, textarea::placeholder {
        color: #555 !important;
    }

    /* Expander dark */
    [data-testid="stExpander"] {
        background: #2C2C2E !important;
        border: 1px solid #3A3A3C !important;
        border-radius: 12px !important;
    }
    .streamlit-expanderHeader {
        background: #2C2C2E;
        border-radius: 12px;
        font-weight: 700;
        color: #FF8C00 !important;
    }
    [data-testid="stExpander"] summary,
    [data-testid="stExpander"] summary *,
    [data-testid="stExpander"] summary p,
    [data-testid="stExpanderToggleIcon"] {
        color: #FF8C00 !important;
        background: transparent !important;
    }

    /* Popover dark */
    [data-testid="stPopover"] > div {
        background: #2C2C2E !important;
        border: 1px solid #3A3A3C !important;
    }

    /* Alerts */
    [data-testid="stAlert"] {
        background: #2C2C2E !important;
        border-left-color: #FF8C00 !important;
    }

    /* Divider */
    hr { border-color: #3A3A3C; }

    /* Section title */
    .section-title {
        font-size: 1.1rem;
        font-weight: 900;
        color: #FF8C00;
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
NAV_ITEMS = [
    ("📝 Anotações",    "anotacoes"),
    ("✅ Tarefas",      "tarefas"),
    ("🔔 Lembretes",    "lembretes"),
    ("⚙️ Configurações","configuracoes"),
]

if "page" not in st.session_state:
    st.session_state.page = "anotacoes"

with st.sidebar:
    logo_path = Path(__file__).parent / "nanobot_logo.png"
    if logo_path.exists():
        st.image(str(logo_path), use_container_width=True)
    else:
        st.markdown("## 🐱 Nanobot")

    st.markdown("**Menu**")
    for label, key in NAV_ITEMS:
        if st.button(label, key=f"nav_{key}", use_container_width=True):
            st.session_state.page = key

    st.markdown("**Workspace**")
    st.markdown(
        f"<code style='font-size:10px;word-break:break-all;display:block'>{WORKSPACE}</code>",
        unsafe_allow_html=True,
    )

    notes_count = len(load_notes())
    st.markdown(f"<small>🗒️ **{notes_count}** anotaç{'ões' if notes_count != 1 else 'ão'} salva{'s' if notes_count != 1 else ''}</small>", unsafe_allow_html=True)

page = st.session_state.page

# ── Header ───────────────────────────────────────────────────────────────────
st.markdown("""
<div class="nano-header">
    <span style="font-size:2.4rem">🐱</span>
    <h1>nano<span>bot</span> dashboard</h1>
</div>
""", unsafe_allow_html=True)

# ── Pages ─────────────────────────────────────────────────────────────────────

# ── ANOTAÇÕES ────────────────────────────────────────────────────────────────
if page == "anotacoes":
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

            # ── Modal de visualização ──────────────────────────────────────
            @st.dialog("📌 Anotação", width="large")
            def view_note_modal(note):
                tags_html = "".join(f'<span class="note-tag">#{t}</span>' for t in note.get("tags", []))
                dt_created = datetime.fromisoformat(note["created_at"]).strftime("%d/%m/%Y %H:%M")
                dt_updated = datetime.fromisoformat(note["updated_at"]).strftime("%d/%m/%Y %H:%M")

                st.markdown(f"<h3 style='color:#FF8C00;margin:0 0 12px 0'>{note['title']}</h3>", unsafe_allow_html=True)

                if tags_html:
                    st.markdown(f"<div style='margin-bottom:16px'>{tags_html}</div>", unsafe_allow_html=True)

                st.markdown(f"""
                <div style='background:#1C1C1E;border-radius:12px;padding:20px;
                            color:#E0E0E0;line-height:1.8;font-size:15px;
                            white-space:pre-wrap;max-height:300px;
                            overflow-y:auto;border:1px solid #3A3A3C'>
{note['content']}
                </div>
                """, unsafe_allow_html=True)

                st.markdown(f"""
                <div style='color:#666;font-size:11px;font-family:JetBrains Mono,monospace;margin-top:12px'>
                    📅 Criado em {dt_created} &nbsp;·&nbsp; ✏️ Editado em {dt_updated}
                </div>
                """, unsafe_allow_html=True)

                st.divider()

                # Edição inline no modal
                with st.expander("✏️ Editar esta anotação"):
                    e_title   = st.text_input("Título",    value=note["title"],                          key=f"et_{note['id']}")
                    e_content = st.text_area("Conteúdo",   value=note["content"], height=200,            key=f"ec_{note['id']}")
                    e_tags    = st.text_input("Tags",       value=", ".join(note.get("tags", [])),        key=f"etg_{note['id']}")
                    col_save, col_del = st.columns([2, 1])
                    with col_save:
                        if st.button("💾 Salvar edição", key=f"esave_{note['id']}", use_container_width=True):
                            update_note(note["id"], e_title, e_content,
                                        [t.strip() for t in e_tags.split(",") if t.strip()])
                            st.rerun()
                    with col_del:
                        if st.button("🗑️ Deletar", key=f"del_{note['id']}", use_container_width=True):
                            delete_note(note["id"])
                            st.rerun()

            # ── Cards da lista ─────────────────────────────────────────────
            for note in notes:
                tags_html  = "".join(f'<span class="note-tag">#{t}</span>' for t in note.get("tags", []))
                dt         = datetime.fromisoformat(note["created_at"]).strftime("%d/%m/%Y")
                preview    = note["content"][:120].replace("\n", " ")
                if len(note["content"]) > 120:
                    preview += "…"

                # Card clicável
                st.markdown(f"""
                <div class="note-card">
                    <h4>{note['title']}</h4>
                    <p style='color:#999;font-size:13px;margin:0 0 10px 0'>{preview}</p>
                    <div>{tags_html}</div>
                    <div class="note-meta">📅 {dt}</div>
                </div>
                """, unsafe_allow_html=True)

                if st.button("👁️ Abrir", key=f"open_{note['id']}", use_container_width=False):
                    view_note_modal(note)

# ── COMING SOON PAGES ────────────────────────────────────────────────────────
elif page in ["tarefas", "lembretes", "configuracoes"]:
    icon_map = {"tarefas": "✅", "lembretes": "🔔", "configuracoes": "⚙️"}
    name_map = {"tarefas": "Tarefas", "lembretes": "Lembretes", "configuracoes": "Configurações"}
    name = name_map[page]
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