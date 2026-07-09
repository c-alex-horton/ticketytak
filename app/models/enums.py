from enum import Enum

class Priority(str, Enum):
    high = "High"
    medium = "Medium"
    low = "Low"

class Status(str, Enum):
    open = "Open"
    in_progress = "In Progress"
    blocked = "Blocked"
    done = "Done"
    archived = "Archived"