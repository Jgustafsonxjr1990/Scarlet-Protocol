import { icon } from './icons.js';
const $ = (id) => document.getElementById(id);

export class Workspace {
  constructor(getState, save, say, tabs) {
    this.getState = getState;
    this.save = save;
    this.say = say;
    this.tabs = tabs;
    this.results = [];
    this.selected = 0;
    this.timerCue = new Audio('sounds/focus-complete.oga');
    this.timerCue.volume = 0.55;
    this.installTasks();
    this.installPalette();
    this.installGlow();
    $('sound-cue').onchange = () => {
      this.getState().soundCue = $('sound-cue').checked;
      this.save();
    };
    $('test-cue').onclick = () => this.playCue();
    $('show-today').onchange = () => {
      this.getState().widgets.today = $('show-today').checked;
      this.save();
      this.sync();
    };
    this.sync();
  }

  playCue() {
    this.timerCue.currentTime = 0;
    this.timerCue.play().catch(() => this.say('Use Test sound to allow audio on this dashboard.'));
  }

  completeFocus(completedEnd) {
    if (!this.getState().soundCue) return;
    const playOnce = () => {
      const key = 'scarlet-last-focus-cue';
      if (localStorage.getItem(key) === String(completedEnd)) return;
      localStorage.setItem(key, String(completedEnd));
      this.playCue();
    };
    if (navigator.locks) {
      navigator.locks
        .request('scarlet-focus-cue', { ifAvailable: true }, (lock) => {
          if (lock) playOnce();
        })
        .catch(() => this.playCue());
    } else playOnce();
  }

  sync() {
    const state = this.getState();
    $('sound-cue').checked = state.soundCue;
    $('show-today').checked = state.widgets.today;
    $('today-widget').hidden = !state.widgets.today;
    this.renderTasks();
  }

  installTasks() {
    this.removed = [];
    $('task-form').onsubmit = (event) => {
      event.preventDefault();
      const title = $('task-title').value.trim();
      if (!title) return;
      const tasks = this.getState().tasks;
      if (tasks.length >= 30) {
        this.say('Your checklist holds 30 items. Clear completed items to make room.');
        return;
      }
      tasks.push({ id: crypto.randomUUID(), title, done: false, pinned: false });
      $('task-title').value = '';
      this.save();
      this.renderTasks();
    };
    $('task-filter').onclick = () => {
      const state = this.getState();
      state.hideDone = !state.hideDone;
      this.save();
      this.renderTasks();
    };
    $('edit-form').onsubmit = (event) => {
      event.preventDefault();
      const title = $('edit-task').value.trim();
      if (!title) return;
      const task = this.getState().tasks.find((item) => item.id === this.editId);
      $('task-dialog').close();
      if (!task) {
        this.say('That task was removed in another tab.');
        return;
      }
      task.title = title;
      task.pinned = $('pin-task').checked;
      this.save();
      this.renderTasks();
    };
    $('clear-tasks').onclick = () => this.removeTasks((task) => task.done);
    $('undo-tasks').onclick = () => {
      const tasks = this.getState().tasks;
      const missing = this.removed.filter(({ task }) => !tasks.some((item) => item.id === task.id));
      if (missing.length + tasks.length > 30) {
        this.say('Your checklist holds 30 items. Make room before restoring these tasks.');
        return;
      }
      for (const { task, index } of missing) tasks.splice(index, 0, task);
      this.removed = [];
      this.save();
      this.renderTasks();
    };
  }

  removeTasks(matches) {
    const state = this.getState();
    this.removed = state.tasks
      .map((task, index) => ({ task, index }))
      .filter(({ task }) => matches(task));
    state.tasks = state.tasks.filter((task) => !matches(task));
    this.save();
    this.renderTasks();
  }

  renderTasks() {
    const { tasks, hideDone } = this.getState();
    const completed = tasks.filter((task) => task.done).length;
    $('task-progress').textContent = completed + ' / ' + tasks.length;
    $('task-empty').hidden = tasks.length > 0;
    $('task-filter').hidden = !completed && !hideDone;
    $('task-filter').setAttribute('aria-pressed', String(hideDone));
    $('task-filter').textContent = hideDone ? 'Show all' : 'Hide done';
    $('task-filter-empty').hidden = !hideDone || !tasks.length || completed < tasks.length;
    $('task-meter').hidden = !tasks.length;
    $('task-meter').firstElementChild.style.width =
      (tasks.length ? (completed * 100) / tasks.length : 0) + '%';
    $('clear-tasks').disabled = completed === 0;
    $('undo-tasks').hidden = !this.removed.length;
    $('task-list').replaceChildren();
    const sorted = tasks
      .filter((task) => !hideDone || !task.done)
      .sort((a, b) => Number(b.pinned) - Number(a.pinned));
    for (const task of sorted) {
      const row = document.createElement('li');
      row.className = task.done ? 'task done' : 'task';
      const label = document.createElement('label');
      const toggle = document.createElement('input');
      toggle.type = 'checkbox';
      toggle.checked = task.done;
      toggle.onchange = () => {
        task.done = toggle.checked;
        this.save();
        this.renderTasks();
      };
      const title = document.createElement('span');
      title.textContent = task.title;
      label.append(toggle, title);
      if (task.pinned) {
        const mark = icon('pin');
        mark.classList.add('pinned');
        label.append(mark);
      }
      const edit = document.createElement('button');
      edit.append(icon('edit'));
      edit.setAttribute('aria-label', 'Edit ' + task.title);
      edit.onclick = () => {
        this.editId = task.id;
        $('edit-task').value = task.title;
        $('pin-task').checked = task.pinned;
        $('task-dialog').showModal();
        $('edit-task').focus();
      };
      const remove = document.createElement('button');
      remove.className = 'task-remove';
      remove.append(icon('close'));
      remove.setAttribute('aria-label', 'Remove ' + task.title);
      remove.onclick = () => this.removeTasks((item) => item.id === task.id);
      row.append(label, edit, remove);
      $('task-list').append(row);
    }
  }

