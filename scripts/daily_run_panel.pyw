"""Daily News Run panel: start the daily run, watch it, hand it to Claude, register the send.

Double-click 'Daily News Panel.bat' (project root) or run:
    .venv\\Scripts\\pythonw.exe scripts\\daily_run_panel.pyw

"Send to Claude for review" resumes the same Claude Code conversation that reviews the
brief every day (session id in config/run_panel.json), so Claude keeps its context and
follows docs/DAILY_REVIEW_PLAYBOOK.md. Claude never registers the send; the operator does,
here, after sending.
"""
from __future__ import annotations

import glob
import json
import os
import re
import subprocess
import threading
import tkinter as tk
import webbrowser
from datetime import date, datetime, timedelta
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

ROOT = Path(__file__).resolve().parents[1]
PYTHON = ROOT / '.venv/Scripts/python.exe'
CONFIG = ROOT / 'config/run_panel.json'
REPORTS = ROOT / 'data/processed/reports'
REVIEW_LOGS = ROOT / 'data/logs/claude_review'
DAILY_TASK = 'CBSL News Intelligence Daily'
RETRAIN_TASK = 'CBSL News Model Weekly Retrain'
NO_WINDOW = 0x08000000
DETACHED = 0x00000008 | 0x00000200  # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP

COLORS = {'bg': '#f6f7f9', 'card': '#ffffff', 'ink': '#1f2933', 'muted': '#66788a', 'line': '#dde3ea',
          'blue': '#2563eb', 'green': '#15803d', 'amber': '#b45309', 'red': '#b91c1c', 'grey': '#94a3b8'}


def load_config() -> dict:
    defaults = {'session_id': 'e4e1aea3-27c9-43af-a6b4-c4f4a5894215', 'operator': ''}
    try:
        return {**defaults, **json.loads(CONFIG.read_text(encoding='utf-8'))}
    except (OSError, ValueError):
        return defaults


def save_config(cfg: dict) -> None:
    CONFIG.write_text(json.dumps(cfg, indent=2), encoding='utf-8')


def find_claude() -> str | None:
    """The Claude Code executable: on PATH, else the newest one bundled with the VS Code extension."""
    for name in ('claude.exe', 'claude'):
        for folder in os.environ.get('PATH', '').split(os.pathsep):
            if folder and (Path(folder) / name).is_file():
                return str(Path(folder) / name)
    found = glob.glob(str(Path.home() / '.vscode/extensions/anthropic.claude-code-*/resources/native-binary/claude.exe'))
    return max(found, key=os.path.getmtime) if found else None


def run_quiet(args: list[str], timeout: int = 60) -> subprocess.CompletedProcess:
    return subprocess.run(args, cwd=ROOT, capture_output=True, text=True, encoding='utf-8', errors='replace',
                          timeout=timeout, creationflags=NO_WINDOW)


def claude_busy(session_id: str) -> bool:
    """A background Claude still working on this conversation (started here, or still running from before)."""
    ps = ("Get-CimInstance Win32_Process -Filter \"Name='claude.exe'\" | Where-Object { $_.CommandLine -like '* -p *' -and "
          f"$_.CommandLine -like '*{session_id}*' }} | Measure-Object | Select-Object -ExpandProperty Count")
    try:
        return int((run_quiet(['powershell.exe', '-NoProfile', '-Command', ps], timeout=30).stdout or '0').strip() or 0) > 0
    except (ValueError, subprocess.SubprocessError):
        return False


def task_info() -> dict:
    ps = ("Get-ScheduledTask -TaskName '%s','%s' | ForEach-Object { $i = $_ | Get-ScheduledTaskInfo; "
          "[pscustomobject]@{Name=$_.TaskName; State=[string]$_.State; "
          "Last=$(if ($i.LastRunTime) {$i.LastRunTime.ToString('yyyy-MM-dd HH:mm')} else {''}); Result=$i.LastTaskResult; "
          "Next=$(if ($i.NextRunTime) {$i.NextRunTime.ToString('yyyy-MM-dd HH:mm')} else {''})} } | ConvertTo-Json" % (DAILY_TASK, RETRAIN_TASK))
    try:
        out = run_quiet(['powershell.exe', '-NoProfile', '-Command', ps], timeout=40).stdout
        data = json.loads(out) if out.strip() else []
        return {d['Name']: d for d in (data if isinstance(data, list) else [data])}
    except Exception:
        return {}


def read_text(path: Path) -> str:
    try:
        return path.read_bytes().replace(b'\0', b'').decode('utf-8', errors='replace').lstrip('﻿')
    except OSError:
        return ''


