import sys
from typing import List
from database import HabitDatabase
from analytics import *
from habit import Habit


class HabitTrackerCLI:
    """
    Command Line Interface for the Habit Tracker application.
    """

    def __init__(self):
        self.db = HabitDatabase()
        self.running = True

    def display_menu(self) -> None:
        """Display the main menu."""
        print("\n" + "=" * 50)
        print("           HABIT TRACKER APPLICATION")
        print("=" * 50)
        print("1. Create new habit")
        print("2. Mark habit as completed")
        print("3. Delete habit")
        print("4. View all habits")
        print("5. Analytics")
        print("6. Add sample data")
        print("7. Exit")
        print("-" * 50)

    def get_user_choice(self) -> str:
        """Get user menu choice."""
        return input("Enter your choice (1-7): ").strip()

    def create_habit(self) -> None:
        """Create a new habit."""
        print("\n--- Create New Habit ---")
        name = input("Enter habit name: ").strip()
        if not name:
            print("Habit name cannot be empty!")
            return

        print("Select periodicity:")
        print("1. Daily")
        print("2. Weekly")
        period_choice = input("Enter choice (1-2): ").strip()

        if period_choice == "1":
            periodicity = "daily"
        elif period_choice == "2":
            periodicity = "weekly"
        else:
            print("Invalid choice!")
            return

        try:
            habit = self.db.add_habit(name, periodicity)
            print(f"✓ Habit '{habit.name}' created successfully!")
        except Exception as e:
            print(f"Error creating habit: {e}")

    def mark_habit_completed(self) -> None:
        """Mark a habit as completed."""
        habits = self.db.get_all_habits()
        if not habits:
            print("No habits found!")
            return

        print("\n--- Mark Habit as Completed ---")
        self._display_habits_list(habits)

        try:
            habit_id = int(input("Enter habit ID to mark as completed: "))
            if self.db.complete_habit(habit_id):
                habit = self.db.get_habit(habit_id)
                print(f"✓ Habit '{habit.name}' marked as completed!")
            else:
                print("Habit not found!")
        except ValueError:
            print("Please enter a valid number!")

    def delete_habit(self) -> None:
        """Delete a habit."""
        habits = self.db.get_all_habits()
        if not habits:
            print("No habits found!")
            return

        print("\n--- Delete Habit ---")
        self._display_habits_list(habits)

        try:
            habit_id = int(input("Enter habit ID to delete: "))
            habit = self.db.get_habit(habit_id)
            if habit and input(f"Are you sure you want to delete '{habit.name}'? (y/n): ").lower() == 'y':
                if self.db.delete_habit(habit_id):
                    print("✓ Habit deleted successfully!")
                else:
                    print("Habit not found!")
            else:
                print("Deletion cancelled.")
        except ValueError:
            print("Please enter a valid number!")

    def view_all_habits(self) -> None:
        """Display all habits."""
        habits = self.db.get_all_habits()
        if not habits:
            print("No habits found!")
            return

        print("\n--- All Habits ---")
        self._display_habits_list(habits, show_details=True)

    def show_analytics(self) -> None:
        """Display analytics menu."""
        habits = self.db.get_all_habits()
        if not habits:
            print("No habits found for analytics!")
            return

        while True:
            print("\n--- Analytics Menu ---")
            print("1. List all habits")
            print("2. List habits by periodicity")
            print("3. Longest streak overall")
            print("4. Longest streak for specific habit")
            print("5. Struggling habits")
            print("6. Completion rates")
            print("7. Back to main menu")

            choice = input("Enter your choice (1-7): ").strip()

            if choice == "1":
                self._show_all_habits_analytics(habits)
            elif choice == "2":
                self._show_habits_by_periodicity(habits)
            elif choice == "3":
                self._show_longest_streak_overall(habits)
            elif choice == "4":
                self._show_longest_streak_habit(habits)
            elif choice == "5":
                self._show_struggling_habits(habits)
            elif choice == "6":
                self._show_completion_rates(habits)
            elif choice == "7":
                break
            else:
                print("Invalid choice!")

    def _show_all_habits_analytics(self, habits: List[Habit]) -> None:
        """Show all habits in analytics format."""
        print("\n--- All Tracked Habits ---")
        for habit in get_all_habits(habits):
            print(f"ID: {habit.id}, Name: {habit.name}, Periodicity: {habit.periodicity}, "
                  f"Streak: {habit.get_streak()}, Completions: {len(habit.completions)}")

    def _show_habits_by_periodicity(self, habits: List[Habit]) -> None:
        """Show habits grouped by periodicity."""
        periodicity = input("Enter periodicity (daily/weekly): ").strip().lower()
        if periodicity not in ['daily', 'weekly']:
            print("Invalid periodicity!")
            return

        filtered_habits = get_habits_by_periodicity(habits, periodicity)
        print(f"\n--- {periodicity.capitalize()} Habits ---")
        if filtered_habits:
            for habit in filtered_habits:
                print(f"ID: {habit.id}, Name: {habit.name}, Streak: {habit.get_streak()}")
        else:
            print(f"No {periodicity} habits found.")

    def _show_longest_streak_overall(self, habits: List[Habit]) -> None:
        """Show the longest streak across all habits."""
        habit, streak = get_longest_streak_all(habits)
        if habit:
            print(f"\n--- Longest Streak Overall ---")
            print(f"Habit: {habit.name}")
            print(f"Periodicity: {habit.periodicity}")
            print(f"Longest Streak: {streak} periods")
            print(f"Total Completions: {len(habit.completions)}")
        else:
            print("No habits available for streak analysis.")

    def _show_longest_streak_habit(self, habits: List[Habit]) -> None:
        """Show longest streak for a specific habit."""
        self._display_habits_list(habits)
        try:
            habit_id = int(input("Enter habit ID: "))
            habit = self.db.get_habit(habit_id)
            if habit:
                streak = get_longest_streak_habit(habit)
                print(f"\n--- Longest Streak for '{habit.name}' ---")
                print(f"Current Streak: {streak} periods")
                print(f"Total Completions: {len(habit.completions)}")
            else:
                print("Habit not found!")
        except ValueError:
            print("Please enter a valid number!")

    def _show_struggling_habits(self, habits: List[Habit]) -> None:
        """Show habits that are struggling."""
        struggling = get_habits_struggling(habits)
        print("\n--- Struggling Habits (last 30 days) ---")
        if struggling:
            for habit in struggling:
                print(f"ID: {habit.id}, Name: {habit.name}, "
                      f"Periodicity: {habit.periodicity}, Current Streak: {habit.get_streak()}")
        else:
            print("No struggling habits found! Great job!")

    def _show_completion_rates(self, habits: List[Habit]) -> None:
        """Show completion rates."""
        rates = get_completion_rate(habits)
        print("\n--- Completion Rates ---")
        print(f"Daily Habits Completion Rate: {rates['daily_completion_rate']:.1f}%")
        print(f"Weekly Habits Completion Rate: {rates['weekly_completion_rate']:.1f}%")

    def add_sample_data(self) -> None:
        """Add sample data for testing."""
        from datetime import datetime, timedelta

        sample_habits = [
            ("Morning Meditation", "daily"),
            ("Evening Journal", "daily"),
            ("Weekly Planning", "weekly"),
            ("Exercise", "daily"),
            ("Clean House", "weekly")
        ]

        # Clear existing data first
        self.db.habits = []
        self.db.next_id = 1

        print("\nAdding sample data...")

        for name, periodicity in sample_habits:
            habit = self.db.add_habit(name, periodicity)

            # Add some completion data for the last 4 weeks
            now = datetime.now()
            if periodicity == "daily":
                # Add completions for most days in the last 4 weeks
                for i in range(28):
                    if i % 7 != 0:  # Skip some days to make it realistic
                        completion_time = now - timedelta(days=27 - i)
                        habit.complete(completion_time)
            else:
                # Add completions for most weeks
                for i in range(4):
                    completion_time = now - timedelta(weeks=3 - i)
                    habit.complete(completion_time)

        self.db.save_habits()
        print("✓ Sample data added successfully!")
        print("Sample habits include: Morning Meditation (daily), Weekly Planning (weekly), etc.")

    def _display_habits_list(self, habits: List[Habit], show_details: bool = False) -> None:
        """Display a list of habits."""
        for habit in habits:
            if show_details:
                print(f"ID: {habit.id}, Name: {habit.name}, "
                      f"Periodicity: {habit.periodicity}, Streak: {habit.get_streak()}, "
                      f"Created: {habit.created_at.strftime('%Y-%m-%d')}, "
                      f"Completions: {len(habit.completions)}")
            else:
                print(f"ID: {habit.id}, Name: {habit.name}, "
                      f"Periodicity: {habit.periodicity}, Streak: {habit.get_streak()}")

    def run(self) -> None:
        """Run the main application loop."""
        print("Welcome to the Habit Tracker!")

        while self.running:
            self.display_menu()
            choice = self.get_user_choice()

            if choice == "1":
                self.create_habit()
            elif choice == "2":
                self.mark_habit_completed()
            elif choice == "3":
                self.delete_habit()
            elif choice == "4":
                self.view_all_habits()
            elif choice == "5":
                self.show_analytics()
            elif choice == "6":
                self.add_sample_data()
            elif choice == "7":
                self.running = False
                print("Thank you for using Habit Tracker! Goodbye!")
            else:
                print("Invalid choice! Please enter a number between 1-7.")

            if self.running:
                input("\nPress Enter to continue...")


def main():
    """Main entry point for the CLI application."""
    try:
        cli = HabitTrackerCLI()
        cli.run()
    except KeyboardInterrupt:
        print("\n\nApplication interrupted by user. Goodbye!")
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()