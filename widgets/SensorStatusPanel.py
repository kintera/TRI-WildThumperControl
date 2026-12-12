"""Responsive, non-scrolling sensor pills. Geometry is independent of telemetry."""
from PyQt6.QtCore import QRect, QSize, Qt, QEvent, QTimer
from PyQt6.QtWidgets import QLayout, QSizePolicy, QWidget


class FlowLayout(QLayout):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._items = []
        self.setContentsMargins(0, 0, 0, 0)
        self.setSpacing(6)

    def addItem(self, item):
        self._items.append(item)
        self.invalidate()

    def count(self):
        return len(self._items)

    def itemAt(self, index):
        return self._items[index] if 0 <= index < len(self._items) else None

    def takeAt(self, index):
        if 0 <= index < len(self._items):
            item = self._items.pop(index)
            self.invalidate()
            return item
        return None

    def expandingDirections(self):
        return Qt.Orientation.Horizontal

    def hasHeightForWidth(self):
        return True

    def heightForWidth(self, width):
        return self._arrange(QRect(0, 0, width, 0), False)

    def setGeometry(self, rect):
        super().setGeometry(rect)
        self._arrange(rect, True)

    def minimumSize(self):
        size = QSize(0, 0)
        for item in self._items:
            size = size.expandedTo(item.minimumSize())
        return size

    def sizeHint(self):
        width = max(360, self.minimumSize().width())
        return QSize(width, self.heightForWidth(width))

    def _arrange(self, rect, apply):
        x, y, row_height = rect.x(), rect.y(), 0
        right = rect.x() + max(0, rect.width())
        for item in self._items:
            hint = item.sizeHint().expandedTo(item.minimumSize())
            w, h = hint.width(), hint.height()
            if x != rect.x() and x + w > right:
                x = rect.x()
                y += row_height + self.spacing()
                row_height = 0
            if apply:
                item.setGeometry(QRect(x, y, w, h))
            x += w + self.spacing()
            row_height = max(row_height, h)
        return y + row_height - rect.y()


class SensorStatusPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.flow = FlowLayout(self)
        policy = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        policy.setHeightForWidth(True)
        self.setSizePolicy(policy)
        self._height_pending = False
        self.setFixedHeight(0)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.schedule_height()

    def event(self, event):
        result = super().event(event)
        if event.type() == QEvent.Type.LayoutRequest and hasattr(self, 'flow'):
            self.schedule_height()
        return result

    def schedule_height(self):
        if getattr(self, '_height_pending', False):
            return
        self._height_pending = True
        QTimer.singleShot(0, self.sync_height)

    def sync_height(self):
        self._height_pending = False
        height = self.heightForWidth(max(1, self.width()))
        if self.minimumHeight() != height or self.maximumHeight() != height:
            self.setFixedHeight(height)
            self.updateGeometry()

    def heightForWidth(self, width):
        return self.flow.heightForWidth(width)

    def sizeHint(self):
        return self.flow.sizeHint()

    def minimumSizeHint(self):
        return self.flow.minimumSize()

    def add_pill(self, pill):
        self.flow.addWidget(pill)
        self.updateGeometry()
        self.schedule_height()

    def remove_pill(self, pill):
        self.flow.removeWidget(pill)
        pill.hide()
        pill.deleteLater()
        self.updateGeometry()
        self.schedule_height()
