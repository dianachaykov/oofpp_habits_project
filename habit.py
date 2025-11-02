import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional


class Habit:
    """
    A class representing a habit to be tracked.

    Attributes:
        name (str): The name of the habit
        periodicity (str): The frequency of the habit ('daily' or 'weekly')
        created_at (datetime): When the habit was created
        completions (List[datetime]): List of completion timestamps
        id (int): Unique identifier for the habit
    """

    def __init__(self, name: str, periodicity: str, created_at: Optional[datetime] = None,
                 completions: Optional[List[datetime]] = None, habit_id: Optional[int] = None):
        """
        Initialize a new Habit instance.

        Args:
            name: The name of the habit
            periodicity: 'daily' or 'weekly'
            created_at: Creation timestamp (defaults to now)
            completions: List of completion timestamps
            habit_id: Unique identifier
        """
        self.name = name
        self.periodicity = periodicity.lower()
        self.created_at = created_at or datetime.now()
        self.completions = completions or []
        self.id = habit_id

        if self.periodicity not in ['daily', 'weekly']:
            raise ValueError("Periodicity must be 'daily' or 'weekly'")

    def complete(self, completion_time: Optional[datetime] = None) -> None:
        """
        Mark the habit as completed at the given time.

        Args:
            completion_time: When the habit was completed (defaults to now)
        """
        completion_time = completion_time or datetime.now()
        self.completions.append(completion_time)
        # Sort completions chronologically
        self.completions.sort()

    def get_streak(self) -> int:
        """
        Calculate the current streak for this habit.

        Returns:
            int: The current streak count
        """
        if not self.completions:
            return 0

        completions = sorted(self.completions, reverse=True)  # Most recent first
        current_streak = 0
        reference_date = datetime.now()

        if self.periodicity == 'daily':
            # Start from today and go backwards
            current_day = reference_date.replace(hour=23, minute=59, second=59, microsecond=999999)

            for completion in completions:
                # Check if this completion is within the current period we're checking
                period_start = current_day.replace(hour=0, minute=0, second=0, microsecond=0)

                if period_start <= completion <= current_day:
                    current_streak += 1
                    current_day = period_start - timedelta(seconds=1)  # Move to previous day
                elif completion < period_start:
                    # This completion is too old, stop counting
                    break

        elif self.periodicity == 'weekly':
            # Find current week (Monday to Sunday)
            today = reference_date
            start_of_current_week = today - timedelta(days=today.weekday())
            start_of_current_week = start_of_current_week.replace(hour=0, minute=0, second=0, microsecond=0)
            end_of_current_week = start_of_current_week + timedelta(days=6, hours=23, minutes=59, seconds=59)

            current_week_start = start_of_current_week

            for completion in completions:
                period_end = current_week_start + timedelta(days=6, hours=23, minutes=59, seconds=59)

                if current_week_start <= completion <= period_end:
                    current_streak += 1
                    current_week_start = current_week_start - timedelta(weeks=1)
                elif completion < current_week_start:
                    # This completion is too old, stop counting
                    break

        return current_streak

    def to_dict(self) -> Dict:
        """Convert habit to dictionary for storage."""
        return {
            'id': self.id,
            'name': self.name,
            'periodicity': self.periodicity,
            'created_at': self.created_at.isoformat(),
            'completions': [c.isoformat() for c in self.completions]
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'Habit':
        """Create habit from dictionary."""
        created_at = datetime.fromisoformat(data['created_at'])
        completions = [datetime.fromisoformat(c) for c in data['completions']]
        return cls(
            name=data['name'],
            periodicity=data['periodicity'],
            created_at=created_at,
            completions=completions,
            habit_id=data['id']
        )

    def __str__(self) -> str:
        return f"{self.name} ({self.periodicity}) - Streak: {self.get_streak()}"

    def __repr__(self) -> str:
        return f"Habit(name='{self.name}', periodicity='{self.periodicity}')"