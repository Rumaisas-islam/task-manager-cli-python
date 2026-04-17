import unittest
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from task_manager import TaskManager, TaskStatus, STATUS_TRANSITIONS


class TestTaskManager(unittest.TestCase):
    
    def setUp(self):
        self.test_file = "test_data.txt"
        self.tm = TaskManager(self.test_file)

    def tearDown(self):
        if os.path.exists(self.test_file):
            os.remove(self.test_file)
        backup_file = self.test_file.replace(".txt", "_backup.txt")
        if os.path.exists(backup_file):
            os.remove(backup_file)

    def test_add_task_function_exists(self):
        self.assertTrue(hasattr(self.tm, "add_task"))

    def test_validate_status_valid(self):
        self.assertEqual(self.tm._validate_status("待办"), TaskStatus.TODO)
        self.assertEqual(self.tm._validate_status("进行中"), TaskStatus.IN_PROGRESS)
        self.assertEqual(self.tm._validate_status("已完成"), TaskStatus.COMPLETED)
        self.assertEqual(self.tm._validate_status("已取消"), TaskStatus.CANCELLED)

    def test_validate_status_invalid(self):
        self.assertIsNone(self.tm._validate_status("无效状态"))
        self.assertIsNone(self.tm._validate_status(""))

    def test_validate_progress_valid(self):
        self.assertEqual(self.tm._validate_progress("0"), 0)
        self.assertEqual(self.tm._validate_progress("50"), 50)
        self.assertEqual(self.tm._validate_progress("100"), 100)

    def test_validate_progress_invalid(self):
        self.assertIsNone(self.tm._validate_progress("-1"))
        self.assertIsNone(self.tm._validate_progress("101"))
        self.assertIsNone(self.tm._validate_progress("abc"))

    def test_status_transitions_todo(self):
        self.assertIn(TaskStatus.IN_PROGRESS, STATUS_TRANSITIONS[TaskStatus.TODO])
        self.assertIn(TaskStatus.CANCELLED, STATUS_TRANSITIONS[TaskStatus.TODO])
        self.assertNotIn(TaskStatus.COMPLETED, STATUS_TRANSITIONS[TaskStatus.TODO])

    def test_status_transitions_in_progress(self):
        self.assertIn(TaskStatus.TODO, STATUS_TRANSITIONS[TaskStatus.IN_PROGRESS])
        self.assertIn(TaskStatus.COMPLETED, STATUS_TRANSITIONS[TaskStatus.IN_PROGRESS])
        self.assertIn(TaskStatus.CANCELLED, STATUS_TRANSITIONS[TaskStatus.IN_PROGRESS])

    def test_status_transitions_completed(self):
        self.assertIn(TaskStatus.IN_PROGRESS, STATUS_TRANSITIONS[TaskStatus.COMPLETED])
        self.assertNotIn(TaskStatus.TODO, STATUS_TRANSITIONS[TaskStatus.COMPLETED])

    def test_status_transitions_cancelled(self):
        self.assertIn(TaskStatus.TODO, STATUS_TRANSITIONS[TaskStatus.CANCELLED])
        self.assertNotIn(TaskStatus.IN_PROGRESS, STATUS_TRANSITIONS[TaskStatus.CANCELLED])

    def test_can_transition_to(self):
        self.assertTrue(self.tm._can_transition_to(TaskStatus.TODO, TaskStatus.IN_PROGRESS))
        self.assertFalse(self.tm._can_transition_to(TaskStatus.TODO, TaskStatus.COMPLETED))
        self.assertTrue(self.tm._can_transition_to(TaskStatus.IN_PROGRESS, TaskStatus.COMPLETED))

    def test_parse_tasks(self):
        lines = [
            "Title:Test Task\n",
            "Description:Test Description\n",
            "Deadline:2025-12-31\n",
            "Priority:High\n",
            "Category:Test\n",
            "Status:待办\n",
            "Progress:50\n",
            "==========================\n"
        ]
        tasks = self.tm._parse_tasks(lines)
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0]["Title"], "Test Task")
        self.assertEqual(tasks[0]["Status"], "待办")
        self.assertEqual(tasks[0]["Progress"], "50")

    def test_parse_tasks_multiple(self):
        lines = [
            "Title:Task 1\n",
            "Status:待办\n",
            "Progress:0\n",
            "==========================\n",
            "Title:Task 2\n",
            "Status:进行中\n",
            "Progress:50\n",
            "==========================\n"
        ]
        tasks = self.tm._parse_tasks(lines)
        self.assertEqual(len(tasks), 2)
        self.assertEqual(tasks[0]["Title"], "Task 1")
        self.assertEqual(tasks[1]["Status"], "进行中")


if __name__ == '__main__':
    unittest.main()