  installPalette() {
    $('commands').onclick = () => this.openPalette();
    document.addEventListener('keydown', (event) => {
      if (document.body.classList.contains('scene') || event.repeat || event.isComposing) return;
      if (
        event.key === '/' &&
        !event.ctrlKey &&
        !event.metaKey &&
        !event.altKey &&
        !document.querySelector('dialog[open]') &&
        !event.target.closest('input, select, textarea, [contenteditable]')
      ) {
        event.preventDefault();
        $('query').focus();
      }
      if ((event.ctrlKey || event.metaKey || event.altKey) && event.key.toLowerCase() === 'k') {
        event.preventDefault();
        if ($('command-dialog').open) $('command-dialog').close();
        else if (!document.querySelector('dialog[open]')) this.openPalette();
      }
    });
    $('command-query').oninput = () => {
      this.selected = 0;
      this.renderCommands();
    };
    $('command-query').onkeydown = (event) => {
      if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
        event.preventDefault();
        const count = this.results.length;
        if (!count) return;
        this.selected = (this.selected + (event.key === 'ArrowDown' ? 1 : count - 1)) % count;
        this.markSelected();
      } else if (event.key === 'Enter') {
        event.preventDefault();
        this.activate(this.results[this.selected]);
      }
    };
  }

  openPalette() {
    $('command-query').value = '';
    this.selected = 0;
    this.renderCommands();
    $('command-dialog').showModal();
    $('command-query').focus();
  }

  commands() {
    const actions = [...document.querySelectorAll('#quick-actions .action')].map((button) => ({
      title: button.textContent,
      detail: 'Chrome action',
      run: () => button.click()
    }));
    actions.push(
      { title: 'Customize dashboard', detail: 'Appearance', run: () => $('customize').click() },
      { title: 'Focus view', detail: 'Workspace', run: () => $('focus-mode').click() },
      { title: 'Show background only', detail: 'Appearance', run: () => $('show-scene').click() },
      { title: 'Search the web', detail: 'Search', run: () => $('query').focus() }
    );
    if (this.getState().widgets.focus)
      actions.push({
        title: 'Start or pause focus timer',
        detail: 'Timer',
        run: () => $('timer-start').click()
      });
    if (!$('add-shortcut').disabled)
      actions.push({
        title: 'Add shortcut',
        detail: 'Search',
        run: () => $('add-shortcut').click()
      });
    if (this.getState().widgets.system)
      actions.push({
        title: 'System history',
        detail: 'Graphs',
        run: () => $('history-details').click()
      });
    if (this.getState().widgets.today) {
      actions.push({
        title: 'Add a task',
        detail: 'Checklist',
        run: () => $('task-title').focus()
      });
    }
    if (this.getState().widgets.workspace) {
      actions.push({ title: 'Write a note', detail: 'Scratchpad', run: () => $('notes').focus() });
    }
    for (const shortcut of this.getState().shortcuts) {
      actions.push({
        title: shortcut.name,
        detail: new URL(shortcut.url).hostname,
        run: () => location.assign(shortcut.url)
      });
    }
    if (this.tabs.enabled) {
      for (const tab of this.tabs.all) {
        actions.push({
          title: tab.title || 'Untitled tab',
          detail: 'Open tab',
          run: () =>
            chrome.tabs
              .update(tab.id, { active: true })
              .catch(() => this.say('That tab has closed.'))
        });
      }
    }
    return actions;
  }

  renderCommands() {
    const query = $('command-query').value.trim().toLowerCase();
    this.results = this.commands()
      .filter((item) => (item.title + ' ' + item.detail).toLowerCase().includes(query))
      .slice(0, 20);
    $('command-results').replaceChildren();
    $('command-empty').hidden = this.results.length !== 0;
    for (const [index, item] of this.results.entries()) {
      const button = document.createElement('button');
      button.type = 'button';
      button.id = 'command-item-' + index;
      button.className = 'command-result';
      button.setAttribute('role', 'option');
      const title = document.createElement('span');
      const detail = document.createElement('small');
      title.textContent = item.title;
      detail.textContent = item.detail;
      button.append(title, detail);
      button.onclick = () => this.activate(item);
      $('command-results').append(button);
    }
    this.markSelected();
  }

  markSelected() {
    const buttons = [...$('command-results').children];
    buttons.forEach((button, index) => {
      button.classList.toggle('selected', index === this.selected);
      button.setAttribute('aria-selected', String(index === this.selected));
    });
    const current = buttons[this.selected];
    $('command-query').setAttribute('aria-activedescendant', current?.id || '');
    current?.scrollIntoView({ block: 'nearest' });
  }

  activate(item) {
    if (!item) return;
    $('command-dialog').close();
    item.run();
  }

  installGlow() {
    let pending = false;
    let position;
    document.addEventListener(
      'pointermove',
      (event) => {
        const state = this.getState();
        if (
          state.paused ||
          state.motion === 'off' ||
          matchMedia('(prefers-reduced-motion: reduce)').matches
        )
          return;
        const card = event.target.closest('.panel');
        if (!card) return;
        position = { card, x: event.clientX, y: event.clientY };
        if (pending) return;
        pending = true;
        requestAnimationFrame(() => {
          pending = false;
          const { card, x, y } = position;
          const bounds = card.getBoundingClientRect();
          card.style.setProperty('--spot-x', x - bounds.left + 'px');
          card.style.setProperty('--spot-y', y - bounds.top + 'px');
        });
      },
      { passive: true }
    );
  }
}
