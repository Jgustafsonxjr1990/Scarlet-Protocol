# SPDX-License-Identifier: GPL-3.0-or-later
"""An optional local editor. The preview is synthetic and never tracks input."""
from dataclasses import replace
from math import sin
from time import monotonic
from PyQt6.QtCore import Qt, QTimer, QRectF
from PyQt6.QtGui import QColor, QPainter, QLinearGradient, QIcon
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel,
    QCheckBox, QSlider, QDialogButtonBox, QPushButton, QWidget, QColorDialog, QMessageBox)

import preferences
from illumination import Light


class Preview(QWidget):
    def __init__(self):
        super().__init__()
        self.setMinimumHeight(106)
        self.options = preferences.Options()
        self.still = False
        self.ticker = QTimer(self)
        self.ticker.timeout.connect(self.update)
        self.ticker.setInterval(32)
        self.setAccessibleName("Preview of a sample light trail and three click styles")

    def refresh(self, options, still):
        self.options = options
        self.still = still
        if (self.isVisible() and options.Enabled and options.Intensity and
                (options.TrailEnabled or options.ClickEnabled) and
                not (options.ReduceMotion or still)):
            self.ticker.start()
        else:
            self.ticker.stop()
        self.update()

    def showEvent(self, event):
        self.refresh(self.options, self.still)

    def hideEvent(self, event):
        self.ticker.stop()

    def paintEvent(self, event):
        w, h = self.width(), self.height()
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        bg = QLinearGradient(0, 0, w, h)
        bg.setColorAt(0, QColor('#0c0c11'))
        bg.setColorAt(.48, QColor('#20151f'))
        bg.setColorAt(1, QColor('#0b0c12'))
        p.setBrush(bg)
        p.setPen(QColor('#46313d'))
        p.drawRoundedRect(QRectF(.5,.5,w-1,h-1), 10, 10)
        opt = self.options
        light = Light(opt, self.still)
        t = monotonic()
        if opt.Enabled and opt.Intensity:
            if opt.TrailEnabled and not light.reduced:
                # A short illustrative stroke, independent of pointer activity.
                scale = min(.395*w, opt.TrailLength)
                for i in range(33):
                    u = i/32
                    light.add(t-(1-u)*opt.TrailLife*.0008, 19+u*scale,
                        .5*h+18*sin(.96*t-4.9*u), int(opt.DragOnly or sin(t*.97) > 0), 0)
            if opt.ClickEnabled:
                for i in range(3):
                    phase = .22 if light.reduced else .29+.14*sin(1.9*t-i*1.8)
                    light.rings.append((t-light.click_life*phase, w*(.533+.178*i), h*.5, i))
            light.draw(p, t)
        else:
            p.setPen(QColor('#eddde5'))
            p.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, 'Pointer light is off')
        p.end()


