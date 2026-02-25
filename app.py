import streamlit as st
import json
import os
from datetime import datetime
from pathlib import Path

# ── Config ──────────────────────────────────────────────────────────────────
WORKSPACE   = Path.home() / ".nanobot" / "workspace"
NOTES_DIR   = WORKSPACE / "notes"
NOTES_FILE  = NOTES_DIR / "notes.json"
TASKS_DIR   = WORKSPACE / "tasks"
TASKS_FILE  = TASKS_DIR / "tasks.json"
CRON_DIR    = Path.home() / ".nanobot" / "cron"
CRON_FILE   = CRON_DIR / "jobs.json"
TELEGRAM_ID = "1728205586"   # chat_id padrão lido do arquivo existente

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

    /* ── Kanban ── */
    .kanban-board [data-testid="stColumn"] {
        background: #232325;
        border-radius: 16px;
        padding: 16px 14px !important;
        min-height: 300px;
    }
    .kanban-col-title {
        font-size: 13px;
        font-weight: 900;
        text-transform: uppercase;
        letter-spacing: 1.2px;
        margin-bottom: 14px;
        padding-bottom: 10px;
        border-bottom: 2px solid;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    .kanban-col-title.todo   { color: #888; border-color: #444; }
    .kanban-col-title.doing  { color: #FF8C00; border-color: #FF8C00; }
    .kanban-col-title.done   { color: #34C759; border-color: #34C759; }

    .task-card {
        background: #2C2C2E;
        border-radius: 12px;
        padding: 14px 16px;
        margin-bottom: 10px;
        border-left: 4px solid;
        box-shadow: 0 2px 8px rgba(0,0,0,0.35);
    }
    .task-card.todo  { border-color: #555; }
    .task-card.doing { border-color: #FF8C00; }
    .task-card.done  { border-color: #34C759; opacity: 0.75; }

    .task-card h5 {
        margin: 0 0 6px 0;
        font-size: 14px;
        font-weight: 800;
        color: #E0E0E0;
    }
    .task-card.done h5 { text-decoration: line-through; color: #888; }
    .task-card p  { margin: 0; font-size: 12px; color: #888; line-height: 1.5; }

    .priority-badge {
        display: inline-block;
        border-radius: 20px;
        padding: 1px 8px;
        font-size: 10px;
        font-weight: 800;
        margin-bottom: 6px;
    }
    .priority-alta   { background: #3D1515; color: #FF453A; }
    .priority-media  { background: #3D2800; color: #FF8C00; }
    .priority-baixa  { background: #1A2E1A; color: #34C759; }

    .task-meta { font-size: 10px; color: #555; margin-top: 8px; font-family: 'JetBrains Mono', monospace; }

    /* ── Lembretes ── */
    .reminder-card {
        background: #2C2C2E;
        border-radius: 14px;
        padding: 16px 20px;
        margin-bottom: 12px;
        border-left: 4px solid #FF8C00;
        box-shadow: 0 2px 8px rgba(0,0,0,0.3);
        display: flex;
        flex-direction: column;
        gap: 6px;
    }
    .reminder-card.disabled {
        border-color: #444;
        opacity: 0.55;
    }
    .reminder-card h5 {
        margin: 0;
        font-size: 15px;
        font-weight: 800;
        color: #E0E0E0;
    }
    .reminder-card .r-schedule {
        font-size: 12px;
        color: #FF8C00;
        font-weight: 700;
    }
    .reminder-card.disabled .r-schedule { color: #666; }
    .reminder-card .r-msg {
        font-size: 13px;
        color: #999;
        background: #1C1C1E;
        border-radius: 8px;
        padding: 8px 12px;
        font-style: italic;
        border: 1px solid #3A3A3C;
    }
    .reminder-card .r-meta {
        font-size: 10px;
        color: #555;
        font-family: 'JetBrains Mono', monospace;
    }
    .enabled-badge  { color: #34C759; font-weight: 800; font-size: 11px; }
    .disabled-badge { color: #555;    font-weight: 800; font-size: 11px; }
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

# ── Task helpers ──────────────────────────────────────────────────────────────
STATUSES = ["todo", "doing", "done"]

def ensure_tasks():
    TASKS_DIR.mkdir(parents=True, exist_ok=True)
    if not TASKS_FILE.exists():
        TASKS_FILE.write_text(json.dumps([], ensure_ascii=False, indent=2))

def load_tasks() -> list:
    ensure_tasks()
    try:
        return json.loads(TASKS_FILE.read_text())
    except Exception:
        return []

def save_tasks(tasks: list):
    ensure_tasks()
    TASKS_FILE.write_text(json.dumps(tasks, ensure_ascii=False, indent=2))

def add_task(title: str, description: str, priority: str) -> dict:
    task = {
        "id": datetime.now().strftime("%Y%m%d%H%M%S%f"),
        "title": title,
        "description": description,
        "priority": priority,
        "status": "todo",
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat(),
    }
    tasks = load_tasks()
    tasks.insert(0, task)
    save_tasks(tasks)
    return task

def move_task(task_id: str, new_status: str):
    tasks = load_tasks()
    for t in tasks:
        if t["id"] == task_id:
            t["status"] = new_status
            t["updated_at"] = datetime.now().isoformat()
            break
    save_tasks(tasks)

def delete_task(task_id: str):
    save_tasks([t for t in load_tasks() if t["id"] != task_id])

# ── Cron / Lembretes helpers ──────────────────────────────────────────────────
import uuid, re

DAYS_PT = {"seg": "1", "ter": "2", "qua": "3", "qui": "4", "sex": "5", "sab": "6", "dom": "0"}
DAYS_EN = {"0":"Dom","1":"Seg","2":"Ter","3":"Qua","4":"Qui","5":"Sex","6":"Sáb"}

def ensure_cron():
    CRON_DIR.mkdir(parents=True, exist_ok=True)
    if not CRON_FILE.exists():
        CRON_FILE.write_text(json.dumps({"version": 1, "jobs": []}, ensure_ascii=False, indent=2))

def load_jobs() -> dict:
    ensure_cron()
    try:
        return json.loads(CRON_FILE.read_text())
    except Exception:
        return {"version": 1, "jobs": []}

def save_jobs(data: dict):
    ensure_cron()
    CRON_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2))

def get_telegram_id() -> str:
    """Tenta ler o chat_id do primeiro job existente, senão usa o padrão."""
    data = load_jobs()
    for j in data.get("jobs", []):
        tid = j.get("payload", {}).get("to", "")
        if tid:
            return tid
    return TELEGRAM_ID

def build_cron_expr(freq: str, hour: int, minute: int, weekdays: list[str]) -> str:
    """Constrói a expressão cron a partir das opções da UI."""
    h, m = hour, minute
    if freq == "Diário":
        return f"{m} {h} * * *"
    elif freq == "Dias úteis":
        return f"{m} {h} * * 1-5"
    elif freq == "Fins de semana":
        return f"{m} {h} * * 6,0"
    elif freq == "Semanal" and weekdays:
        days_str = ",".join(sorted(set(weekdays)))
        return f"{m} {h} * * {days_str}"
    elif freq == "Mensal":
        return f"{m} {h} 1 * *"
    return f"{m} {h} * * *"

def parse_cron_human(expr: str) -> str:
    """Converte cron expr para texto legível em português."""
    parts = expr.strip().split()
    if len(parts) != 5:
        return expr
    m, h, dom, mon, dow = parts
    try:
        time_str = f"{int(h):02d}:{int(m):02d}"
    except Exception:
        time_str = f"{h}:{m}"

    if dow == "*" and dom == "*":
        return f"Todo dia às {time_str}"
    elif dow == "1-5":
        return f"Dias úteis às {time_str}"
    elif dow == "6,0" or dow == "0,6":
        return f"Fins de semana às {time_str}"
    elif dow != "*":
        day_names = [DAYS_EN.get(d, d) for d in dow.split(",")]
        return f"{', '.join(day_names)} às {time_str}"
    elif dom == "1":
        return f"Todo dia 1º às {time_str}"
    return f"{expr}"

def add_job(name: str, message: str, cron_expr: str, enabled: bool = True) -> dict:
    data  = load_jobs()
    tid   = get_telegram_id()
    now   = int(datetime.now().timestamp() * 1000)
    job   = {
        "id": uuid.uuid4().hex[:8],
        "name": name,
        "enabled": enabled,
        "schedule": {
            "kind": "cron",
            "atMs": None,
            "everyMs": None,
            "expr": cron_expr,
            "tz": "America/Sao_Paulo"
        },
        "payload": {
            "kind": "agent_turn",
            "message": message,
            "deliver": True,
            "channel": "telegram",
            "to": tid
        },
        "state": {
            "nextRunAtMs": None,
            "lastRunAtMs": None,
            "lastStatus": None,
            "lastError": None
        },
        "createdAtMs": now,
        "updatedAtMs": now,
        "deleteAfterRun": False
    }
    data["jobs"].append(job)
    save_jobs(data)
    return job

def toggle_job(job_id: str):
    data = load_jobs()
    for j in data["jobs"]:
        if j["id"] == job_id:
            j["enabled"] = not j["enabled"]
            j["updatedAtMs"] = int(datetime.now().timestamp() * 1000)
            break
    save_jobs(data)

def delete_job(job_id: str):
    data = load_jobs()
    data["jobs"] = [j for j in data["jobs"] if j["id"] != job_id]
    save_jobs(data)

def update_job(job_id: str, name: str, message: str, cron_expr: str):
    data = load_jobs()
    for j in data["jobs"]:
        if j["id"] == job_id:
            j["name"]                  = name
            j["payload"]["message"]    = message
            j["schedule"]["expr"]      = cron_expr
            j["updatedAtMs"]           = int(datetime.now().timestamp() * 1000)
            break
    save_jobs(data)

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

# ── TAREFAS — Kanban ─────────────────────────────────────────────────────────
elif page == "tarefas":

    # ── Modal nova tarefa ──────────────────────────────────────────────────
    @st.dialog("➕ Nova Tarefa", width="small")
    def new_task_modal():
        t_title = st.text_input("Título", placeholder="Ex: Revisar PR do backend...")
        t_desc  = st.text_area("Descrição (opcional)", placeholder="Detalhes da tarefa...", height=100)
        t_prio  = st.selectbox("Prioridade", ["alta", "media", "baixa"], index=1)
        if st.button("💾 Criar Tarefa", use_container_width=True):
            if t_title.strip():
                add_task(t_title.strip(), t_desc.strip(), t_prio)
                st.rerun()
            else:
                st.warning("Digite um título para a tarefa.")

    # ── Modal mover/editar ─────────────────────────────────────────────────
    @st.dialog("📋 Tarefa", width="small")
    def task_action_modal(task):
        prio_colors = {"alta": "#FF453A", "media": "#FF8C00", "baixa": "#34C759"}
        prio_color  = prio_colors.get(task["priority"], "#888")

        st.markdown(f"<h3 style='color:#E0E0E0;margin:0 0 4px 0'>{task['title']}</h3>", unsafe_allow_html=True)
        st.markdown(f"<span style='color:{prio_color};font-size:12px;font-weight:800'>● {task['priority'].upper()}</span>", unsafe_allow_html=True)

        if task["description"]:
            st.markdown(f"""
            <div style='background:#1C1C1E;border-radius:10px;padding:14px;
                        color:#ccc;font-size:14px;line-height:1.7;margin:12px 0;
                        border:1px solid #3A3A3C'>
{task['description']}
            </div>""", unsafe_allow_html=True)

        dt = datetime.fromisoformat(task["created_at"]).strftime("%d/%m/%Y %H:%M")
        st.markdown(f"<div style='color:#555;font-size:11px;font-family:JetBrains Mono,monospace;margin-bottom:16px'>📅 {dt}</div>", unsafe_allow_html=True)

        st.markdown("**Mover para:**")
        status_labels = {"todo": "📋 A Fazer", "doing": "🔥 Fazendo", "done": "✅ Concluído"}
        move_options  = {k: v for k, v in status_labels.items() if k != task["status"]}
        cols = st.columns(len(move_options))
        for i, (status, label) in enumerate(move_options.items()):
            with cols[i]:
                if st.button(label, key=f"move_{task['id']}_{status}", use_container_width=True):
                    move_task(task["id"], status)
                    st.rerun()

        st.divider()
        if st.button("🗑️ Deletar tarefa", key=f"deltask_{task['id']}", use_container_width=True):
            delete_task(task["id"])
            st.rerun()

    # ── Header da página ───────────────────────────────────────────────────
    header_col, btn_col = st.columns([4, 1])
    with header_col:
        st.markdown('<div class="section-title">✅ Kanban de Tarefas</div>', unsafe_allow_html=True)
    with btn_col:
        if st.button("➕ Nova Tarefa", use_container_width=True):
            new_task_modal()

    tasks = load_tasks()

    st.markdown('<div class="kanban-board">', unsafe_allow_html=True)
    col_todo, col_doing, col_done = st.columns(3, gap="medium")
    st.markdown('</div>', unsafe_allow_html=True)

    COLS = [
        (col_todo,  "todo",  "📋 A Fazer",   "todo"),
        (col_doing, "doing", "🔥 Fazendo",    "doing"),
        (col_done,  "done",  "✅ Concluído",  "done"),
    ]
    PRIO_BADGE = {
        "alta":  ("alta",  "🔴 Alta"),
        "media": ("media", "🟠 Média"),
        "baixa": ("baixa", "🟢 Baixa"),
    }

    for col, status, title, css_class in COLS:
        col_tasks = [t for t in tasks if t["status"] == status]
        with col:
            # Cabeçalho da coluna
            st.markdown(f"""
            <div class="kanban-col-title {css_class}">
                {title}
                <span style='margin-left:auto;background:rgba(255,255,255,0.08);
                border-radius:20px;padding:1px 10px;font-size:11px'>{len(col_tasks)}</span>
            </div>
            """, unsafe_allow_html=True)

            if not col_tasks:
                st.markdown("<p style='color:#444;font-size:13px;text-align:center;padding:20px 0'>Nenhuma tarefa aqui</p>", unsafe_allow_html=True)
            else:
                for task in col_tasks:
                    prio_cls, prio_label = PRIO_BADGE.get(task["priority"], ("baixa", task["priority"]))
                    desc_preview = (task["description"][:60] + "…") if len(task.get("description","")) > 60 else task.get("description","")

                    st.markdown(f"""
                    <div class="task-card {css_class}">
                        <span class="priority-badge priority-{prio_cls}">{prio_label}</span>
                        <h5>{task['title']}</h5>
                        {"<p>" + desc_preview + "</p>" if desc_preview else ""}
                    </div>
                    """, unsafe_allow_html=True)

                    if st.button("⚡ Gerenciar", key=f"manage_{task['id']}", use_container_width=True):
                        task_action_modal(task)

# ── LEMBRETES ────────────────────────────────────────────────────────────────
elif page == "lembretes":

    @st.dialog("🔔 Novo Lembrete", width="small")
    def new_reminder_modal():
        st.markdown("<p style='color:#aaa;font-size:13px;margin-bottom:16px'>O Nanobot vai te enviar uma mensagem no Telegram no horário configurado.</p>", unsafe_allow_html=True)

        r_name    = st.text_input("Nome do lembrete", placeholder="Ex: Bom dia!, Tomar água...")
        r_message = st.text_area("Mensagem para o Nanobot", placeholder="Ex: Bom dia! Me dê um resumo do dia.", height=90)

        freq_col, time_col = st.columns([3, 2])
        with freq_col:
            r_freq = st.selectbox("Frequência", ["Diário", "Dias úteis", "Fins de semana", "Semanal", "Mensal"])
        with time_col:
            r_time = st.time_input("Horário", value=None)

        r_weekdays = []
        if r_freq == "Semanal":
            st.markdown("<small style='color:#aaa'>Selecione os dias:</small>", unsafe_allow_html=True)
            day_cols = st.columns(7)
            day_labels = ["Seg","Ter","Qua","Qui","Sex","Sáb","Dom"]
            day_values = ["1","2","3","4","5","6","0"]
            for i, (dc, dl, dv) in enumerate(zip(day_cols, day_labels, day_values)):
                with dc:
                    if st.checkbox(dl, key=f"wd_{dv}"):
                        r_weekdays.append(dv)

        r_enabled = st.toggle("Ativar imediatamente", value=True)

        if st.button("💾 Criar Lembrete", use_container_width=True):
            if not r_name.strip():
                st.warning("Digite um nome para o lembrete.")
            elif not r_message.strip():
                st.warning("Digite a mensagem.")
            elif r_time is None:
                st.warning("Selecione o horário.")
            elif r_freq == "Semanal" and not r_weekdays:
                st.warning("Selecione pelo menos um dia da semana.")
            else:
                expr = build_cron_expr(r_freq, r_time.hour, r_time.minute, r_weekdays)
                add_job(r_name.strip(), r_message.strip(), expr, r_enabled)
                st.success("Lembrete criado! 🐱")
                st.rerun()

    @st.dialog("✏️ Editar Lembrete", width="small")
    def edit_reminder_modal(job):
        # Detecta frequência e horário atual a partir do cron expr
        expr  = job.get("schedule", {}).get("expr", "0 9 * * *")
        parts = expr.split()
        cur_m, cur_h, cur_dom, _, cur_dow = (parts + ["*"]*5)[:5]
        try:
            cur_time = __import__("datetime").time(int(cur_h), int(cur_m))
        except Exception:
            cur_time = __import__("datetime").time(9, 0)

        if cur_dow == "1-5":
            cur_freq = "Dias úteis"
        elif cur_dow in ("6,0", "0,6"):
            cur_freq = "Fins de semana"
        elif cur_dow != "*":
            cur_freq = "Semanal"
        elif cur_dom == "1":
            cur_freq = "Mensal"
        else:
            cur_freq = "Diário"

        cur_weekdays = cur_dow.split(",") if cur_freq == "Semanal" else []

        r_name    = st.text_input("Nome do lembrete", value=job["name"])
        r_message = st.text_area("Mensagem para o Nanobot", value=job["payload"]["message"], height=90)

        freq_col, time_col = st.columns([3, 2])
        freq_opts = ["Diário", "Dias úteis", "Fins de semana", "Semanal", "Mensal"]
        with freq_col:
            r_freq = st.selectbox("Frequência", freq_opts,
                                  index=freq_opts.index(cur_freq) if cur_freq in freq_opts else 0,
                                  key=f"ef_{job['id']}")
        with time_col:
            r_time = st.time_input("Horário", value=cur_time, key=f"et_{job['id']}")

        r_weekdays = []
        if r_freq == "Semanal":
            st.markdown("<small style='color:#aaa'>Selecione os dias:</small>", unsafe_allow_html=True)
            day_cols   = st.columns(7)
            day_labels = ["Seg","Ter","Qua","Qui","Sex","Sáb","Dom"]
            day_values = ["1","2","3","4","5","6","0"]
            for dc, dl, dv in zip(day_cols, day_labels, day_values):
                with dc:
                    if st.checkbox(dl, value=(dv in cur_weekdays), key=f"ewd_{job['id']}_{dv}"):
                        r_weekdays.append(dv)

        if st.button("💾 Salvar alterações", use_container_width=True, key=f"esave_{job['id']}"):
            if not r_name.strip():
                st.warning("Digite um nome.")
            elif not r_message.strip():
                st.warning("Digite a mensagem.")
            elif r_freq == "Semanal" and not r_weekdays:
                st.warning("Selecione pelo menos um dia.")
            else:
                expr = build_cron_expr(r_freq, r_time.hour, r_time.minute, r_weekdays)
                update_job(job["id"], r_name.strip(), r_message.strip(), expr)
                st.success("Lembrete atualizado! 🐱")
                st.rerun()

    # ── Header ─────────────────────────────────────────────────────────────
    hcol, bcol = st.columns([4, 1])
    with hcol:
        st.markdown('<div class="section-title">🔔 Lembretes Agendados</div>', unsafe_allow_html=True)
    with bcol:
        if st.button("➕ Novo Lembrete", use_container_width=True):
            new_reminder_modal()

    data = load_jobs()
    jobs = data.get("jobs", [])

    if not jobs:
        st.markdown("""
        <div class="empty-state">
            <div class="cat-icon">🔔</div>
            <h3>Nenhum lembrete ainda</h3>
            <p>Crie seu primeiro lembrete e o Nanobot vai te avisar no Telegram!</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        ativos   = sum(1 for j in jobs if j.get("enabled"))
        inativos = len(jobs) - ativos
        st.markdown(f"<p style='color:#666;font-size:13px;margin-bottom:20px'>🟢 <b>{ativos}</b> ativo{'s' if ativos!=1 else ''} &nbsp;·&nbsp; ⚫ <b>{inativos}</b> inativo{'s' if inativos!=1 else ''}</p>", unsafe_allow_html=True)

        for job in jobs:
            enabled    = job.get("enabled", True)
            css_class  = "" if enabled else "disabled"
            schedule   = parse_cron_human(job.get("schedule", {}).get("expr", ""))
            message    = job.get("payload", {}).get("message", "")
            created_ms = job.get("createdAtMs")
            created_dt = datetime.fromtimestamp(created_ms / 1000).strftime("%d/%m/%Y") if created_ms else "—"
            badge      = '<span class="enabled-badge">● ATIVO</span>' if enabled else '<span class="disabled-badge">● INATIVO</span>'

            st.markdown(f"""
            <div class="reminder-card {css_class}">
                <div style="display:flex;align-items:center;justify-content:space-between">
                    <h5>{job['name']}</h5>
                    {badge}
                </div>
                <div class="r-schedule">🕐 {schedule}</div>
                <div class="r-msg">💬 {message}</div>
                <div class="r-meta">ID: {job['id']} &nbsp;·&nbsp; Criado em {created_dt}</div>
            </div>
            """, unsafe_allow_html=True)

            btn_col1, btn_col2, btn_col3 = st.columns(3)
            with btn_col1:
                toggle_label = "⏸️ Desativar" if enabled else "▶️ Ativar"
                if st.button(toggle_label, key=f"tog_{job['id']}", use_container_width=True):
                    toggle_job(job["id"])
                    st.rerun()
            with btn_col2:
                if st.button("✏️ Editar", key=f"edit_{job['id']}", use_container_width=True):
                    edit_reminder_modal(job)
            with btn_col3:
                if st.button("🗑️ Remover", key=f"delj_{job['id']}", use_container_width=True):
                    delete_job(job["id"])
                    st.rerun()

# ── COMING SOON (configuracoes) ───────────────────────────────────────────────
elif page == "configuracoes":
    icon_map = {"configuracoes": "⚙️"}
    name_map = {"configuracoes": "Configurações"}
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