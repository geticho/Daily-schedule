from datetime import datetime, timedelta
import database

def time_to_minutes(t):
    """Convert time object or HH:MM string to minutes past midnight."""
    if isinstance(t, str):
        h, m = map(int, t.split(':'))
        return h * 60 + m
    return t.hour * 60 + t.minute

def minutes_to_time_str(minutes):
    """Convert minutes past midnight to HH:MM string."""
    h = (minutes // 60) % 24
    m = minutes % 60
    return f"{h:02d}:{m:02d}"

def calculate_wellness_blocks(tasks):
    """Automatically identify gaps for rest breaks and suggest sleep shutdown."""
    wellness_tasks = []
    
    # Sort tasks by start time
    sorted_tasks = sorted(tasks, key=lambda x: time_to_minutes(x['start_time']))
    
    # 1. Check for gaps between long work blocks (>= 90 mins)
    for i in range(len(sorted_tasks) - 1):
        current_task = sorted_tasks[i]
        next_task = sorted_tasks[i+1]
        
        current_end = time_to_minutes(current_task['end_time'])
        next_start = time_to_minutes(next_task['start_time'])
        
        # If there's a gap of at least 15 mins after a long block
        duration = current_end - time_to_minutes(current_task['start_time'])
        if duration >= 90 and (next_start - current_end) >= 15:
            wellness_tasks.append({
                'name': 'Rest Break',
                'start_time': current_task['end_time'],
                'end_time': minutes_to_time_str(current_end + 15),
                'is_wellness': True
            })
            
    # 2. Suggest Sleep Prep if not present (default 22:00)
    has_sleep = any('sleep' in t['name'].lower() for t in sorted_tasks)
    if not has_sleep:
        wellness_tasks.append({
            'name': 'Sleep Prep',
            'start_time': '22:00',
            'end_time': '22:30',
            'is_wellness': True
        })
        
    return wellness_tasks

def get_current_task_status():
    """Find the currently active task and its progress."""
    now = datetime.now().time()
    now_mins = time_to_minutes(now)
    
    tasks = database.get_all_tasks()
    for task in tasks:
        start_mins = time_to_minutes(task['start_time'])
        end_mins = time_to_minutes(task['end_time'])
        
        if start_mins <= now_mins < end_mins:
            progress = (now_mins - start_mins) / (end_mins - start_mins)
            return {
                'active': True,
                'task': task,
                'progress': progress,
                'remaining': end_mins - now_mins
            }
            
    return {'active': False, 'task': None, 'progress': 0, 'remaining': 0}

def check_for_alerts():
    """Check if any task is starting right now."""
    now_str = datetime.now().strftime('%H:%M')
    tasks = database.get_all_tasks()
    for task in tasks:
        if task['start_time'] == now_str and not task['is_completed']:
            return task
    return None