def read_json(path: Path) -> dict:
    try:
        return json.loads(read_text(path))
    except ValueError:
        return {}


def pid_alive(pid: int) -> bool:
    if not pid:
        return False
    out = run_quiet(['tasklist', '/FI', f'PID eq {pid}', '/NH'], timeout=20).stdout
    return str(pid) in out


class Status:
    """Everything the panel shows for one day, gathered off the UI thread."""

    def __init__(self, day: str):
        self.day = day
        compact = day.replace('-', '')
        self.window = REPORTS / day / 'window_1d'
        self.brief = self.window / f'Daily Financial Sector News Brief {day}.html'
        self.interactive = self.window / f'Daily Financial Sector News Brief {day} Interactive.html'
        self.note = ROOT / 'data/delivery' / day / 'CLAUDE_REVIEW.md'
        self.tasks = task_info()
        logs = sorted((ROOT / 'data/logs/scheduler').glob(f'news_pipeline_{compact}_*.log'))
        self.run_log = logs[-1] if logs else None
        log = read_text(self.run_log) if self.run_log else ''
        stages = re.findall(r'^=== (.+?) ===\s*$', log, re.M)
        self.stage = stages[-1].title() if stages else ''
        self.log_tail = '\n'.join(log.splitlines()[-250:])
        last = read_json(ROOT / 'data/scheduler/last_run_status.json')
        self.run_status = last if last.get('run_date') == day else {}
        self.release = read_json(self.window / 'integrated_release_result.json')
        self.sent = read_json(self.window / 'SENT_EDITION.json')
        self.review = read_json(REVIEW_LOGS / f'{day}.state.json')
        self.review_running = bool(self.review) and not self.review.get('finished') and pid_alive(int(self.review.get('pid') or 0))
        self.review_text = render_stream(REVIEW_LOGS / self.review['log']) if self.review.get('log') else ''
        retrain_logs = sorted((ROOT / 'data/logs').glob('weekly_retrain_*.log'))
        # A log that says "nothing to do" is a skipped duplicate; judge the run before it.
        retrain_logs = [p for p in retrain_logs if 'nothing to do' not in read_text(p)]
        last_text = read_text(retrain_logs[-1]) if retrain_logs else ''
        verdicts = re.findall(r'^\[RETRAIN\].*$', last_text, re.M)
        self.retrain_last = verdicts[-1] if verdicts else (retrain_logs[-1].stem.replace('weekly_retrain_', 'last log ') if retrain_logs else 'no runs yet')
        # 30 Nov and 7 Dec 2026: training died with no verdict and the panel said "Idle".
        self.retrain_unfinished = bool(retrain_logs) and not verdicts

    @property
    def daily(self) -> dict:
        return self.tasks.get(DAILY_TASK, {})

    @property
    def running(self) -> bool:
        return self.daily.get('State') == 'Running'

    def phase(self) -> tuple[str, str, int, str]:
        """(headline, colour, completed steps out of 4, what the operator does next)."""
        if self.sent:
            return (f"Sent at {str(self.sent.get('sent_at', ''))[11:16]}, {self.sent.get('event_count', '?')} stories", 'green', 4,
                    'Done for this edition. Nothing more to do.')
        if self.review_running:
            return ('Claude is reviewing the run', 'blue', 1,
                    'Claude is checking every article and building the final brief. Follow it in the Claude tab (about 20 to 40 minutes).')
        if self.brief.is_file() and self.release.get('status') == 'QA_PASS_NOT_DELIVERED':
            return (f"Ready to send: {self.release.get('events', '?')} stories, QA passed", 'green', 3,
                    'Read the Review note, open the final brief and send it as usual, then click “Register as sent”.')
        if self.running:
            return (f"Run in progress{': ' + self.stage if self.stage else ''}", 'blue', 0,
                    'Collecting and checking the news. This takes about an hour; you can leave this window open.')
        if self.run_status.get('status') in ('FAILED', 'ERROR'):
            return (f"Run failed: {self.run_status.get('message', '')}", 'red', 0,
                    'Check the Run log tab, or describe the problem to Claude in the message box.')
        if self.run_status.get('status') in ('REVIEW_REQUIRED', 'SUCCESS', 'COMPLETED') or self.release:
            return ('Run finished: waiting for review', 'amber', 1, 'Click “Send to Claude for review”.')
        if self.day == date.today().isoformat() and datetime.now().hour < 8:
            return ('Not started yet', 'grey', 0, 'The run starts by itself at 08:00.')
        return ('Not started', 'grey', 0, 'Click “Start today’s run”.')