class Dialog(QDialog):
    def __init__(self, apply):
        super().__init__()
        self.apply = apply
        self.loading = True
        self.current = preferences.read()
        self.setWindowTitle('Scarlet Protocol • Pointer light')
        self.setWindowIcon(QIcon.fromTheme('preferences-desktop-cursors'))
        self.resize(612, 626)
        self.widgets = {}
        self.swatches = {}
        self.inputs = {}
        self.setStyleSheet("""
            QDialog { background: #101116; }
            QLabel, QCheckBox { color: #eee8ed; }
            QLabel#heading { font-size: 23px; font-weight: 600; color: #fff4f5; }
            QLabel#muted { color: #c4b8be; font-size: 12px; }
            QLabel#value { color: #ff7393; font-weight: 600; }
            QCheckBox { spacing: 8px; padding: 2px 0; }
            QCheckBox::indicator { width: 14px; height: 14px; border: 1px solid #88737d;
                background: #17171e; border-radius: 4px; }
            QCheckBox::indicator:checked { background: #ff1658; border: 2px solid #ff8bac; width: 12px; height: 12px; }
            QCheckBox:focus { color: #ff89ab; }
            QSlider { min-height: 20px; }
            QSlider::groove:horizontal { height: 4px; background: #43303a; border-radius: 2px; }
            QSlider::sub-page:horizontal { background: #e41951; border-radius: 2px; }
            QSlider::handle:horizontal { width: 12px; margin: -5px 0; border-radius: 7px;
               background: #ff3a71; border: 1px solid #ff99ac; }
            QPushButton { color: #f4edf0; background: #1c1d24; padding: 7px 13px;
               border: 1px solid #53414a; border-radius: 6px; }
            QPushButton:focus, QPushButton:hover { background: #3a1825; border: 1px solid #ff4567; }
            QPushButton#save { background: #b51445; border: 1px solid #ff356b; }
            QPushButton#save:hover { background: #dd154d; }
        """)
        root = QVBoxLayout(self)
        root.setContentsMargins(22, 18, 22, 18)
        root.setSpacing(10)
        header = QHBoxLayout()
        title = QLabel('Pointer light')
        title.setObjectName('heading')
        header.addWidget(title)
        header.addStretch()
        header.addWidget(self.toggle('Enabled', 'Enabled'))
        root.addLayout(header)
        self.preview = Preview()
        root.addWidget(self.preview)
        hint = QLabel('Sample trail     ·     Left, right and middle clicks')
        hint.setObjectName('muted')
        root.addWidget(hint)
        switches = QGridLayout()
        for i, (k, label) in enumerate((('TrailEnabled', 'Motion trail'), ('ClickEnabled','Click rings'),
                ('DragFeedback','Drag accents'), ('DragOnly', 'Trail only while dragging'),
                ('ReduceMotion','Reduced motion'))):
            switches.addWidget(self.toggle(k,label), i//2, i%2)
        root.addLayout(switches)
        rows = QGridLayout()
        rows.setHorizontalSpacing(14)
        rows.setVerticalSpacing(3)
        for i, (k, label, units) in enumerate((('Intensity','Brightness','%'),
                ('TrailLength','Trail length',' px'), ('TrailLife','Trail fade',' ms'),
                ('TrailWidth','Filament width',' px'), ('ClickSize','Ring size',' px'),
                ('ClickLife','Ring fade',' ms'))):
            name = QLabel(label)
            rows.addWidget(name,i,0)
            control = QSlider(Qt.Orientation.Horizontal)
            control.setRange(*preferences.LIMITS[k])
            control.setObjectName(k)
            control.setAccessibleName(label)
            control.valueChanged.connect(self.changed)
            self.widgets[k] = control
            rows.addWidget(control,i,1)
            value = QLabel()
            value.setObjectName('value')
            value.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignVCenter)
            value.setMinimumWidth(76)
            self.inputs[k] = (value,units)
            rows.addWidget(value,i,2)
        rows.setColumnStretch(1,1)
        root.addLayout(rows)
        colors = QHBoxLayout()
        for k, label in (('TrailColor','Trail'),('Color0','Left'),('Color1','Right'),('Color2','Middle')):
            button = QPushButton(label)
            button.setAccessibleName(label+' color')
            button.setObjectName(k)
            button.clicked.connect(lambda _, key=k: self.choose(key))
            self.swatches[k] = button
            colors.addWidget(button)
        root.addLayout(colors)
        self.notice = QLabel()
        self.notice.setObjectName('muted')
        self.notice.setWordWrap(True)
        root.addWidget(self.notice)
        root.addStretch()
        roles = QDialogButtonBox.StandardButton
        box = QDialogButtonBox(roles.Ok | roles.Cancel | roles.Apply | roles.RestoreDefaults)
        box.button(roles.RestoreDefaults).setText('Use KWin settings')
        box.button(roles.RestoreDefaults).clicked.connect(lambda: self.populate(True))
        box.button(roles.Apply).clicked.connect(self.save)
        box.button(roles.Apply).setObjectName('apply')
        box.button(roles.Ok).setObjectName('save')
        box.accepted.connect(lambda: self.accept() if self.save() else None)
        box.rejected.connect(self.reject)
        root.addWidget(box)

    def toggle(self, key, name):
        check = QCheckBox(name)
        check.setObjectName(key)
        check.toggled.connect(self.changed)
        self.widgets[key] = check
        return check

    def populate(self, defaults=False):
        self.loading = True
        self.current = preferences.read(defaults)
        self.still = preferences.system_still()
        for key, widget in self.widgets.items():
            val = getattr(self.current, key)
            if isinstance(widget, QCheckBox):
                widget.setChecked(val)
            else:
                widget.setValue(val)
        self.loading = False
        self.changed()

    def choose(self, key):
        result = QColorDialog.getColor(QColor(getattr(self.current,key)), self, 'Choose light color')
        if result.isValid():
            self.current = replace(self.current, **{key:result.name()})
            self.changed()

    def changed(self):
        if self.loading:
            return
        fields = {k:w.isChecked() if isinstance(w,QCheckBox) else w.value()
                  for k,w in self.widgets.items()}
        self.current = replace(self.current, **fields)
        for k, (text,units) in self.inputs.items():
            value = fields[k]
            text.setText((f'{value/10:.1f}' if k=='TrailWidth' else str(value))+units)
        for k, button in self.swatches.items():
            color = getattr(self.current,k)
            button.setToolTip(color.upper())
            button.setStyleSheet(f'QPushButton {{ border-bottom: 3px solid {color}; }}')
        self.preview.refresh(self.current, self.still)
        if self.still or self.current.ReduceMotion:
            self.notice.setText('Reduced motion keeps a brief stationary click indicator and disables movement trails.')
        elif self.apply is None:
            self.notice.setText('The overlay is stopped. Apply saves these settings for its next launch.')
        else:
            self.notice.setText('Apply updates the lighting only. Your pointer theme and size stay unchanged.')

    def save(self):
        try:
            preferences.write(self.current)
        except OSError as error:
            QMessageBox.warning(self,'Could not save pointer lighting',str(error))
            return False
        if self.apply is not None:
            self.apply()
        self.notice.setText('Lighting settings saved.')
        return True
