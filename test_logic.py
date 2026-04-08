import database
import logic
from datetime import datetime, timedelta

def test_workflow():
    print("--- Testing Database and Logic ---")
    database.clear_tasks()
    
    # Add a long work task
    database.add_task("Deep Work", "08:00", "10:00")
    database.add_task("Meeting", "10:30", "11:30")
    
    tasks = database.get_all_tasks()
    print(f"Initial tasks: {len(tasks)}")
    
    # Generate wellness blocks
    wellness = logic.calculate_wellness_blocks(tasks)
    print(f"Suggested wellness blocks: {wellness}")
    
    for w in wellness:
        database.add_task(w['name'], w['start_time'], w['end_time'], is_wellness=True)
        
    tasks_after = database.get_all_tasks()
    print(f"Tasks after wellness: {len(tasks_after)}")
    for t in tasks_after:
        print(f"- {t['name']} ({t['start_time']} - {t['end_time']}) {'[WELLNESS]' if t['is_wellness'] else ''}")

    # Test status check (simulating current time)
    # We'll just check if the logic runs without error
    status = logic.get_current_task_status()
    print(f"Current status: {status['active']}")

if __name__ == "__main__":
    test_workflow()