def render_stream(path: Path) -> str:
    """Claude's stream-json output as plain lines: what it says and which tools it runs."""
    lines = []
    for raw in read_text(path).splitlines():
        try:
            event = json.loads(raw)
        except ValueError:
            if raw.strip():
                lines.append(raw)
            continue
        if event.get('type') == 'assistant':
            for part in event.get('message', {}).get('content', []):
                if part.get('type') == 'text' and part.get('text', '').strip():
                    lines.append(part['text'].strip())
                elif part.get('type') == 'tool_use':
                    detail = part.get('input', {})
                    what = detail.get('description') or detail.get('command') or detail.get('file_path') or ''
                    lines.append(f"   → {part.get('name')}: {str(what)[:110]}")
        elif event.get('type') == 'result':
            lines.append(('✖ ' if event.get('is_error') else '✔ ') + 'Claude finished.')
    return '\n'.join(lines)


FRIENDLY = {'QA_PASS_NOT_DELIVERED': 'QA passed, not sent yet', 'HOLD_FOR_REVIEW': 'Held for review', 'REVIEW_REQUIRED': 'Waiting for review',
            'RUNNING': 'Running', 'SUCCESS': 'Finished', 'FAILED': 'Failed'}
STEPS = ('Run', 'Claude review', 'Final brief', 'Sent')
FONT = 'Segoe UI'


