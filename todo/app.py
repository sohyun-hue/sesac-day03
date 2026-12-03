import calendar
import html
import sqlite3
from datetime import date
from pathlib import Path

import streamlit as st


DB_PATH = Path(__file__).with_name("todos.db")
WEEKDAYS = ("일", "월", "화", "수", "목", "금", "토")


def connect_db():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_db():
    with connect_db() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS todos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                due_date TEXT NOT NULL,
                is_done INTEGER NOT NULL DEFAULT 0
            )
            """
        )


def load_todos():
    with connect_db() as connection:
        return connection.execute(
            "SELECT id, title, due_date, is_done FROM todos ORDER BY id"
        ).fetchall()


def month_start(value: date) -> date:
    return value.replace(day=1)


def shift_month(value: date, offset: int) -> date:
    month_index = value.year * 12 + value.month - 1 + offset
    year, month_zero_based = divmod(month_index, 12)
    return date(year, month_zero_based + 1, 1)


def add_todo():
    title = st.session_state.add_title.strip()
    due_date = st.session_state.add_due_date
    if not title:
        st.session_state.add_error = "할 일 제목을 적어 주세요."
        return

    with connect_db() as connection:
        connection.execute(
            "INSERT INTO todos (title, due_date) VALUES (?, ?)",
            (title, due_date.isoformat()),
        )

    st.session_state.selected_date = due_date
    st.session_state.current_month = month_start(due_date)
    st.session_state.add_due_date = due_date
    st.session_state.add_title = ""
    st.session_state.add_error = ""


def select_date(value: date):
    st.session_state.selected_date = value
    st.session_state.add_due_date = value


def change_month(offset: int):
    st.session_state.current_month = shift_month(
        st.session_state.current_month, offset
    )


def select_today():
    today = date.today()
    st.session_state.selected_date = today
    st.session_state.current_month = month_start(today)
    st.session_state.add_due_date = today


def toggle_todo(todo_id: int):
    is_done = int(st.session_state[f"done_{todo_id}"])
    with connect_db() as connection:
        connection.execute(
            "UPDATE todos SET is_done = ? WHERE id = ?", (is_done, todo_id)
        )


def save_edit():
    title = st.session_state.edit_title.strip()
    if not title:
        st.session_state.edit_error = "할 일 제목을 적어 주세요."
        return

    todo_id = st.session_state.edit_todo_id
    due_date = st.session_state.edit_due_date
    with connect_db() as connection:
        connection.execute(
            "UPDATE todos SET title = ?, due_date = ? WHERE id = ?",
            (title, due_date.isoformat(), todo_id),
        )

    st.session_state.selected_date = due_date
    st.session_state.current_month = month_start(due_date)
    st.session_state.add_due_date = due_date
    st.session_state.edit_todo_id = None
    st.session_state.edit_error = ""


def cancel_edit():
    st.session_state.edit_todo_id = None
    st.session_state.edit_error = ""


def confirm_delete():
    todo_id = st.session_state.delete_todo_id
    with connect_db() as connection:
        connection.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
    st.session_state.delete_todo_id = None


def cancel_delete():
    st.session_state.delete_todo_id = None


@st.dialog("할 일 수정")
def edit_dialog(todo):
    st.text_input("할 일 제목", key="edit_title")
    st.date_input("마감 날짜", key="edit_due_date")
    if st.session_state.edit_error:
        st.warning(st.session_state.edit_error)
    save_col, cancel_col = st.columns(2)
    with save_col:
        st.button("저장", type="primary", on_click=save_edit, use_container_width=True)
    with cancel_col:
        st.button("취소", on_click=cancel_edit, use_container_width=True)


@st.dialog("할 일 삭제")
def delete_dialog(todo):
    st.write("이 할 일을 삭제할까요?")
    st.markdown(
        f"<div style='font-weight:700;overflow-wrap:anywhere'>{html.escape(todo['title'])}</div>",
        unsafe_allow_html=True,
    )
    delete_col, cancel_col = st.columns(2)
    with delete_col:
        st.button("삭제", type="primary", on_click=confirm_delete, use_container_width=True)
    with cancel_col:
        st.button("취소", on_click=cancel_delete, use_container_width=True)


def apply_styles():
    st.markdown(
        """
        <style>
        .stApp { background: #f7f8fa; color: #20242b; }
        [data-testid="stHeader"] { background: rgba(247, 248, 250, 0.92); }
        [data-testid="stWidgetLabel"] p,
        [data-testid="stMarkdownContainer"] p { color: #20242b; }
        div[data-testid="stButton"] > button {
            min-height: 2.7rem;
            height: auto;
            white-space: pre-line;
            overflow: visible;
            text-overflow: clip;
            line-height: 1.35;
            border-radius: 0.55rem;
        }
        div[data-testid="stButton"] > button p {
            color: inherit;
            white-space: pre-line;
            overflow: visible;
            text-overflow: clip;
        }
        div[data-testid="stButton"] button[kind="secondary"] {
            border-color: #d8dce3;
        }
        div[data-testid="stButton"] button[kind="primary"] {
            background: #bf3549;
            border-color: #bf3549;
            color: white;
        }
        [class*="st-key-calendar_"] button { min-height: 5.4rem !important; }
        .todo-title {
            white-space: normal;
            overflow-wrap: anywhere;
            line-height: 1.5;
            padding: 0.35rem 0;
        }
        .todo-title.done { color: #818894; text-decoration: line-through; }
        @media (max-width: 700px) {
            section.main > div { padding-left: 1rem; padding-right: 1rem; }
            [class*="st-key-calendar_"] button { min-height: 4.6rem !important; padding: 0.15rem !important; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


st.set_page_config(page_title="할 일", page_icon="📅", layout="wide")
initialize_db()

today = date.today()
st.session_state.setdefault("current_month", month_start(today))
st.session_state.setdefault("selected_date", today)
st.session_state.setdefault("add_due_date", st.session_state.selected_date)
st.session_state.setdefault("add_title", "")
st.session_state.setdefault("add_error", "")
st.session_state.setdefault("edit_todo_id", None)
st.session_state.setdefault("edit_error", "")
st.session_state.setdefault("delete_todo_id", None)
st.session_state.setdefault("view_filter", "전체")

apply_styles()
st.title("할 일")

with st.form("add_todo_form", clear_on_submit=False):
    title_col, date_col, button_col = st.columns([3.4, 1.3, 0.8], vertical_alignment="bottom")
    with title_col:
        st.text_input("할 일 제목", placeholder="예: 3일차 실습 자료 미리 읽기", key="add_title")
    with date_col:
        st.date_input("마감 날짜", key="add_due_date")
    with button_col:
        st.form_submit_button("추가", type="primary", use_container_width=True, on_click=add_todo)
if st.session_state.add_error:
    st.warning(st.session_state.add_error)

calendar_col, list_col = st.columns([1.12, 0.9], gap="large")
all_todos = load_todos()
selected_date = st.session_state.selected_date

with calendar_col:
    previous_col, month_col, next_col, today_col = st.columns([1.2, 1.4, 1.2, 0.8], vertical_alignment="center")
    with previous_col:
        st.button("‹ 이전 달", on_click=change_month, args=(-1,), use_container_width=True)
    with month_col:
        month = st.session_state.current_month
        st.markdown(
            f"<h2 style='text-align:center; margin:0.25rem 0'>{month.year}년 {month.month}월</h2>",
            unsafe_allow_html=True,
        )
    with next_col:
        st.button("다음 달 ›", on_click=change_month, args=(1,), use_container_width=True)
    with today_col:
        st.button("오늘", on_click=select_today, use_container_width=True)

    weekday_columns = st.columns(7, gap="small")
    for column, weekday in zip(weekday_columns, WEEKDAYS):
        column.markdown(f"<div style='text-align:center;font-weight:700;padding:.45rem 0'>{weekday}</div>", unsafe_allow_html=True)

    counts = {}
    for todo in all_todos:
        counts[todo["due_date"]] = counts.get(todo["due_date"], 0) + 1

    weeks = calendar.monthcalendar(month.year, month.month)
    for week_index, week in enumerate(weeks):
        day_columns = st.columns(7, gap="small")
        for weekday_index, day in enumerate(week):
            with day_columns[weekday_index]:
                if day == 0:
                    st.markdown("<div style='height:5.4rem'></div>", unsafe_allow_html=True)
                    continue
                cell_date = date(month.year, month.month, day)
                lines = [str(day)]
                if cell_date == today:
                    lines.append("오늘")
                count = counts.get(cell_date.isoformat(), 0)
                if count:
                    lines.append(f"{count}개")
                st.button(
                    "\n".join(lines),
                    key=f"calendar_{cell_date.isoformat()}",
                    type="primary" if cell_date == selected_date else "secondary",
                    on_click=select_date,
                    args=(cell_date,),
                    use_container_width=True,
                )

with list_col:
    selected_weekday = WEEKDAYS[(selected_date.weekday() + 1) % 7]
    st.markdown(f"## {selected_date.month}월 {selected_date.day}일({selected_weekday}) 할 일")
    day_todos = [todo for todo in all_todos if todo["due_date"] == selected_date.isoformat()]
    done_count = sum(bool(todo["is_done"]) for todo in day_todos)
    st.write(f"완료 {done_count}개 / 전체 {len(day_todos)}개")
    st.radio("보기", ("전체", "진행 중", "완료"), horizontal=True, key="view_filter")

    if not day_todos:
        st.info("이 날짜에는 할 일이 없습니다.")
    else:
        if st.session_state.view_filter == "진행 중":
            visible_todos = [todo for todo in day_todos if not todo["is_done"]]
        elif st.session_state.view_filter == "완료":
            visible_todos = [todo for todo in day_todos if todo["is_done"]]
        else:
            visible_todos = day_todos

        if not visible_todos:
            message = "완료한 할 일이 없습니다." if st.session_state.view_filter == "완료" else "진행 중인 할 일이 없습니다."
            st.info(message)
        for todo in visible_todos:
            check_col, title_col, edit_col, delete_col = st.columns([0.45, 4.8, 1.15, 1.15], vertical_alignment="center")
            checkbox_key = f"done_{todo['id']}"
            st.session_state.setdefault(checkbox_key, bool(todo["is_done"]))
            with check_col:
                st.checkbox(
                    "완료",
                    key=checkbox_key,
                    label_visibility="collapsed",
                    on_change=toggle_todo,
                    args=(todo["id"],),
                )
            with title_col:
                done_class = " done" if todo["is_done"] else ""
                st.markdown(
                    f'<div class="todo-title{done_class}">{html.escape(todo["title"])}</div>',
                    unsafe_allow_html=True,
                )
            with edit_col:
                if st.button("수정", key=f"edit_{todo['id']}", use_container_width=True):
                    st.session_state.edit_todo_id = todo["id"]
                    st.session_state.edit_title = todo["title"]
                    st.session_state.edit_due_date = date.fromisoformat(todo["due_date"])
                    st.session_state.edit_error = ""
                    st.rerun()
            with delete_col:
                if st.button("삭제", key=f"delete_{todo['id']}", use_container_width=True):
                    st.session_state.delete_todo_id = todo["id"]
                    st.rerun()

if st.session_state.edit_todo_id is not None:
    dialog_todo = next(
        (todo for todo in all_todos if todo["id"] == st.session_state.edit_todo_id), None
    )
    if dialog_todo:
        edit_dialog(dialog_todo)
if st.session_state.delete_todo_id is not None:
    dialog_todo = next(
        (todo for todo in all_todos if todo["id"] == st.session_state.delete_todo_id), None
    )
    if dialog_todo:
        delete_dialog(dialog_todo)
