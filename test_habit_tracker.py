import unittest
import os
import json
from datetime import datetime, timedelta
from habit import Habit
from database import HabitDatabase
from analytics import *


class TestHabitTracker(unittest.TestCase):
    """Test cases for the Habit Tracker application."""

    def setUp(self):
        """Set up test environment."""
        self.test_db_file = "test_habits.json"
        if os.path.exists(self.test_db_file):
            os.remove(self.test_db_file)

        self.db = HabitDatabase(self.test_db_file)

    def tearDown(self):
        """Clean up after tests."""
        if os.path.exists(self.test_db_file):
            os.remove(self.test_db_file)

    def test_habit_creation(self):
        """Test creating a habit."""
        habit = Habit("Test Habit", "daily")
        self.assertEqual(habit.name, "Test Habit")
        self.assertEqual(habit.periodicity, "daily")
        self.assertIsInstance(habit.created_at, datetime)
        self.assertEqual(habit.completions, [])

    def test_habit_completion(self):
        """Test marking a habit as completed."""
        habit = Habit("Test Habit", "daily")
        completion_time = datetime.now()
        habit.complete(completion_time)

        self.assertEqual(len(habit.completions), 1)
        self.assertEqual(habit.completions[0], completion_time)

    def test_daily_streak_calculation(self):
        """Test streak calculation for daily habits."""
        habit = Habit("Daily Test", "daily")
        now = datetime.now()

        # Add completions for consecutive days including today
        for i in range(3):
            completion_time = now - timedelta(days=i)
            habit.complete(completion_time)

        # Should have at least streak of 1 (today's completion)
        self.assertGreaterEqual(habit.get_streak(), 1)

    def test_weekly_streak_calculation(self):
        """Test streak calculation for weekly habits."""
        habit = Habit("Weekly Test", "weekly")
        now = datetime.now()

        # Add completions for consecutive weeks including this week
        for i in range(2):
            completion_time = now - timedelta(weeks=i)
            habit.complete(completion_time)

        # Should have at least streak of 1 (this week's completion)
        self.assertGreaterEqual(habit.get_streak(), 1)

    def test_database_operations(self):
        """Test database operations."""
        # Test adding habit
        habit = self.db.add_habit("Test Habit", "daily")
        self.assertEqual(habit.name, "Test Habit")
        self.assertEqual(len(self.db.get_all_habits()), 1)

        # Test retrieving habit
        retrieved = self.db.get_habit(habit.id)
        self.assertEqual(retrieved.name, "Test Habit")

        # Test completing habit
        self.db.complete_habit(habit.id)
        retrieved = self.db.get_habit(habit.id)
        self.assertEqual(len(retrieved.completions), 1)

        # Test deleting habit
        self.db.delete_habit(habit.id)
        self.assertEqual(len(self.db.get_all_habits()), 0)

    def test_analytics_functions(self):
        """Test analytics functions."""
        # Create test habits
        daily_habit = Habit("Daily Habit", "daily")
        weekly_habit = Habit("Weekly Habit", "weekly")

        habits = [daily_habit, weekly_habit]

        # Test get_all_habits
        all_habits = get_all_habits(habits)
        self.assertEqual(len(all_habits), 2)

        # Test get_habits_by_periodicity
        daily_habits = get_habits_by_periodicity(habits, "daily")
        self.assertEqual(len(daily_habits), 1)
        self.assertEqual(daily_habits[0].name, "Daily Habit")

        weekly_habits = get_habits_by_periodicity(habits, "weekly")
        self.assertEqual(len(weekly_habits), 1)
        self.assertEqual(weekly_habits[0].name, "Weekly Habit")

        # Test get_longest_streak_all - both have 0 streaks initially
        habit, streak = get_longest_streak_all(habits)
        self.assertIsNotNone(habit)  # Should return a habit even with 0 streak
        self.assertEqual(streak, 0)

    def test_habit_serialization(self):
        """Test habit serialization to/from dictionary."""
        original_habit = Habit("Test Habit", "daily")
        original_habit.complete()

        # Convert to dict and back
        habit_dict = original_habit.to_dict()
        restored_habit = Habit.from_dict(habit_dict)

        self.assertEqual(original_habit.name, restored_habit.name)
        self.assertEqual(original_habit.periodicity, restored_habit.periodicity)
        self.assertEqual(len(original_habit.completions), len(restored_habit.completions))

    def test_empty_analytics(self):
        """Test analytics with empty habit list."""
        empty_habits = []

        all_habits = get_all_habits(empty_habits)
        self.assertEqual(len(all_habits), 0)

        daily_habits = get_habits_by_periodicity(empty_habits, "daily")
        self.assertEqual(len(daily_habits), 0)

        habit, streak = get_longest_streak_all(empty_habits)
        self.assertIsNone(habit)
        self.assertEqual(streak, 0)


def test_struggling_habits_analytics(self):
    """Test the struggling habits analytics function."""
    # Create habits with different completion patterns
    good_habit = Habit("Good Habit", "daily")
    struggling_habit = Habit("Struggling Habit", "daily")

    # Good habit has recent completions
    now = datetime.now()
    for i in range(5):
        good_habit.complete(now - timedelta(days=i))

    # Struggling habit has only old completions
    struggling_habit.complete(now - timedelta(days=40))

    habits = [good_habit, struggling_habit]
    struggling = get_habits_struggling(habits, days=30)

    # Only the struggling habit should be identified
    self.assertEqual(len(struggling), 1)
    self.assertEqual(struggling[0].name, "Struggling Habit")


if __name__ == "__main__":
    unittest.main()