class Panel(tk.Tk):
    def __init__(self):
        super().__init__()
        self.cfg = load_config()
        self.claude = find_claude()
        self.status: Status | None = None
        self.busy = False
        self.steps_state = (0, 'grey')
        self.title('Daily News Run')
        self.geometry('1080x800')
        self.minsize(960, 680)
        self.configure(bg=COLORS['bg'])
        self._style()
        self._build()
        self._tick()

    def _tick(self):
        self.refresh()
        self.after(10000, self._tick)

    # ---------- look ----------
    def _style(self):
        s = ttk.Style(self)
        s.theme_use('clam')
        c = COLORS
        s.configure('.', background=c['bg'], foreground=c['ink'], font=(FONT, 10), bordercolor=c['line'], focuscolor=c['blue'])
        s.configure('Card.TFrame', background=c['card'])
        s.configure('Bar.TFrame', background=c['card'])
        s.configure('Card.TLabel', background=c['card'], foreground=c['ink'])
        s.configure('Muted.TLabel', background=c['card'], foreground=c['muted'], font=(FONT, 9))
        s.configure('Cap.TLabel', background=c['card'], foreground=c['muted'], font=(FONT, 9))
        s.configure('Value.TLabel', background=c['card'], foreground=c['ink'], font=(FONT + ' Semibold', 13))
        s.configure('Title.TLabel', background=c['card'], font=(FONT + ' Semibold', 15))
        s.configure('Sub.TLabel', background=c['card'], foreground=c['muted'], font=(FONT, 9))
        s.configure('Phase.TLabel', background=c['card'], font=(FONT + ' Semibold', 15))
        s.configure('Hint.TLabel', background=c['card'], foreground=c['ink'], font=(FONT, 10))
        s.configure('TEntry', fieldbackground='white', bordercolor=c['line'], lightcolor=c['line'], padding=5)
        # Buttons: one filled style for the main actions, an outlined one for the rest;
        # disabled buttons are quiet grey, never washed-out blue.
        s.configure('Primary.TButton', font=(FONT + ' Semibold', 10), padding=(16, 9), foreground='white',
                    background=c['blue'], bordercolor=c['blue'], lightcolor=c['blue'], darkcolor=c['blue'])
        s.map('Primary.TButton', background=[('disabled', '#eef1f5'), ('pressed', '#1e40af'), ('active', '#1d4ed8')],
              foreground=[('disabled', '#a3afbd')], bordercolor=[('disabled', '#e1e6ec')],
              lightcolor=[('disabled', '#eef1f5')], darkcolor=[('disabled', '#eef1f5')])
        s.configure('TButton', font=(FONT, 10), padding=(14, 8), background='white', bordercolor=c['line'],
                    lightcolor='white', darkcolor='white')
        s.map('TButton', background=[('disabled', '#f6f7f9'), ('active', '#eef3fb')], foreground=[('disabled', '#a3afbd')])
        s.configure('Small.TButton', font=(FONT, 9), padding=(8, 4))
        s.configure('TNotebook', background=c['bg'], borderwidth=0, tabmargins=(0, 0, 0, 0))
        s.configure('TNotebook.Tab', font=(FONT, 10), padding=(18, 7), background='#e8ecf1', bordercolor=c['line'],
                    lightcolor='#e8ecf1')
        s.map('TNotebook.Tab', background=[('selected', 'white')], lightcolor=[('selected', 'white')],
              foreground=[('selected', c['blue'])])

    def _card(self, parent, padding=16):
        frame = ttk.Frame(parent, style='Card.TFrame', padding=padding)
        return frame

    def _build(self):
        c = COLORS
        # Header bar
        bar = ttk.Frame(self, style='Bar.TFrame', padding=(20, 12))
        bar.pack(fill='x')
        titles = ttk.Frame(bar, style='Bar.TFrame')
        titles.pack(side='left')
        ttk.Label(titles, text='Daily News Run', style='Title.TLabel').pack(anchor='w')
        ttk.Label(titles, text='Daily Financial Sector News Brief', style='Sub.TLabel').pack(anchor='w')
        right = ttk.Frame(bar, style='Bar.TFrame')
        right.pack(side='right')
        ttk.Label(right, text='Operator', style='Cap.TLabel').grid(row=0, column=5, sticky='w', padx=(18, 0))
        self.operator = tk.StringVar(value=self.cfg.get('operator', ''))
        ttk.Entry(right, textvariable=self.operator, width=18).grid(row=1, column=5, padx=(18, 0))
        ttk.Label(right, text='Edition date', style='Cap.TLabel').grid(row=0, column=1, columnspan=3, sticky='w')
        self.day = tk.StringVar(value=date.today().isoformat())
        ttk.Button(right, text='‹', width=2, style='Small.TButton', command=lambda: self.shift(-1)).grid(row=1, column=0, padx=(0, 4))
        ttk.Entry(right, textvariable=self.day, width=11, justify='center').grid(row=1, column=1)
        ttk.Button(right, text='›', width=2, style='Small.TButton', command=lambda: self.shift(1)).grid(row=1, column=2, padx=(4, 0))
        ttk.Button(right, text='Today', style='Small.TButton', command=lambda: self.day.set(date.today().isoformat())).grid(row=1, column=3, padx=(6, 0))
        self.day.trace_add('write', lambda *_: self.after(350, self._date_changed))
        tk.Frame(self, height=1, bg=c['line']).pack(fill='x')

        body = ttk.Frame(self, padding=(20, 14, 20, 8))
        body.pack(fill='both', expand=True)

        # Status card: phase, next step, progress
        head = self._card(body, padding=(20, 16))
        head.pack(fill='x')
        top = ttk.Frame(head, style='Card.TFrame')
        top.pack(fill='x')
        self.dot = tk.Canvas(top, width=16, height=16, bg=c['card'], highlightthickness=0)
        self.dot.pack(side='left', padx=(0, 10))
        self.phase = ttk.Label(top, text='Loading…', style='Phase.TLabel')
        self.phase.pack(side='left')
        self.hint = ttk.Label(head, text='', style='Hint.TLabel', wraplength=900, justify='left')
        self.hint.pack(anchor='w', pady=(6, 12))
        self.steps = tk.Canvas(head, height=58, bg=c['card'], highlightthickness=0)
        self.steps.pack(fill='x')
        self.steps.bind('<Configure>', lambda _e: self._draw_steps(*self.steps_state))

        # Information tiles
        tiles = ttk.Frame(body)
        tiles.pack(fill='x', pady=(12, 0))
        self.tiles = {}
        for i, (key, caption) in enumerate((('run', 'Daily run'), ('stories', 'Articles and stories'),
                                            ('files', 'Final files'), ('retrain', 'Model retrain'))):
            tile = self._card(tiles, padding=(16, 12))
            tile.grid(row=0, column=i, sticky='nsew', padx=(0 if i == 0 else 10, 0))
            tiles.columnconfigure(i, weight=1, uniform='tile')
            ttk.Label(tile, text=caption.upper(), style='Cap.TLabel').pack(anchor='w')
            value = ttk.Label(tile, text='…', style='Value.TLabel')
            value.pack(anchor='w', pady=(2, 0))
            detail = ttk.Label(tile, text='', style='Muted.TLabel', wraplength=210, justify='left')
            detail.pack(anchor='w')
            self.tiles[key] = (value, detail)

        # Actions
        actions = self._card(body, padding=(20, 14))
        actions.pack(fill='x', pady=(12, 0))
        row = ttk.Frame(actions, style='Card.TFrame')
        row.pack(fill='x')
        self.b_run = ttk.Button(row, text='Start today’s run', style='Primary.TButton', command=self.start_run)
        self.b_review = ttk.Button(row, text='Send to Claude for review', style='Primary.TButton', command=self.send_review)
        self.b_sent = ttk.Button(row, text='Register as sent…', style='Primary.TButton', command=self.register_sent)
        for b in (self.b_run, self.b_review, self.b_sent):
            b.pack(side='left', padx=(0, 10))
        outputs = ttk.Frame(actions, style='Card.TFrame')
        outputs.pack(fill='x', pady=(12, 0))
        ttk.Label(outputs, text='Outputs', style='Card.TLabel', width=17).pack(side='left')
        self.b_brief = ttk.Button(outputs, text='Open final brief', command=lambda: self.open(self.status.brief))
        self.b_inter = ttk.Button(outputs, text='Open Interactive', command=lambda: self.open(self.status.interactive))
        self.b_folder = ttk.Button(outputs, text='Open folder', command=lambda: self.open(self.status.window))
        self.b_runlog = ttk.Button(outputs, text='Open run log', command=lambda: self.open(self.status.run_log))
        for b in (self.b_brief, self.b_inter, self.b_folder, self.b_runlog):
            b.pack(side='left', padx=(0, 8))
        msg = ttk.Frame(actions, style='Card.TFrame')
        msg.pack(fill='x', pady=(14, 0))
        msg.columnconfigure(1, weight=1)
        ttk.Label(msg, text='Message to Claude', style='Card.TLabel', width=17).grid(row=0, column=0, sticky='w')
        self.message = tk.StringVar()
        self.entry = ttk.Entry(msg, textvariable=self.message, font=(FONT, 10))
        self.entry.grid(row=0, column=1, sticky='ew')
        self.entry.bind('<Return>', lambda _e: self.send_message())
        self.b_msg = ttk.Button(msg, text='Send', command=self.send_message)
        self.b_msg.grid(row=0, column=2, padx=(10, 0))
        ttk.Label(msg, text='For example: “remove the AIA story”, “why was the DFCC story left out?”, “shorten the Fitch summary”.',
                  style='Muted.TLabel').grid(row=1, column=1, sticky='w', pady=(4, 0))

        # Tabs
        tabs = ttk.Notebook(body)
        tabs.pack(fill='both', expand=True, pady=(12, 0))
        self.t_claude = self._text_tab(tabs, 'Claude', (FONT, 10))
        self.t_note = self._text_tab(tabs, 'Review note', (FONT, 10))
        self.t_log = self._text_tab(tabs, 'Run log', ('Consolas', 9))
        self.footer = ttk.Label(self, text='', foreground=c['muted'], font=(FONT, 9), padding=(20, 2, 20, 8))
        self.footer.pack(fill='x')

    def _text_tab(self, tabs, title, font):
        frame = tk.Frame(tabs, bg='white')
        text = tk.Text(frame, wrap='word', font=font, bg='white', fg=COLORS['ink'], relief='flat', padx=14, pady=10,
                       spacing1=2, spacing3=2, borderwidth=0, highlightthickness=0)
        bar = ttk.Scrollbar(frame, command=text.yview)
        text.configure(yscrollcommand=bar.set, state='disabled')
        bar.pack(side='right', fill='y')
        text.pack(fill='both', expand=True)
        tabs.add(frame, text=title)
        return text

    def _set_text(self, widget: tk.Text, value: str, follow: bool = True):
        if widget.get('1.0', 'end-1c') == value:
            return
        at_end = widget.yview()[1] > 0.98
        widget.configure(state='normal')
        widget.delete('1.0', 'end')
        widget.insert('1.0', value)
        widget.configure(state='disabled')
        if follow and at_end:
            widget.see('end')

    def _draw_steps(self, done: int, colour: str):
        """Numbered circles joined by a line, labels underneath: done (tick), current, to do."""
        self.steps_state = (done, colour)
        c = self.steps
        c.delete('all')
        width = c.winfo_width()
        if width < 50:
            return
        margin, r, y = 60, 13, 16
        xs = [margin + i * (width - 2 * margin) / (len(STEPS) - 1) for i in range(len(STEPS))]
        for i in range(len(STEPS) - 1):
            c.create_line(xs[i] + r + 4, y, xs[i + 1] - r - 4, y, width=3,
                          fill=COLORS['green'] if i + 1 <= done else COLORS['line'])
        for i, (x, name) in enumerate(zip(xs, STEPS)):
            if i < done:
                fill, mark, ink = COLORS['green'], '✓', 'white'
            elif i == done and done < len(STEPS):
                fill, mark, ink = COLORS[colour], str(i + 1), 'white'
            else:
                fill, mark, ink = '#e8ecf1', str(i + 1), COLORS['muted']
            c.create_oval(x - r, y - r, x + r, y + r, fill=fill, outline='')
            c.create_text(x, y, text=mark, fill=ink, font=(FONT + ' Semibold', 10))
            weight = (FONT + ' Semibold', 10) if i == done else (FONT, 10)
            c.create_text(x, y + r + 14, text=name, fill=COLORS['ink'] if i <= done else COLORS['muted'], font=weight)

    # ---------- refresh ----------
    def shift(self, days: int):
        try:
            current = date.fromisoformat(self.day.get().strip())
        except ValueError:
            current = date.today()
        self.day.set((current + timedelta(days=days)).isoformat())

    def _date_changed(self):
        try:
            date.fromisoformat(self.day.get().strip())
        except ValueError:
            return
        self.phase.configure(text='Loading…', foreground=COLORS['muted'])
        self.refresh()

    def refresh(self):
        if self.busy:
            return
        self.busy = True
        threading.Thread(target=self._gather, args=(self.day.get().strip(),), daemon=True).start()

    def _gather(self, day: str):
        try:
            status, error = Status(day), ''
        except Exception as exc:  # keep the panel alive whatever a file holds
            status, error = None, str(exc)
        self.after(0, lambda: self._show(status, error))

    def _show(self, st: Status | None, error: str = ''):
        self.busy = False
        if not st:
            self.footer.configure(text=f'Could not read the status: {error}')
            return
        if st.day != self.day.get().strip():  # the date changed while this was being read
            self.refresh()
            return
        self.status = st
        text, colour, done, hint = st.phase()
        self.phase.configure(text=text, foreground=COLORS[colour])
        self.dot.delete('all')
        self.dot.create_oval(2, 2, 14, 14, fill=COLORS[colour], outline='')
        self.hint.configure(text='Next: ' + hint)
        self._draw_steps(done, colour)

        d = st.daily
        state = {'Running': 'Running now', 'Ready': 'Idle', 'Disabled': 'Disabled'}.get(d.get('State', ''), d.get('State', 'Unknown'))
        self._tile('run', state, f"Last started {d.get('Last', '-')}\nNext {d.get('Next', '-')}" + (f"\nStage: {st.stage}" if st.running and st.stage else ''))
        if st.release:
            status = 'Sent' if st.sent else FRIENDLY.get(st.release.get('status', ''), st.release.get('status', ''))
            issues = len(st.release.get('issues') or [])
            self._tile('stories', f"{st.release.get('events', '?')} stories", f"from {st.release.get('articles', '?')} articles\n{status}"
                       + (f", {issues} open issue{'s' if issues != 1 else ''}" if issues else ''))
        else:
            self._tile('stories', '–', 'Appears when the run finishes')
        files = sum(p.is_file() for p in (st.brief, st.interactive))
        self._tile('files', {0: 'Not built', 1: 'Brief only', 2: 'Both ready'}[files], 'Final brief and Interactive version')
        rt = st.tasks.get(RETRAIN_TASK, {})
        verdict = st.retrain_last
        m = re.search(r'\[RETRAIN\] (.+?):', verdict)
        if rt.get('State') == 'Running':
            retrain_value = 'Running now'
        elif st.retrain_unfinished:
            retrain_value = 'Did not finish'
        else:
            retrain_value = m.group(1).capitalize() if m else 'Idle'
        self._tile('retrain', retrain_value,
                   'Last run stopped without a result; see its log' if retrain_value == 'Did not finish'
                   else 'Weekly, after Monday’s brief (about 10 hours)')

        sent = bool(st.sent)
        self._enable(self.b_run, not st.running and not sent and st.day == date.today().isoformat())
        ready_for_review = not st.running and not sent and not st.review_running and bool(st.run_status or st.release)
        self._enable(self.b_review, ready_for_review and bool(self.claude))
        self._enable(self.b_sent, st.brief.is_file() and not sent)
        self._enable(self.b_msg, bool(self.claude) and not st.review_running)
        self._enable(self.b_brief, st.brief.is_file())
        self._enable(self.b_inter, st.interactive.is_file())
        self._enable(self.b_folder, st.window.is_dir())
        self._enable(self.b_runlog, bool(st.run_log))

        self._set_text(self.t_log, st.log_tail or 'No run log for this date yet.')
        self._set_text(self.t_claude, st.review_text or ('Claude has not been asked about this edition yet.' if self.claude else
                                                         'Claude Code was not found on this computer, so reviews must be asked in VS Code.'))
        self._set_text(self.t_note, read_text(st.note) or 'Claude writes its handover note here when the review is done.', follow=False)
        self.footer.configure(text=f"Updated {datetime.now():%H:%M:%S}    ·    Claude {'connected' if self.claude else 'not found'}"
                                   f"    ·    refreshes every 10 seconds")

    def _tile(self, key: str, value: str, detail: str):
        v, d = self.tiles[key]
        v.configure(text=value)
        d.configure(text=detail)

    @staticmethod
    def _enable(button: ttk.Button, on: bool):
        button.state(['!disabled'] if on else ['disabled'])

    # ---------- actions ----------
    def open(self, path: Path):
        if path and Path(path).exists():
            os.startfile(str(path))

    def _remember_operator(self) -> str:
        name = self.operator.get().strip()
        if name and name != self.cfg.get('operator'):
            self.cfg['operator'] = name
            save_config(self.cfg)
        return name

    def start_run(self):
        if self.day.get().strip() != date.today().isoformat():
            messagebox.showinfo('Today only', 'The run can only be started for today’s edition. Click “Today” first.')
            return
        if datetime.now().hour < 8:
            messagebox.showinfo('Too early', 'The daily run collects news up to 08:00 and skips if started earlier.\n'
                                             'It starts by itself at 08:00; start it here after 08:00 if it has not.')
            return
        if not messagebox.askyesno('Start the run', 'Start today’s daily run now? It takes about an hour.'):
            return
        out = run_quiet(['powershell.exe', '-NoProfile', '-Command', f"Start-ScheduledTask -TaskName '{DAILY_TASK}'"])
        if out.returncode:
            messagebox.showerror('Could not start', out.stderr or out.stdout)
        self.after(1500, self.refresh)

    def _launch_claude(self, prompt: str, kind: str):
        st = self.status
        if not self.claude or not st:
            return
        # One Claude at a time: a message sent during a review started a second copy that
        # rebuilt the same edition over the first (23 Nov 2026).
        if claude_busy(self.cfg['session_id']):
            messagebox.showinfo('Claude is still working',
                                'Claude is still working on the last request. Watch the Claude tab; '
                                'send your message when it says it has finished.')
            return
        REVIEW_LOGS.mkdir(parents=True, exist_ok=True)
        log = f"{st.day}_{datetime.now():%H%M%S}_{kind}.jsonl"
        with open(REVIEW_LOGS / log, 'w', encoding='utf-8') as out:
            proc = subprocess.Popen([self.claude, '-p', prompt, '--resume', self.cfg['session_id'], '--permission-mode', 'auto',
                                     '--output-format', 'stream-json', '--verbose'],
                                    cwd=ROOT, stdout=out, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                                    creationflags=DETACHED | NO_WINDOW)
        state = {'pid': proc.pid, 'kind': kind, 'log': log, 'started': datetime.now().isoformat(timespec='seconds'),
                 'operator': self.operator.get().strip()}
        (REVIEW_LOGS / f'{st.day}.state.json').write_text(json.dumps(state, indent=1), encoding='utf-8')
        threading.Thread(target=self._wait, args=(proc, st.day), daemon=True).start()
        self.after(800, self.refresh)

    def _wait(self, proc: subprocess.Popen, day: str):
        code = proc.wait()
        path = REVIEW_LOGS / f'{day}.state.json'
        state = read_json(path)
        state.update(finished=datetime.now().isoformat(timespec='seconds'), exit_code=code)
        path.write_text(json.dumps(state, indent=1), encoding='utf-8')

    def send_review(self):
        name = self._remember_operator()
        if not name:
            messagebox.showwarning('Operator', 'Type your name in “Operator” (top right) first.')
            return
        st = self.status
        prompt = (f"[Run panel: {name}] The {st.day} daily run has finished (status "
                  f"{st.run_status.get('status') or st.release.get('status', 'unknown')}). thanuka is away; {name} is operating. "
                  f"Do the usual daily review exactly as on previous days, following docs/DAILY_REVIEW_PLAYBOOK.md and the "
                  f"standing rules in memory: review every article, sign the decisions, build the final brief and the "
                  f"Interactive version, fix the summaries, make any fixes permanent with tests, and write "
                  f"data/delivery/{st.day}/CLAUDE_REVIEW.md as a short plain handover for {name}. Do not register the send.")
        self._launch_claude(prompt, 'review')

    def send_message(self):
        text = self.message.get().strip()
        if not text or not self.status:
            return
        name = self._remember_operator() or 'operator'
        prompt = (f"[Run panel: {name}] {text}\n\n(Sent from the run panel for the {self.status.day} edition. Reply briefly. "
                  f"If you change the edition, rebuild the final and Interactive files and update "
                  f"data/delivery/{self.status.day}/CLAUDE_REVIEW.md.)")
        self.message.set('')
        self._launch_claude(prompt, 'message')

    def register_sent(self):
        RegisterDialog(self, self.status, self._remember_operator())


