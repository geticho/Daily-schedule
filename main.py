from kivymd.app import MDApp
from kivymd.uix.screenmanager import MDScreenManager
from kivymd.uix.screen import MDScreen
from kivymd.uix.pickers import MDTimePicker
from kivymd.uix.list import OneLineListItem, TwoLineListItem
from kivy.lang import Builder
from kivy.clock import Clock
from kivy.core.audio import SoundLoader
from datetime import datetime
import database
import logic
import os

class RoutineApp(MDApp):
    def build(self):
        self.theme_cls.theme_style = "Dark"
        self.theme_cls.primary_palette = "BlueGray"
        self.screen_manager = MDScreenManager()
        self.kv_file = Builder.load_file('/home/ubuntu/routine_automator/main.kv')
        
        # Add screens to manager
        for i in range(3):
            screen = self.kv_file.get_screen(['setup', 'daily_view', 'monitor'][i])
            self.screen_manager.add_widget(screen)
            
        self.current_start_time = "08:00"
        self.current_end_time = "09:00"
        self.active_alert_task = None
        self.alert_sound = SoundLoader.load('/home/ubuntu/routine_automator/assets/audio/alert.wav')
        if self.alert_sound:
            self.alert_sound.loop = True
        
        # Start monitoring clock
        Clock.schedule_interval(self.update_monitoring, 1)
        
        return self.screen_manager

    def switch_screen(self, screen_name):
        self.screen_manager.current = screen_name
        if screen_name == "setup":
            self.refresh_setup_list()
        elif screen_name == "daily_view":
            self.refresh_daily_view()

    def show_time_picker(self, mode):
        time_dialog = MDTimePicker()
        time_dialog.bind(on_save=lambda instance, time: self.on_time_save(instance, time, mode))
        time_dialog.open()

    def on_time_save(self, instance, time, mode):
        time_str = time.strftime('%H:%M')
        if mode == "start":
            self.current_start_time = time_str
            self.screen_manager.get_screen("setup").ids.start_time_label.text = time_str
        else:
            self.current_end_time = time_str
            self.screen_manager.get_screen("setup").ids.end_time_label.text = time_str

    def add_task_to_db(self):
        name = self.screen_manager.get_screen("setup").ids.task_name.text
        if name:
            database.add_task(name, self.current_start_time, self.current_end_time)
            self.screen_manager.get_screen("setup").ids.task_name.text = ""
            self.refresh_setup_list()

    def generate_wellness(self):
        tasks = database.get_all_tasks()
        wellness_blocks = logic.calculate_wellness_blocks(tasks)
        for block in wellness_blocks:
            database.add_task(block['name'], block['start_time'], block['end_time'], is_wellness=True)
        self.refresh_setup_list()

    def refresh_setup_list(self):
        task_list = self.screen_manager.get_screen("setup").ids.task_list
        task_list.clear_widgets()
        tasks = database.get_all_tasks()
        for task in tasks:
            task_list.add_widget(OneLineListItem(text=f"{task['name']} ({task['start_time']} - {task['end_time']})"))

    def refresh_daily_view(self):
        daily_list = self.screen_manager.get_screen("daily_view").ids.daily_task_list
        daily_list.clear_widgets()
        tasks = database.get_all_tasks()
        for task in tasks:
            item = TwoLineListItem(
                text=task['name'],
                secondary_text=f"{task['start_time']} - {task['end_time']}"
            )
            if task['is_wellness']:
                item.theme_text_color = "Custom"
                item.text_color = (0.2, 0.8, 0.2, 1)
            daily_list.add_widget(item)

    def update_monitoring(self, dt):
        status = logic.get_current_task_status()
        monitor_screen = self.screen_manager.get_screen("monitor")
        
        if status['active']:
            monitor_screen.ids.current_task_name.text = status['task']['name']
            monitor_screen.ids.task_progress.value = status['progress'] * 100
            monitor_screen.ids.time_remaining.text = f"{int(status['remaining'])} mins remaining"
        else:
            monitor_screen.ids.current_task_name.text = "No Active Task"
            monitor_screen.ids.task_progress.value = 0
            monitor_screen.ids.time_remaining.text = "Waiting for next task..."

        # Check for alerts
        alert_task = logic.check_for_alerts()
        if alert_task and not self.active_alert_task:
            self.trigger_alert(alert_task)

    def trigger_alert(self, task):
        self.active_alert_task = task
        self.screen_manager.get_screen("monitor").ids.dismiss_btn.disabled = False
        self.switch_screen("monitor")
        
        if self.alert_sound:
            self.alert_sound.play()
        print(f"ALARM: Starting {task['name']}!")

    def dismiss_alert(self):
        if self.active_alert_task:
            if self.alert_sound:
                self.alert_sound.stop()
            database.mark_task_completed(self.active_alert_task['id'])
            self.active_alert_task = None
            self.screen_manager.get_screen("monitor").ids.dismiss_btn.disabled = True

if __name__ == '__main__':
    RoutineApp().run()
