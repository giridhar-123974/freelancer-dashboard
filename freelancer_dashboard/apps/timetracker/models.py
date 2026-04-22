from django.db import models
from django.contrib.auth.models import User
from apps.projects.models import Project, Task


class TimeEntry(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='time_entries')
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='time_entries')
    task = models.ForeignKey(
        Task, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='time_entries'
    )
    description = models.CharField(max_length=300, blank=True)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField(null=True, blank=True)
    is_running = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def duration_minutes(self):
        if self.end_time and self.start_time:
            delta = self.end_time - self.start_time
            return max(0, int(delta.total_seconds() / 60))
        return 0

    def duration_display(self):
        mins = self.duration_minutes()
        hours = mins // 60
        remaining_mins = mins % 60
        return f"{hours}h {remaining_mins}m"

    def __str__(self):
        return f"{self.project.title} - {self.start_time.date()}"

    class Meta:
        ordering = ['-start_time']