class RegisterDialog(tk.Toplevel):
    def __init__(self, panel: Panel, st: Status, operator: str):
        super().__init__(panel)
        self.panel, self.st = panel, st
        self.title('Register as sent')
        self.configure(bg=COLORS['bg'], padx=18, pady=16)
        self.resizable(False, False)
        self.transient(panel)
        downloads = Path.home() / 'Downloads' / st.brief.name
        self.file = tk.StringVar(value=str(downloads if downloads.is_file() else st.brief))
        self.who = tk.StringVar(value=operator)
        self.when = tk.StringVar(value=datetime.now().strftime('%Y-%m-%d %H:%M'))
        self.ok = tk.BooleanVar()
        ttk.Label(self, text=f'Edition {st.day}', font=('Segoe UI Semibold', 12)).grid(row=0, column=0, columnspan=3, sticky='w', pady=(0, 10))
        ttk.Label(self, text='File that was sent').grid(row=1, column=0, sticky='w')
        ttk.Entry(self, textvariable=self.file, width=62).grid(row=1, column=1, pady=3)
        ttk.Button(self, text='…', width=3, command=self.pick).grid(row=1, column=2, padx=(4, 0))
        ttk.Label(self, text='Sent by').grid(row=2, column=0, sticky='w')
        ttk.Entry(self, textvariable=self.who, width=30).grid(row=2, column=1, sticky='w', pady=3)
        ttk.Label(self, text='Sent at (YYYY-MM-DD HH:MM)').grid(row=3, column=0, sticky='w')
        ttk.Entry(self, textvariable=self.when, width=18).grid(row=3, column=1, sticky='w', pady=3)
        ttk.Checkbutton(self, text='I confirm this edition has been sent to the recipients', variable=self.ok).grid(
            row=4, column=0, columnspan=3, sticky='w', pady=(10, 4))
        ttk.Button(self, text='Register', style='Primary.TButton', command=self.submit).grid(row=5, column=1, sticky='e', pady=(8, 0))
        ttk.Button(self, text='Cancel', command=self.destroy).grid(row=5, column=2, pady=(8, 0), padx=(6, 0))

    def pick(self):
        name = filedialog.askopenfilename(initialdir=str(Path(self.file.get()).parent), filetypes=[('HTML', '*.html')])
        if name:
            self.file.set(name)

    def submit(self):
        if not self.ok.get():
            messagebox.showwarning('Confirm', 'Tick the box to confirm the edition was sent.', parent=self)
            return
        try:
            sent_at = datetime.strptime(self.when.get().strip(), '%Y-%m-%d %H:%M').strftime('%Y-%m-%dT%H:%M:00+05:30')
        except ValueError:
            messagebox.showerror('Time', 'Write the time as YYYY-MM-DD HH:MM, e.g. 2026-11-23 10:15.', parent=self)
            return
        who = self.who.get().strip()
        if not who or not Path(self.file.get()).is_file():
            messagebox.showerror('Missing', 'Give the sender’s name and an existing file.', parent=self)
            return
        out = run_quiet([str(PYTHON), 'scripts/news_release_gate.py', 'register-sent', '--date', self.st.day, '--file', self.file.get(),
                         '--operator', who, '--sent-at', sent_at, '--confirm-sent'], timeout=300)
        if out.returncode == 0 and 'REGISTERED' in out.stdout:
            messagebox.showinfo('Registered', f'The {self.st.day} edition is registered as sent at {sent_at[11:16]}.', parent=self)
            self.destroy()
            self.panel.refresh()
        else:
            messagebox.showerror('Not registered', (out.stdout + out.stderr)[-1500:], parent=self)


if __name__ == '__main__':
    Panel().mainloop()
