import json
import os
from typing import List, Dict, Optional
from habit import Habit


class HabitDatabase:
    """
    Handles storage and retrieval of habits using JSON file.
    """

    def __init__(self, db_file: str = "habits.json"):
        """
        Initialize the database.

        Args:
            db_file: Path to the JSON database file
        """
        self.db_file = db_file
        self.habits: List[Habit] = []
        self.next_id = 1
        self.load_habits()

    def load_habits(self) -> None:
        """Load habits from JSON file."""
        if os.path.exists(self.db_file):
            try:
                with open(self.db_file, 'r') as f:
                    data = json.load(f)
                    self.habits = [Habit.from_dict(habit_data) for habit_data in data.get('habits', [])]
                    self.next_id = data.get('next_id', 1)
            except (json.JSONDecodeError, KeyError):
                # If file is corrupted, start fresh
                self.habits = []
                self.next_id = 1

    def save_habits(self) -> None:
        """Save habits to JSON file."""
        data = {
            'habits': [habit.to_dict() for habit in self.habits],
            'next_id': self.next_id
        }
        with open(self.db_file, 'w') as f:
            json.dump(data, f, indent=2)

    def add_habit(self, name: str, periodicity: str) -> Habit:
        """
        Add a new habit to the database.

        Args:
            name: Habit name
            periodicity: 'daily' or 'weekly'

        Returns:
            The created Habit object
        """
        habit = Habit(name, periodicity, habit_id=self.next_id)
        self.next_id += 1
        self.habits.append(habit)
        self.save_habits()
        return habit

    def get_habit(self, habit_id: int) -> Optional[Habit]:
        """
        Get habit by ID.

        Args:
            habit_id: The habit ID

        Returns:
            Habit object or None if not found
        """
        for habit in self.habits:
            if habit.id == habit_id:
                return habit
        return None

    def get_all_habits(self) -> List[Habit]:
        """Get all habits."""
        return self.habits.copy()

    def delete_habit(self, habit_id: int) -> bool:
        """
        Delete habit by ID.

        Args:
            habit_id: The habit ID

        Returns:
            True if deleted, False if not found
        """
        for i, habit in enumerate(self.habits):
            if habit.id == habit_id:
                del self.habits[i]
                self.save_habits()
                return True
        return False

    def complete_habit(self, habit_id: int) -> bool:
        """
        Mark a habit as completed.

        Args:
            habit_id: The habit ID

        Returns:
            True if completed, False if not found
        """
        habit = self.get_habit(habit_id)
        if habit:
            habit.complete()
            self.save_habits()
            return True
        return False