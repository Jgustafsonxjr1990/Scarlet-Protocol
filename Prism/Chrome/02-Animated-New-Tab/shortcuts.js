import { website } from './state.js';
import { icon } from './icons.js';

const $ = (id) => document.getElementById(id);

export class Shortcuts {
  constructor(getState, save, say) {
    this.getState = getState;
    this.save = save;
    this.say = say;
    $('add-shortcut').onclick = () => this.open();
    $('shortcut-form').onsubmit = (event) => {
      event.preventDefault();
      const url = website($('shortcut-url').value);
      const name = $('shortcut-name').value.trim();
      if (!url || !name) {
        $('shortcut-error').hidden = false;
        return;
      }
      this.commit({ name, url });
    };
    $('remove-shortcut').onclick = () => this.commit(null);
  }
  open(index = -1) {
    const list = this.getState().shortcuts;
    this.index = index;
    this.original = JSON.stringify(list);
    $('shortcut-title').textContent = index === -1 ? 'Add shortcut' : 'Edit shortcut';
    $('shortcut-error').hidden = true;
    $('shortcut-name').value = list[index]?.name || '';
    $('shortcut-url').value = list[index]?.url || '';
    $('position-field').hidden = index < 0 || list.length < 2;
    $('remove-shortcut').hidden = index < 0;
    $('shortcut-position').replaceChildren(
      ...list.map((item, i) => new Option(String(i + 1), String(i)))
    );
    $('shortcut-position').value = String(index);
    $('shortcut-dialog').showModal();
    $('shortcut-name').focus();
  }
  commit(item) {
    const list = this.getState().shortcuts;
    $('shortcut-dialog').close();
    if (this.original !== JSON.stringify(list)) {
      this.say('Shortcuts changed in another tab. Reopen the editor to try again.');
      return;
    }
    if (this.index >= 0) {
      list.splice(this.index, 1);
      if (item) list.splice(Number($('shortcut-position').value), 0, item);
    } else if (item && list.length < 24) list.push(item);
    this.save();
    this.render();
  }
  render() {
    const list = this.getState().shortcuts;
    $('shortcuts').replaceChildren();
    list.forEach((item, index) => {
      const row = document.createElement('div');
      row.className = 'shortcut';
      const link = document.createElement('a');
      const name = document.createElement('span');
      name.textContent = item.name;
      link.href = item.url;
      link.title = item.url;
      link.append(icon('link'), name);
      const edit = document.createElement('button');
      edit.append(icon('edit'));
      edit.title = 'Edit ' + item.name;
      edit.setAttribute('aria-label', edit.title);
      edit.onclick = () => this.open(index);
      row.append(link, edit);
      $('shortcuts').append(row);
    });
    $('add-shortcut').disabled = list.length >= 24;
  }
}
