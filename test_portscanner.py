import unittest
from unittest.mock import patch, MagicMock
import socket
import tkinter as tk

from portscanner import PortScannerGUI

class TestPortScanner(unittest.TestCase):

    def setUp(self):
        self.root = tk.Tk()
        self.root.withdraw()  # Hide GUI during testing
        self.app = PortScannerGUI(self.root)

    def tearDown(self):
        self.root.destroy()

    def test_empty_target(self):
        self.app.target_entry.insert(0, "")
        self.app.start_port_entry.insert(0, "20")
        self.app.end_port_entry.insert(0, "25")
        self.assertFalse(self.app.target_entry.get())

    def test_valid_port_range(self):
        self.app.start_port_entry.insert(0, "20")
        self.app.end_port_entry.insert(0, "25")
        self.assertTrue(int(self.app.start_port_entry.get()) < int(self.app.end_port_entry.get()))

    def test_invalid_port_range(self):
        self.app.start_port_entry.insert(0, "30")
        self.app.end_port_entry.insert(0, "20")
        self.assertTrue(int(self.app.start_port_entry.get()) > int(self.app.end_port_entry.get()))

    @patch("socket.socket")
    def test_scan_port_open(self, mock_socket):
        mock_socket.return_value.connect_ex.return_value = 0
        result = self.app.scan_port("127.0.0.1", 80)
        self.assertEqual(result, "OPEN")

    @patch("socket.socket")
    def test_scan_port_closed(self, mock_socket):
        mock_socket.return_value.connect_ex.return_value = 1
        result = self.app.scan_port("127.0.0.1", 80)
        self.assertEqual(result, "CLOSED")

    @patch("socket.socket", side_effect=Exception)
    def test_scan_port_error(self, mock_socket):
        result = self.app.scan_port("127.0.0.1", 80)
        self.assertEqual(result, "ERROR")

    def test_initial_scanning_flag(self):
        self.assertFalse(self.app.is_scanning)

    def test_stop_scan(self):
        self.app.is_scanning = True
        self.app.stop_scan()
        self.assertFalse(self.app.is_scanning)

    def test_progress_bar_initial_value(self):
        self.assertEqual(self.app.progress['value'], 0)

    def test_window_title(self):
        self.assertEqual(self.root.title(), "Advanced Port Scanner")

    def test_target_entry_exists(self):
        self.assertIsNotNone(self.app.target_entry)

    def test_start_button_exists(self):
        self.assertIsNotNone(self.app.start_btn)

    def test_stop_button_disabled(self):
        self.assertEqual(self.app.stop_btn['state'], tk.DISABLED)

    def test_output_area_exists(self):
        self.assertIsNotNone(self.app.output)

    def test_thread_method_exists(self):
        self.assertTrue(hasattr(self.app, 'run_scan_thread'))


if __name__ == "__main__":
    unittest.main()
