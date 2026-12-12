"""Put QThread worker classes here (instrument I/O, database queries, long jobs).

Rule: never touch widgets from a worker; emit pyqtSignal values and let the page controller
update the GUI. Controllers call worker.wait() in shutdown() so threads end with the window.
"""
