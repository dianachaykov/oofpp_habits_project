from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta
from habit import Habit


def get_all_habits(habits: List[Habit]) -> List[Habit]:
    """
    Return a list of all currently tracked habits.

    Args:
        habits: List of Habit objects

    Returns:
        List of all habits
    """
    return habits.copy()


def get_habits_by_periodicity(habits: List[Habit], periodicity: str) -> List[Habit]:
    """
    Return a list of all habits with the same periodicity.

    Args:
        habits: List of Habit objects
        periodicity: 'daily' or 'weekly'

    Returns:
        List of habits with the specified periodicity
    """
    return list(filter(lambda habit: habit.periodicity == periodicity, habits))


def get_longest_streak_all(habits: List[Habit]) -> Tuple[Optional[Habit], int]:
    """
    Return the longest run streak of all defined habits.

    Args:
        habits: List of Habit objects

    Returns:
        Tuple of (habit with longest streak, streak length)
    """
    if not habits:
        return None, 0

    # Calculate streaks for all habits
    streaks = map(lambda habit: (habit, habit.get_streak()), habits)
    # Find the maximum streak
    longest = max(streaks, key=lambda x: x[1])
    return longest


def get_longest_streak_habit(habit: Habit) -> int:
    """
    Return the longest run streak for a given habit.

    Args:
        habit: A Habit object

    Returns:
        The longest streak for this habit
    """
    return habit.get_streak()


def get_habits_struggling(habits: List[Habit], days: int = 30) -> List[Habit]:
    """
    Return habits that have been broken in the last N days.

    Args:
        habits: List of Habit objects
        days: Number of days to look back

    Returns:
        List of struggling habits
    """
    cutoff_date = datetime.now() - timedelta(days=days)

    def is_struggling(habit: Habit) -> bool:
        if not habit.completions:
            return True

        # Get recent completions
        recent_completions = list(filter(
            lambda comp: comp >= cutoff_date,
            habit.completions
        ))

        if not recent_completions:
            return True

        # Check if habit has been completed in its required periodicity
        if habit.periodicity == 'daily':
            days_missed = 0
            for i in range(days):
                check_date = datetime.now() - timedelta(days=i)
                day_completions = list(filter(
                    lambda comp: comp.date() == check_date.date(),
                    recent_completions
                ))
                if not day_completions:
                    days_missed += 1
            return days_missed > (days * 0.3)  # Struggling if missed more than 30% of days

        else:  # weekly
            recent_weeks = days // 7
            weeks_missed = 0
            for i in range(recent_weeks):
                week_start = datetime.now() - timedelta(weeks=i + 1)
                week_end = week_start + timedelta(days=6)
                week_completions = list(filter(
                    lambda comp: week_start <= comp <= week_end,
                    recent_completions
                ))
                if not week_completions:
                    weeks_missed += 1
            return weeks_missed > (recent_weeks * 0.3)  # Struggling if missed more than 30% of weeks

    return list(filter(is_struggling, habits))


def get_completion_rate(habits: List[Habit]) -> Dict[str, float]:
    """
    Calculate completion rates for daily and weekly habits.

    Args:
        habits: List of Habit objects

    Returns:
        Dictionary with completion rates
    """
    daily_habits = get_habits_by_periodicity(habits, 'daily')
    weekly_habits = get_habits_by_periodicity(habits, 'weekly')

    def calculate_rate(habit_list: List[Habit]) -> float:
        if not habit_list:
            return 0.0
        total_streaks = sum(map(lambda h: h.get_streak(), habit_list))
        max_possible = len(habit_list) * 30  # Assuming 30 days period
        return (total_streaks / max_possible) * 100 if max_possible > 0 else 0

    return {
        'daily_completion_rate': calculate_rate(daily_habits),
        'weekly_completion_rate': calculate_rate(weekly_habits)
    }